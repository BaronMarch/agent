#!/usr/bin/env python3
import argparse
import json
import os
import subprocess
import sys
import time
import threading
from datetime import datetime
from pathlib import Path

try:
    import yaml  # PyYAML
except Exception as e:
    print("ERROR: PyYAML not installed. Please add 'PyYAML' to backend/requirements.txt and install.", file=sys.stderr)
    raise

REPO_ROOT = Path(__file__).resolve().parent.parent
COMMANDS_YAML = REPO_ROOT / "docs" / "automation-console.commands.yaml"
LOGS_DIR = REPO_ROOT / "docs" / "logs"


def load_commands():
    if not COMMANDS_YAML.exists():
        raise FileNotFoundError(f"Commands file not found: {COMMANDS_YAML}")
    with COMMANDS_YAML.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or []
    if not isinstance(data, list):
        raise ValueError("commands YAML must be a list")
    # Ensure each has required fields
    for i, item in enumerate(data):
        if not isinstance(item, dict) or "id" not in item or "cmd" not in item:
            raise ValueError(f"Invalid command entry at index {i}")
    return data


def list_commands(cmds):
    lines = []
    for c in cmds:
        lines.append(f"- {c.get('id')}\t{c.get('name','')}\t{c.get('desc','')}")
    return "\n".join(lines)


def apply_template(s: str, date_str: str) -> str:
    return s.replace("{{date}}", date_str)


def ensure_parent_dir(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)


def resolve_python_for_venv(venv_path: Path) -> Path:
    # macOS/Linux venv layout
    candidate = venv_path / "bin" / "python"
    return candidate


def run_command(cmd_def: dict, date_str: str) -> int:
    cmd = list(cmd_def.get("cmd", []))
    cwd = cmd_def.get("cwd", ".")
    env_map = dict(cmd_def.get("env", {}) or {})
    requires = list(cmd_def.get("requires", []) or [])
    outputs = list(cmd_def.get("outputs", []) or [])
    audit = dict(cmd_def.get("audit", {}) or {})

    # Resolve CWD
    workdir = (REPO_ROOT / cwd).resolve()

    # Handle requires venv: paths
    venv_python = None
    for req in requires:
        if isinstance(req, str) and req.startswith("venv:"):
            venv_rel = req.split(":", 1)[1]
            venv_path = (REPO_ROOT / venv_rel).resolve()
            if not venv_path.exists():
                raise FileNotFoundError(f"Required venv not found: {venv_path}")
            venv_python = resolve_python_for_venv(venv_path)
            if not venv_python.exists():
                raise FileNotFoundError(f"Venv python not found: {venv_python}")

    # If first token is 'python' and venv_python is set, replace it
    if cmd and cmd[0] == "python" and venv_python is not None:
        cmd[0] = str(venv_python)

    # Build environment
    proc_env = os.environ.copy()
    for k, v in env_map.items():
        proc_env[str(k)] = str(v)

    # Prepare outputs
    captured_stdout = None
    captured_stderr = None

    start = time.time()
    started_at = datetime.now().isoformat(timespec="seconds")
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(workdir),
            env=proc_env,
            capture_output=True,
            text=True,
            check=False,
        )
        captured_stdout = proc.stdout
        captured_stderr = proc.stderr
        returncode = proc.returncode
    except Exception as e:
        captured_stdout = ""
        captured_stderr = f"{type(e).__name__}: {e}"
        returncode = 1
    ended_at = datetime.now().isoformat(timespec="seconds")
    duration = round(time.time() - start, 3)

    # Write outputs
    written_paths = []
    for out in outputs:
        try:
            path_tpl = out.get("path")
            capture = (out.get("capture") or "stdout").lower()
            if not path_tpl:
                continue
            path_str = apply_template(path_tpl, date_str)
            out_path = (REPO_ROOT / path_str).resolve()
            ensure_parent_dir(out_path)
            if capture == "stdout":
                content = captured_stdout if captured_stdout is not None else ""
            elif capture == "stderr":
                content = captured_stderr if captured_stderr is not None else ""
            else:
                content = (captured_stdout or "")
            out_path.write_text(content, encoding="utf-8")
            written_paths.append(str(out_path.relative_to(REPO_ROOT)))
        except Exception as e:
            print(f"WARN: failed to write output {out}: {e}", file=sys.stderr)

    # Write audit
    if audit.get("enabled"):
        redact_keys = set(audit.get("redact_env", []) or [])
        env_record = {k: ("***redacted***" if k in redact_keys else v) for k, v in env_map.items()}
        audit_obj = {
            "id": cmd_def.get("id"),
            "name": cmd_def.get("name"),
            "desc": cmd_def.get("desc"),
            "cmd": cmd,
            "cwd": str(workdir.relative_to(REPO_ROOT)),
            "env": env_record,
            "started_at": started_at,
            "ended_at": ended_at,
            "duration_s": duration,
            "returncode": returncode,
            "outputs": written_paths,
            "stderr_preview": (captured_stderr or "")[:4000],
            "stdout_preview": (captured_stdout or "")[:4000],
        }
        audit_name = f"{date_str}-{cmd_def.get('id','unknown')}.audit.json"
        audit_path = LOGS_DIR / audit_name
        ensure_parent_dir(audit_path)
        audit_path.write_text(json.dumps(audit_obj, ensure_ascii=False, indent=2), encoding="utf-8")

    # Print summary to stdout
    print(f"[automation-console] id={cmd_def.get('id')} rc={returncode} duration={duration}s")
    if written_paths:
        print("outputs:")
        for p in written_paths:
            print(f"- {p}")
    if captured_stderr:
        print("stderr:")
        print(captured_stderr)

    return returncode


