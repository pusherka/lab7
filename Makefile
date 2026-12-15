.PHONY: security sast sca secrets

security: sast sca secrets

sast:
	.venv-security/bin/bandit -r gateway storage_service -ll

sca:
	.venv-security/bin/pip-audit -r requirements.txt --progress-spinner off

secrets:
	.venv-security/bin/python scripts/secrets_gate.py
