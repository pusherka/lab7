.PHONY: security sast sca secrets

security: sast sca secrets

sast:
	.venv-security/bin/bandit -r gateway storage_service -ll

sca:
	.venv-security/bin/pip-audit --no-deps --disable-pip -r gateway/requirements.txt -r storage_service/requirements.txt --progress-spinner off

secrets:
	.venv-security/bin/python scripts/secrets_gate.py
