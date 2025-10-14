#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

step() { echo; echo "=== $1 ==="; }

step "Backend: prepare virtualenv and dependencies"
if [ ! -d backend/.venv ]; then
  python3 -m venv backend/.venv
fi
backend/.venv/bin/python -m pip install -U pip
backend/.venv/bin/pip install -r backend/requirements.txt

step "Backend: Django system check"
backend/.venv/bin/python backend/manage.py check

step "Backend: run tests by domain tags"
backend/.venv/bin/python backend/manage.py test --tag=cart
ENABLE_RATE_LIMITING=True backend/.venv/bin/python backend/manage.py test --tag=communication
backend/.venv/bin/python backend/manage.py test --tag=content
backend/.venv/bin/python backend/manage.py test --tag=catalog
backend/.venv/bin/python backend/manage.py test --tag=media
backend/.venv/bin/python backend/manage.py test --tag=identity

step "Frontend: install, lint, test, build"
pushd frontend-app >/dev/null
if [ -f .nvmrc ] && command -v nvm >/dev/null 2>&1; then
  nvm use || true
fi
npm ci
npm run lint
npm run test -- --run
npm run build
popd >/dev/null

step "Git: create branch, commit changes and push"
BRANCH="daily/2025-10-13-rotation-n5-tests"
if git rev-parse --verify "$BRANCH" >/dev/null 2>&1; then
  git checkout "$BRANCH"
else
  git checkout -b "$BRANCH"
fi

git add backend/cms/tests/test_cart_communication.py \
        backend/cms/tests/test_messages_api.py \
        backend/cms/tests/test_content_workflow.py \
        backend/core/tests.py \
        backend/cms/tests/test_products_api.py \
        backend/cms/tests/test_media_api.py \
        DDDMANUAL.md \
        docs/logs/README.md \
        docs/logs/2025/.gitkeep || true

git commit -m "test: domain tags + catalog/media API tests; docs: forward log rotation (N=5)" || echo "No changes to commit."

if git remote -v | grep -q '^origin'; then
  git push -u origin "$BRANCH" || true
  if command -v gh >/dev/null 2>&1; then
    gh pr create -B main -H "$BRANCH" -t "tests+docs: rotation N=5 + domain-tagged tests" -b "Enable forward rotation (N=5); add domain tags; add Catalog/Media API tests."
  else
    echo "Open PR in browser: https://github.com/BaronMarch/lindencli/compare/main...$BRANCH?expand=1"
  fi
else
  echo "No 'origin' remote configured. Configure and push:"
  echo "  git remote add origin <YOUR_REPO_URL>"
  echo "  git push -u origin $BRANCH"
fi

step "All done"
