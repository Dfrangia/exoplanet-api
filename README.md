# Exoplanet Explorer

An IT-390 team project that lets you browse a four-planet sample from the NASA Exoplanet Archive, filter it by discovery method, and open a planet's details. Each record includes a link to its source. FastAPI serves the browser page, JSON endpoints, and interactive documentation.

## Run locally

Install Python 3.12. From the project root, create and activate a virtual environment. On PowerShell, activate it with `.\.venv\Scripts\Activate.ps1`.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-test.txt
python -m unittest discover -s tests -v
python -m uvicorn app.main:app --port 8000
```

Open [the catalog](http://localhost:8000) or [the API docs](http://localhost:8000/docs). For a quick demo, choose **Transit**, open **Kepler-186 f**, and show its host star, discovery year, and source link.

| Request | Result |
| --- | --- |
| `GET /` | Interactive catalog |
| `GET /health` | HTTP 200 with `{"status":"ok"}` |
| `GET /api/planets` | Full sample |
| `GET /api/planets?method=Transit` | Planets discovered via transit |
| `GET /api/planets/kepler-186-f` | One record by its ID |
| `GET /api/config` | Browser title and team label |

| Setting | Default | Effect |
| --- | --- | --- |
| `APP_TITLE` | Exoplanet Explorer | Page title and API title |
| `TEAM_NAME` | IT-390 Exoplanet Team | Team label on the page |
| `API_UPSTREAM` | Set by Compose or Kubernetes | Service name and port Nginx forwards to |

## Docker and Compose

Install Docker with the Compose plugin. For a standalone container, run:

```bash
docker build -t exoplanet-api .
docker run --rm -p 8000:8000 -e TEAM_NAME="Your team name" exoplanet-api
```

In another terminal, run `curl -fsS http://localhost:8000/health`. For the two-service stack:

```bash
docker compose up --build
```

Open [the catalog through Nginx](http://localhost:8080). To check the complete request path, run `curl -fsS http://localhost:8080/health`. Nginx receives the published traffic and forwards it to `api:8000` on the Compose network. Use `docker compose logs api proxy` to see both sides and `docker compose down` to stop the stack.

## GitHub Actions and GHCR

The workflow runs on pushes to `main` and on pull requests. It runs API tests first, builds an image, and checks the home and health endpoints in a running container. A successful push to `main` publishes `ghcr.io/<owner>/<repo>:sha-<full-commit-sha>`. Find the exact image name in the workflow run. After the first publish, change the package visibility to **Public** in GHCR package settings and confirm an unauthenticated pull.

## Deploy to kind

Install Docker, kind, and kubectl. Run these commands in Bash from the project root. Set `IMAGE` to the exact tag from the successful GHCR workflow.

```bash
kind create cluster --name exoplanets
IMAGE=ghcr.io/your-owner/your-repo:sha-your-full-commit-sha
kubectl apply -f k8s/service.yaml
kubectl set image --local -f k8s/deployment.yaml api="$IMAGE" -o yaml | kubectl apply -f -
kubectl apply -k k8s/proxy
kubectl rollout status deployment/exoplanet-api --timeout=120s
kubectl rollout status deployment/exoplanet-proxy --timeout=120s
kubectl get deployments,pods,services
kubectl port-forward service/exoplanet-proxy 8080:8080
```

Stop Compose before forwarding port 8080. Open [the cluster catalog](http://localhost:8080) or run `curl -fsS http://localhost:8080/health` in a second terminal. Once the team has a real GHCR image, update the placeholder image in `k8s/deployment.yaml` to the published SHA tag before tagging the final commit. Use a previously published app image whose code matches the final app.

## Operations rehearsal

```bash
# Scale up and down. The API Service sends traffic to ready replicas.
kubectl scale deployment/exoplanet-api --replicas=3
kubectl rollout status deployment/exoplanet-api
kubectl get pods -l app=exoplanet-api
kubectl scale deployment/exoplanet-api --replicas=2
kubectl rollout status deployment/exoplanet-api

# Change the pod template and observe the new title, then roll it back.
kubectl set env deployment/exoplanet-api APP_TITLE="Exoplanet Explorer Demo"
kubectl rollout status deployment/exoplanet-api
curl -fsS http://localhost:8080/api/config
kubectl rollout undo deployment/exoplanet-api
kubectl rollout status deployment/exoplanet-api
curl -fsS http://localhost:8080/api/config

# Delete one pod and watch the Deployment replace it.
POD=$(kubectl get pods -l app=exoplanet-api -o jsonpath='{.items[0].metadata.name}')
kubectl delete pod "$POD"
kubectl get pods -l app=exoplanet-api --watch
```

For troubleshooting, use `kubectl get pods` for status, `kubectl describe pod <pod-name>` for events and readiness failures, and `kubectl logs deployment/exoplanet-api` or `kubectl logs deployment/exoplanet-proxy` for request and startup logs. An image pull failure appears in pod events before app logs are available. Compare the image reference with GHCR, check public access, apply the corrected manifest, and confirm rollout and health. Record the actual issue your team diagnoses and fixes here before the demo.

## Architecture notes

```mermaid
flowchart TD
    Repo[GitHub repository] --> Actions[GitHub Actions]
    Actions --> Registry[GHCR commit-tagged image]
    Registry --> API[FastAPI pods]
    Browser --> Proxy[Nginx Service and pod]
    Proxy --> Service[FastAPI Service]
    Service --> API
    API --> Catalog[Bundled NASA sample]
```

The API loads a small JSON sample at startup, so it can serve requests without calling NASA during the demo. Updating the sample means shipping a new image. The app is stateless, so replicas can serve the same records without sharing disk. Nginx gives both environments one browser entry point. Its readiness probe checks the path through the proxy, while the API probe controls when each pod can receive Service traffic.

## Final recording

From a fresh clone, verify the Docker and Compose commands, the green workflow, and the deployed SHA tag. Tag the commit selected for grading as `v1.0`. In the 8–12 minute team video, show the catalog, the two services starting, the green workflow and GHCR image, the running kind deployment, an operations example, and a real problem and fix. Give each team member time to explain their contribution. Each teammate writes their own reflection with links to their work.
