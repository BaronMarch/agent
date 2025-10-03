daily-start:
	@./scripts/daily_prompt.sh start

daily-end:
	@./scripts/daily_prompt.sh end
.PHONY: help sync-env-doc check-env-doc

help:
	@echo "Available targets:"
	@echo "  sync-env-doc    Regenerate docs/ENVIRONMENT.md dependency section"
	@echo "  check-env-doc   Verify dependency section is up to date"

sync-env-doc:
	python3 scripts/generate_env_doc.py --requirements backend/requirements.txt --doc docs/ENVIRONMENT.md

check-env-doc:
	python3 scripts/generate_env_doc.py --requirements backend/requirements.txt --doc docs/ENVIRONMENT.md --check