def run_command_streaming(cmd_def: dict, date_str: str) -> int:
    """Run command with real-time streaming of stdout/stderr in the console.
    Mirrors run_command() side-effects (outputs + audit), but prints live output.
    """
    cmd = list(cmd_def.get("cmd", []))
    cwd = cmd_def.get("cwd", ".")
    env_map = dict(cmd_def.get("env", {}) or {})
    requires = list(cmd_def.get("requires", []) or [])
    outputs = list(cmd_def.get("outputs", []) or [])
    audit = dict(cmd_def.get("audit", {}) or {})

    workdir = (REPO_ROOT / cwd).resolve()

    # Handle requires venv: paths
    venv_python = None
    for req in requires:
        if isinstance(req, str) and req.startswith("venv:"):
            venv_rel = req.split(":", 1)[1]
            venv_path = (REPO_ROOT / venv_rel).resolve()
            if not venv_path.exists():
                raise FileNotFoundError(f"Required venv not found: {venv_path}")
            venv_python = resolve_python_for_venv(venv_path)
            if not venv_python.exists():
                raise FileNotFoundError(f"Venv python not found: {venv_python}")

    if cmd and cmd[0] == "python" and venv_python is not None:
        cmd[0] = str(venv_python)

    proc_env = os.environ.copy()
    for k, v in env_map.items():
        proc_env[str(k)] = str(v)

    start = time.time()
    started_at = datetime.now().isoformat(timespec="seconds")
    captured_stdout_lines: list[str] = []
    captured_stderr_lines: list[str] = []

    try:
        proc = subprocess.Popen(
            cmd,
            cwd=str(workdir),
            env=proc_env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
        )

        def pump(stream, collector, is_err=False):
            for line in iter(stream.readline, ""):
                # Echo to console in real-time
                print(line, end="")
                collector.append(line)
            stream.close()

        t_out = threading.Thread(target=pump, args=(proc.stdout, captured_stdout_lines, False), daemon=True)
        t_err = threading.Thread(target=pump, args=(proc.stderr, captured_stderr_lines, True), daemon=True)
        t_out.start(); t_err.start()
        proc.wait()
        t_out.join(); t_err.join()
        returncode = proc.returncode
    except Exception as e:
        captured_stdout_lines = []
        captured_stderr_lines = [f"{type(e).__name__}: {e}\n"]
        returncode = 1

    ended_at = datetime.now().isoformat(timespec="seconds")
    duration = round(time.time() - start, 3)

    captured_stdout = "".join(captured_stdout_lines)
    captured_stderr = "".join(captured_stderr_lines)

    # Write outputs
    written_paths = []
    for out in outputs:
        try:
            path_tpl = out.get("path")
            capture = (out.get("capture") or "stdout").lower()
            if not path_tpl:
                continue
            path_str = apply_template(path_tpl, date_str)
            out_path = (REPO_ROOT / path_str).resolve()
            ensure_parent_dir(out_path)
            if capture == "stdout":
                content = captured_stdout
            elif capture == "stderr":
                content = captured_stderr
            else:
                content = captured_stdout
            out_path.write_text(content, encoding="utf-8")
            written_paths.append(str(out_path.relative_to(REPO_ROOT)))
        except Exception as e:
            print(f"WARN: failed to write output {out}: {e}", file=sys.stderr)

    # Write audit
    if audit.get("enabled"):
        redact_keys = set(audit.get("redact_env", []) or [])
        env_record = {k: ("***redacted***" if k in redact_keys else v) for k, v in env_map.items()}
        audit_obj = {
            "id": cmd_def.get("id"),
            "name": cmd_def.get("name"),
            "desc": cmd_def.get("desc"),
            "cmd": cmd,
            "cwd": str(workdir.relative_to(REPO_ROOT)),
            "env": env_record,
            "started_at": started_at,
            "ended_at": ended_at,
            "duration_s": duration,
            "returncode": returncode,
            "outputs": written_paths,
            "stderr_preview": (captured_stderr or "")[:4000],
            "stdout_preview": (captured_stdout or "")[:4000],
        }
        audit_name = f"{date_str}-{cmd_def.get('id','unknown')}.audit.json"
        audit_path = LOGS_DIR / audit_name
        ensure_parent_dir(audit_path)
        audit_path.write_text(json.dumps(audit_obj, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"\n[automation-console] id={cmd_def.get('id')} rc={returncode} duration={duration}s")
    if written_paths:
        print("outputs:")
        for p in written_paths:
            print(f"- {p}")
    if captured_stderr:
        print("stderr (tail):")
        print(captured_stderr[-400:])

    return returncode


def menu_mode(cmds: list, date_str: str) -> int:
    """A minimal interactive TUI without external deps.
    - Filter by keyword
    - Select command by index to view details
    - Run selected command and show summary
    """
    filtered = list(cmds)
    group_filter = None
    last_run = None
    last_run_rc = None
    while True:
        os.system("" if os.name == "nt" else "clear")
        print("=== Automation Console — Menu ===")
        print("f <kw>: filter  |  g <Group>: filter by group  |  gf: clear group  |  v <idx>: view  |  r <idx>: run  |  rr: rerun last  |  s: save summary  |  q: quit")
        print("---------------------------------")
        # Compute grouping
        def match_group(c):
            if not group_filter:
                return True
            return str(c.get('group', '')).lower() == str(group_filter).lower()

        visible = [c for c in filtered if match_group(c)]
        # Top status line
        total = len(cmds)
        vis = len(visible)
        gname = group_filter or "All"
        if last_run is not None:
            print(f"[Group={gname}] [Visible={vis}/{total}] [Last={last_run.get('id')} rc={last_run_rc}]")
        else:
            print(f"[Group={gname}] [Visible={vis}/{total}]")
        # Show groups header
        current_group = None
        for i, c in enumerate(visible):
            grp = c.get('group', 'General')
            if grp != current_group:
                current_group = grp
                print(f"\n# {current_group}")
            print(f"[{i}] {c.get('id')}\t{c.get('name','')}\t{c.get('desc','')}")
        try:
            cmdline = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()  # newline
            return 0
        if not cmdline:
            continue
        if cmdline in ("q", "quit", ":q"):
            return 0
        if cmdline.startswith("f "):
            kw = cmdline[2:].strip().lower()
            filtered = [c for c in cmds if kw in json.dumps(c, ensure_ascii=False).lower()]
            continue
        if cmdline == "gf":
            group_filter = None
            continue
        if cmdline.startswith("g "):
            group_filter = cmdline[2:].strip()
            continue
        if cmdline == "rr":
            if last_run is None:
                print("No last run. Press Enter...")
                input()
                continue
            last_run.setdefault("audit", {}).setdefault("enabled", True)
            rc = run_command_streaming(last_run, date_str)
            last_run_rc = rc
            print(f"\nFinished (rerun): rc={rc}. Press Enter to continue...")
            input()
            continue
        if cmdline == "s":
            if last_run is None:
                print("No last run to summarize. Press Enter...")
                input()
                continue
            try:
                summary_path = save_markdown_summary(last_run, date_str)
                print(f"Saved summary: {summary_path}. Press Enter...")
            except Exception as e:
                print(f"Failed to save summary: {e}. Press Enter...")
            input()
            continue
        if cmdline.startswith("v ") or cmdline.startswith("r "):
            action = cmdline[0]
            try:
                idx = int(cmdline[2:].strip())
            except ValueError:
                print("Invalid index. Press Enter...")
                input()
                continue
            if not (0 <= idx < len(visible)):
                print("Index out of range. Press Enter...")
                input()
                continue
            target = visible[idx]
            if action == "v":
                print("\n--- Command Detail ---")
                print(json.dumps(target, ensure_ascii=False, indent=2))
                input("\nPress Enter to continue...")
                continue
            if action == "r":
                # Ensure audit enabled by default in menu mode unless explicitly disabled
                target.setdefault("audit", {}).setdefault("enabled", True)
                rc = run_command_streaming(target, date_str)
                last_run = target
                last_run_rc = rc
                print(f"\nFinished: rc={rc}. Press Enter to continue...")
                input()
                continue
        print("Unrecognized command. Use 'f <kw>' | 'v <idx>' | 'r <idx>' | 'q'. Press Enter...")
        input()


def save_markdown_summary(cmd_def: dict, date_str: str) -> str:
    """Create a Markdown summary file for the given command using its audit JSON."""
    audit_name = f"{date_str}-{cmd_def.get('id','unknown')}.audit.json"
    audit_path = LOGS_DIR / audit_name
    if not audit_path.exists():
        raise FileNotFoundError(f"Audit not found: {audit_path}")
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    summary_lines = []
    title_time = audit.get("ended_at") or audit.get("started_at") or date_str
    summary_lines.append(f"# {title_time} — {audit.get('id')}")
    summary_lines.append("")
    summary_lines.append(f"- name: {audit.get('name','')}")
    summary_lines.append(f"- cwd: {audit.get('cwd','')}")
    summary_lines.append(f"- cmd: {' '.join(audit.get('cmd', []))}")
    summary_lines.append(f"- returncode: {audit.get('returncode')}")
    summary_lines.append(f"- duration_s: {audit.get('duration_s')}")
    outputs = audit.get("outputs", []) or []
    if outputs:
        summary_lines.append("- outputs:")
        for p in outputs:
            summary_lines.append(f"  - {p}")
    summary_lines.append("")
    sp = audit.get("stdout_preview") or ""
    if sp:
        summary_lines.append("## Stdout (preview)")
        summary_lines.append("```")
        summary_lines.append(sp)
        summary_lines.append("```")
    se = audit.get("stderr_preview") or ""
    if se:
        summary_lines.append("## Stderr (preview)")
        summary_lines.append("```")
        summary_lines.append(se)
        summary_lines.append("```")
    content = "\n".join(summary_lines)
    out_path = LOGS_DIR / f"{date_str}-{audit.get('id','unknown')}.summary.md"
    ensure_parent_dir(out_path)
    out_path.write_text(content, encoding="utf-8")
    return str(out_path.relative_to(REPO_ROOT))


def main():
    parser = argparse.ArgumentParser(description="Automation Console (Phase 1) Loader")
    parser.add_argument("--list", action="store_true", help="List available command IDs")
    parser.add_argument("--run", dest="run_id", help="Run a command by id")
    parser.add_argument("--date", dest="date_str", help="Override date placeholder, default YYYY-MM-DD")
    parser.add_argument("--menu", action="store_true", help="Interactive menu (no external deps)")
    args = parser.parse_args()

    cmds = load_commands()

    if args.menu:
        date_str = args.date_str or datetime.now().strftime("%Y-%m-%d")
        return menu_mode(cmds, date_str)

    if args.list:
        print(list_commands(cmds))
        return 0

    if not args.run_id:
        parser.error("--run <id> required unless --list")

    date_str = args.date_str or datetime.now().strftime("%Y-%m-%d")

    cmd_def = next((c for c in cmds if c.get("id") == args.run_id), None)
    if not cmd_def:
        print(f"ERROR: command id not found: {args.run_id}", file=sys.stderr)
        return 2

    return run_command(cmd_def, date_str)


if __name__ == "__main__":
    sys.exit(main())
