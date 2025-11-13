from typing import Dict, Any, Optional
from pathlib import Path
import json

try:
    from jinja2 import Environment, FileSystemLoader, StrictUndefined
    _JINJA_AVAILABLE = True
except Exception:
    _JINJA_AVAILABLE = False


def _build_output_schema() -> str:
    schema = {
        "type": "object",
        "required": ["files"],
        "properties": {
            "files": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["path", "content"],
                    "properties": {
                        "path": {"type": "string"},
                        "content": {"type": "string"}
                    }
                }
            },
            "notes": {"type": ["string", "null"]}
        },
        "additionalProperties": False
    }
    return json.dumps(schema, ensure_ascii=False)


def render_prompt(manifest: Dict[str, Any], template_path: Optional[str] = None, extra_ctx: Optional[Dict[str, Any]] = None) -> str:
    """
    Build a prompt instructing the LLM to produce a JSON object with 'files' list.
    - manifest: dict returned by load_manifest(...)
    - template_path: optional jinja2 template path (relative or absolute)
    - extra_ctx: extra context for template rendering
    """
    header = (
        "You are an expert DDD Context Agent. "
        "Produce a single JSON object (no prose) with key 'files' containing items {path, content}.\n"
        "Strict requirements:\n"
        " - Output ONLY valid JSON (no surrounding text).\n"
        " - JSON must validate against the provided schema exactly.\n"
    )

    schema_text = _build_output_schema()
    schema_note = f"JSON_SCHEMA: {schema_text}\n"

    body = manifest.get("raw", "") or manifest.get("description", "") or ""
    ctx = {"manifest": manifest, "body": body}
    if extra_ctx:
        ctx.update(extra_ctx)

    if template_path and _JINJA_AVAILABLE:
        try:
            tpl_path = Path(template_path)
            env = Environment(
                loader=FileSystemLoader(str(tpl_path.parent)),
                undefined=StrictUndefined,
                autoescape=False,
            )
            tpl = env.get_template(tpl_path.name)
            rendered = tpl.render(**ctx)
            prompt = header + schema_note + "\n---\n" + rendered
            return prompt
        except Exception as e:
            body = f"# TEMPLATE_RENDER_ERROR: {e}\n\n" + body

    prompt = header + schema_note + "\n---\n" + body
    return prompt
