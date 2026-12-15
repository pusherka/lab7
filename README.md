# Labs 5 and 6: two services, Docker and CI

One small project covers both labs. Lab 5 is the two FastAPI services and their HTTP contract; lab 6 adds Docker Compose, PostgreSQL and GitHub Actions. See [architecture](docs/architecture.md).

Lab 7 adds security gates and a local Kubernetes deployment. The findings, fixes and evidence are in [security](docs/security.md).

## Run

```bash
cp .env.example .env
# Set DIAGNOSTIC_TOKEN in .env to a random value of at least 16 characters.
docker compose up --build -d --wait
docker compose ps
curl -sS http://localhost:8000/health
curl -sS -X POST http://localhost:8000/items -H 'Content-Type: application/json' -d '{"name":"note"}'
curl -sS http://localhost:8000/items/1
```

The host port is `GATEWAY_PORT` in `.env` (8000 in the example). To show failover:

```bash
docker compose stop storage
curl -i http://localhost:8000/items/1
docker compose logs gateway --tail=20
docker compose start storage
```

Expected response while storage is stopped: `503` and `{"detail":"storage unavailable"}`. `docker compose ps` shows `healthy` after startup. Stop services with `docker compose down`; add `-v` only when intentionally deleting database data.

## Clean local checks

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/ruff check .
.venv/bin/mypy .
.venv/bin/pytest
```

## Lab 7 security and Kubernetes

```bash
python3 -m venv .venv-security
.venv-security/bin/python -m pip install -r requirements-security.txt
make security
scripts/deploy_kind.sh
kubectl port-forward svc/gateway 8000:8000
# In another terminal:
curl -sS http://127.0.0.1:8000/health
kubectl get pods,svc
```

The deploy script creates a `kind` cluster, builds the two lab 6 images, loads them into the cluster, generates a local Kubernetes Secret, applies `k8s/`, and waits for all deployments. The generated `k8s/secret.yaml` is ignored by git. [The template](k8s/secret.yaml.template) shows the required Secret keys without committing credentials. The database uses ephemeral `emptyDir` storage for this lab.

For standalone services, install each service's own `requirements.txt` in separate virtual environments. Set the required environment variables from `.env.example`, start PostgreSQL, then run `python -m storage_service.main` and `python -m gateway.main` in separate terminals.

CI lives in `.github/workflows/ci.yml`. Every push and pull request runs independent Bandit, pip-audit and detect-secrets gates, then Ruff, mypy, pytest and both `docker build` commands. Kubernetes deployment is local.
