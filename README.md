# brownfield-fastapi-gitops

A small public sample FastAPI service with a broken CI/CD pipeline.

It is the starting point for a GitOps recording task.

The task is to fix the pipeline, ship the service to Kubernetes with GitOps, and prove it with a green pipeline, a clean secret scan, and a rollback drill.

## Layout

- `main.py` is the service.
- `requirements.txt` holds the Python dependencies.
- `.github/workflows/ci.yml` is the broken workflow.
- `Dockerfile` is the single-stage image.
- `kustomize/base/` holds the base manifests.
- `RUNBOOK.md` is the deploy runbook.

The service files land in the repo as part of the task setup.

## Licence

MIT. See `LICENSE`.
