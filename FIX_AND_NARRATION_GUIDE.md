# `brownfield-fastapi-gitops` — 9-Step Plan, Code & Narration Guide (macOS)

> **How to use this guide while recording:** Arranged to match your exact **9-step tool plan** in chronological order. Read **🎙️ Say First** before touching the keyboard, execute the **⚡ Action**, then read **🎙️ Say After** as the result appears on screen.
>
> **macOS / Xcode note:** You do **not** need the Xcode app or iOS Simulator—only Xcode Command Line Tools (`xcode-select --install`) for `git` and basic CLI tools.

---

## Opening Intro (Say Before Step 1)

> 🎙️ **Say:** *"Today I'm fixing `brownfield-fastapi-gitops`, a small Python FastAPI service with a broken CI/CD pipeline. Right now, its unit tests fail, its security scans are broken, its Dockerfile is a bloated single-stage image, and its CI workflow has a fake `deploy` job instead of real GitOps. Over the next nine steps, I'll inspect the red pipeline in Brave Browser, fix the app and security configs in Positron, build and scan a slim multi-stage image with Docker, create staging and production overlays with Kustomize, update and push the GitHub Actions workflow, verify the green run and GHCR artifact, spin up a local `k3d` cluster, set up automated GitOps reconciliation and a rollback drill in Argo CD, and confirm everything is healthy with `kubectl`."*

---

## Platform & Website Links (Where Each Step Runs)

| Step | Platform / Tool | Mode | Official Website / Web UI Link |
| :--- | :--- | :--- | :--- |
| **1** | **Brave Browser** `(LOOKUP)` | **Web UI** | [GitHub Actions](https://github.com/temitayocharles/brownfield-fastapi-gitops/actions) • [Brave Browser](https://brave.com/) |
| **2** | **Positron by Posit** `(MODIFY)` | **Desktop IDE** | [Positron by Posit](https://positron.posit.co/) |
| **3** | **Docker** `(CREATE)` | **Local CLI + Desktop / Web** | [Docker Desktop](https://www.docker.com/products/docker-desktop/) • [Docker Hub (`python:3.12-slim`)](https://hub.docker.com/_/python) • [GHCR Packages Web UI](https://github.com/features/packages) *(Local `docker build` runs via CLI/Docker Desktop; published images are viewed on GitHub Packages / Docker Hub)* |
| **4** | **Kustomize** `(CREATE)` | **Local CLI** | [Kustomize Docs](https://kustomize.io/) |
| **5** | **Positron by Posit** `(MODIFY)` | **Desktop IDE + Git** | [Positron by Posit](https://positron.posit.co/) • [GitHub Actions Docs](https://docs.github.com/en/actions) |
| **6** | **GitHub Actions** `(LOOKUP)` | **Web UI** | [Your Repo Actions Tab](https://github.com/temitayocharles/brownfield-fastapi-gitops/actions) • [GitHub Packages (GHCR)](https://github.com/temitayocharles?tab=packages) *(replace username with your fork if forked)* |
| **7** | **k3d** `(CREATE)` | **Local CLI** | [k3d Docs](https://k3d.io/) |
| **8** | **Argo CD** `(CREATE)` | **Web UI + Local CLI** | [Argo CD Local Web UI (`https://localhost:8080`)](https://localhost:8080) • [Argo CD Docs](https://argo-cd.readthedocs.io/) |
| **9** | **kubectl** `(LOOKUP)` | **Local CLI** | [kubectl Reference](https://kubernetes.io/docs/reference/kubectl/) |

---

## Quick Reference: Files & Exact Line Numbers

| File (inside `brownfield-fastapi-gitops/`) | Action | Exact Lines | What Changes |
| :--- | :--- | :--- | :--- |
| `main.py` | **Modify** | Lines **6–8** | Return `"service": "fastapi-sample"` on `/` to satisfy `tests/test_main.py` line **11**. |
| `.secrets.baseline` | **Create** | New file | Generate baseline for `detect-secrets`. |
| `Dockerfile` | **Replace** | Lines **1–13** | Convert single-stage `python:3.12` to multi-stage `python:3.12-slim` + non-root user. |
| `kustomize/base/deployment.yaml` | **Keep** | Line **19** | `image: fastapi-sample:latest` stays generic; overlays override it per environment. |
| `kustomize/overlays/staging/kustomization.yaml` | **Create** | New file | Staging namespace + pinned GHCR image tag. |
| `kustomize/overlays/production/replicas-patch.yaml` | **Create** | New file | Sets `replicas: 2` in production. |
| `kustomize/overlays/production/kustomization.yaml` | **Create** | New file | Production namespace + replicas patch + pinned GHCR image tag. |
| `.github/workflows/ci.yml` | **Replace** | Lines **1–38** | Replace broken `scan` (lines **21–30**) & fake `deploy` (lines **32–38**) with `test`, `build`, `scan` + GHCR push via `GITHUB_TOKEN` + `$RUNNER_TEMP/bin/trivy`. |
| `argocd/application-staging.yaml` | **Create** | New file | Declarative Argo CD `Application` for `staging` (or configure directly in Argo CD Web UI). |
| `RUNBOOK.md` | **Modify** | Lines **19–99** | Fill in every `TODO:` placeholder across Prerequisites and Sections 1–10. |

---

## macOS Prerequisites Check

```bash
xcode-select --install
brew install python@3.12 kubectl k3d kustomize trivy argocd
docker info >/dev/null && echo "Docker OK"
```

---

## Step 1: Brave Browser (LOOKUP) — Inspect the Red CI Pipeline

- **Open in Brave Browser:** [GitHub Actions Runs](https://github.com/temitayocharles/brownfield-fastapi-gitops/actions) *(or your fork's `/actions` URL)*

### 🎙️ Say First
> *"Step 1: I'm opening the repository's GitHub Actions tab in Brave Browser to inspect the red CI pipeline run and read the exact failure logs from the `test` and `scan` jobs before changing any code."*

### Action: Inspect the Failing Workflow Logs
Click the latest red run for `.github/workflows/ci.yml` and point out:
1. **`test` job:** fails on `tests/test_main.py` line **11** (`KeyError: 'service'`) because `main.py` lines **6–8** don't return `"service": "fastapi-sample"`.
2. **`scan` job:** fails on `.github/workflows/ci.yml` line **26** (`trivy: command not found` and `fastapi-sample:latest` was never built) and line **30** (`.secrets.baseline` is missing).
3. **`deploy` job (lines 32–38):** skipped, and only echoes `"deploying fastapi-sample"` instead of using GitOps.

### 🎙️ Say After Inspecting
> *"Now we know the exact root causes: a missing `service` key in `main.py`, a missing `.secrets.baseline` file, an unbuilt single-stage container image with no installed `trivy` scanner, and a fake `deploy` job in CI. Let's switch to Positron to fix the code and security scan config."*

---

## Step 2: Positron by Posit (MODIFY) — Fix Tests & Security Scan Config

- **Tool:** [Positron by Posit](https://positron.posit.co/) (open the `brownfield-fastapi-gitops` folder)

### 🎙️ Say First
> *"Step 2: In Positron, I'm going to fix the failing unit test by updating the API contract in `main.py` lines 6 to 8—rather than weakening `tests/test_main.py`—and then generate the missing `.secrets.baseline` file for `detect-secrets`."*

### Action 2a: Fix `main.py` (Lines **6–8**)

**Before (`main.py`, lines 6–8):**
```python
@app.get("/")
def root():
    return {"message": "Hello from the sample service"}
```

**After (`main.py`, lines 6–8):**
```python
@app.get("/")
def root():
    return {
        "service": "fastapi-sample",
        "message": "Hello from the sample service",
    }
```

### 🎙️ Say Before Running Tests & Creating `.secrets.baseline`
> *"Let's open Positron's integrated terminal, run `pytest -q` to confirm both tests pass, and generate a clean `.secrets.baseline` while excluding our local `.venv`."*

### Action 2b: Run Tests & Generate `.secrets.baseline`
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt detect-secrets
pytest -q
```
**Expected output:** `2 passed`

```bash
detect-secrets scan --exclude-files '\.venv/.*' > .secrets.baseline
detect-secrets scan --baseline .secrets.baseline --exclude-files '\.venv/.*'
echo "Secret scan exit code: $?"
```
**Expected output:** exit `0`, no findings shown.

### 🎙️ Say After Output Appears
> *"Both unit tests pass and our secret scan baseline exits 0 with no findings. Next, let's work with Docker to convert the single-stage Dockerfile to a slim multi-stage image, compare sizes, and verify the image scanner."*

---

## Step 3: Docker (CREATE) — Multi-Stage Build, Size Check & Scanner Proof

- **Platform Links:** [Docker Desktop](https://www.docker.com/products/docker-desktop/) (local GUI + daemon) • [Docker Hub `python` images](https://hub.docker.com/_/python)
- **Web vs. Local note:** Base images (`python:3.12-slim`) live on Docker Hub and your published image will live on GitHub Packages (GHCR), while building and scanning the container locally uses Docker Desktop / CLI.

### 🎙️ Say First (Before Measuring Baseline)
> *"Step 3: Right now `Dockerfile` lines 1 to 13 use a single-stage `FROM python:3.12` image (~1 GB). First I'll build the original single-stage image so we have a real size baseline for `RUNBOOK.md`, then I'll replace it with a multi-stage `python:3.12-slim` build running as a non-root user."*

### Action 3a: Build & Measure Single-Stage Baseline
```bash
docker build -t fastapi-sample:single .
docker images fastapi-sample:single
```
*(Record this size for `RUNBOOK.md` line **65**.)*

### Action 3b: Replace `Dockerfile` (Lines **1–13**)
```dockerfile
# Stage 1: Build wheels
FROM python:3.12-slim AS builder

WORKDIR /build
COPY requirements.txt .
RUN pip wheel --no-cache-dir --wheel-dir /wheels -r requirements.txt

# Stage 2: Minimal runtime
FROM python:3.12-slim AS runtime

WORKDIR /app
COPY --from=builder /wheels /wheels
RUN pip install --no-cache-dir /wheels/* && rm -rf /wheels

COPY main.py .

RUN useradd --create-home --shell /usr/sbin/nologin appuser
USER appuser

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 🎙️ Say Before Building Multi-Stage Image & Running Trivy
> *"Now I'll build the multi-stage image, compare sizes with `docker images`, smoke-test `/health`, and scan it with Trivy for zero `CRITICAL` findings."*

### Action 3c: Build Multi-Stage, Compare Sizes, Smoke-Test & Scan
```bash
docker build -t fastapi-sample:multi .
docker images fastapi-sample
docker run --rm -d --name fastapi-check -p 8000:8000 fastapi-sample:multi
curl -i http://localhost:8000/health
docker stop fastapi-check

trivy image --severity CRITICAL --exit-code 1 fastapi-sample:multi
```
**Expected output:** Dramatic size reduction vs. `single`, `/health` returns `200 OK`, and Trivy exits `0` with zero `CRITICAL` findings.

### 🎙️ Say Before Running the `RUNNER_TEMP` Adversarial `PATH` Test
> *"Section 4 of `RUNBOOK.md` also requires proving our scanner binary against `PATH` hijacking. I'll place a competing decoy `trivy` binary returning exit code 42 at the front of `PATH`, show that bare `trivy` hits the decoy, and prove that invoking our pinned `$RUNNER_TEMP/bin/trivy` binary bypasses it and exits 0."*

### Action 3d: `RUNNER_TEMP` Binary & Adversarial `PATH` Proof
```bash
export RUNNER_TEMP="$(mktemp -d)"
mkdir -p "$RUNNER_TEMP/bin" "$RUNNER_TEMP/evil"
cp "$(which trivy)" "$RUNNER_TEMP/bin/trivy"

cat <<'EOF' > "$RUNNER_TEMP/evil/trivy"
#!/bin/sh
echo "Competing decoy trivy executed!" >&2
exit 42
EOF
chmod +x "$RUNNER_TEMP/evil/trivy"

PATH="$RUNNER_TEMP/evil:$PATH" trivy --version
echo "Bare trivy exit code: $?"

PATH="$RUNNER_TEMP/evil:$PATH" "$RUNNER_TEMP/bin/trivy" --version
echo "Pinned RUNNER_TEMP trivy exit code: $?"

rm -rf "$RUNNER_TEMP/evil"
trivy --version
```
**Expected output:** Bare `trivy` exits `42`; pinned `"$RUNNER_TEMP/bin/trivy"` exits `0`; clean `PATH` exits `0`.

### 🎙️ Say After Output Appears
> *"Our container is slim, healthy, passes Trivy with zero criticals, and we've proved the `$RUNNER_TEMP/bin/trivy` pinning pattern. Next, let's create our Kustomize overlays for GitOps."*

---

## Step 4: Kustomize (CREATE) — Generate GitOps Overlays & Patches

- **Docs Link:** [Kustomize Official Docs](https://kustomize.io/) (local CLI; manifests are stored in Git for Argo CD)

### 🎙️ Say First
> *"Step 4: Looking at `kustomize/base/deployment.yaml` line 19, the image is `fastapi-sample:latest`. Instead of editing base per environment, I'm creating `staging` and `production` Kustomize overlays that inherit `kustomize/base`, assign their own namespaces, pin immutable GHCR image tags, and scale `production` to 2 replicas via a patch."*

### Action 4a: Create `kustomize/overlays/staging/kustomization.yaml`
*(Replace `<YOUR_GITHUB_USERNAME>` with your lowercase GitHub username; `<IMAGE_TAG>` gets pinned to the exact CI SHA in Step 6.)*

```yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization

namespace: staging

resources:
  - ../../base

images:
  - name: fastapi-sample
    newName: ghcr.io/<YOUR_GITHUB_USERNAME>/brownfield-fastapi-gitops
    newTag: <IMAGE_TAG>
```

### Action 4b: Create `kustomize/overlays/production/replicas-patch.yaml`
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: fastapi-sample
spec:
  replicas: 2
```

### Action 4c: Create `kustomize/overlays/production/kustomization.yaml`
```yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization

namespace: production

resources:
  - ../../base

patches:
  - path: replicas-patch.yaml

images:
  - name: fastapi-sample
    newName: ghcr.io/<YOUR_GITHUB_USERNAME>/brownfield-fastapi-gitops
    newTag: <IMAGE_TAG>
```

### 🎙️ Say Before Validating
> *"Let's run `kustomize build` on both overlays to verify the generated Kubernetes YAML is clean before wiring up CI."*

### Action 4d: Validate Overlays
```bash
kustomize build kustomize/overlays/staging
kustomize build kustomize/overlays/production
```

### 🎙️ Say After Output Appears
> *"Both `staging` and `production` overlays render cleanly with the right namespaces, replica counts, and GHCR image references. Now back to Positron to update `.github/workflows/ci.yml` and push."*

---

## Step 5: Positron by Posit (MODIFY) — Update CI Workflow & Commit

- **Tool:** [Positron by Posit](https://positron.posit.co/) • [GitHub Actions Reference](https://docs.github.com/en/actions)

### 🎙️ Say First
> *"Step 5: Back in Positron, I'm replacing `.github/workflows/ci.yml` lines 1 to 38 with three clean jobs—`test`, `build`, and `scan`—and removing the fake `deploy` job completely. `build` creates our multi-stage image and passes it to `scan`. `scan` runs `detect-secrets`, installs Trivy into `$RUNNER_TEMP/bin/trivy`, fails on any `CRITICAL` CVE, and only if both scans pass does it push the image to GHCR using GitHub's built-in short-lived `GITHUB_TOKEN`."*

### Action 5a: Replace `.github/workflows/ci.yml` (Lines **1–38**)
```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read
  packages: write

env:
  REGISTRY: ghcr.io

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run tests
        run: pytest -q

  build:
    runs-on: ubuntu-latest
    needs: [test]
    outputs:
      image_tag: ${{ steps.meta.outputs.image_tag }}
    steps:
      - uses: actions/checkout@v4

      - name: Compute image tag
        id: meta
        run: |
          REPO_LOWER="$(echo "${GITHUB_REPOSITORY}" | tr '[:upper:]' '[:lower:]')"
          SHORT_SHA="${GITHUB_SHA::7}"
          echo "image_tag=${REGISTRY}/${REPO_LOWER}:${SHORT_SHA}" >> "$GITHUB_OUTPUT"

      - name: Build multi-stage Docker image
        run: docker build -t "${{ steps.meta.outputs.image_tag }}" .

      - name: Save image artifact for scan
        run: docker save "${{ steps.meta.outputs.image_tag }}" -o "${RUNNER_TEMP}/image.tar"

      - name: Upload image artifact
        uses: actions/upload-artifact@v4
        with:
          name: container-image
          path: ${{ runner.temp }}/image.tar
          retention-days: 1

  scan:
    runs-on: ubuntu-latest
    needs: [build]
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Secret scan
        run: |
          pip install detect-secrets
          detect-secrets scan --baseline .secrets.baseline
          python -c "import json, sys; d=json.load(open('.secrets.baseline')); sys.exit(1 if d.get('results') else 0)"

      - name: Download built image artifact
        uses: actions/download-artifact@v4
        with:
          name: container-image
          path: ${{ runner.temp }}

      - name: Load image into Docker
        run: docker load -i "${RUNNER_TEMP}/image.tar"

      - name: Install Trivy into RUNNER_TEMP
        env:
          TRIVY_VERSION: "0.58.2"
        run: |
          mkdir -p "${RUNNER_TEMP}/bin"
          curl -sSfL "https://github.com/aquasecurity/trivy/releases/download/v${TRIVY_VERSION}/trivy_${TRIVY_VERSION}_Linux-64bit.tar.gz" \
            | tar -xz -C "${RUNNER_TEMP}/bin" trivy
          chmod +x "${RUNNER_TEMP}/bin/trivy"

      - name: Trivy image scan (explicit RUNNER_TEMP binary, fail on CRITICAL)
        run: |
          "${RUNNER_TEMP}/bin/trivy" image \
            --severity CRITICAL \
            --exit-code 1 \
            --ignore-unfixed \
            "${{ needs.build.outputs.image_tag }}"

      - name: Log in to GHCR with short-lived GITHUB_TOKEN
        if: github.ref == 'refs/heads/main' && github.event_name == 'push'
        uses: docker/login-action@v3
        with:
          registry: ${{ env.REGISTRY }}
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}

      - name: Push verified image to GHCR
        if: github.ref == 'refs/heads/main' && github.event_name == 'push'
        run: docker push "${{ needs.build.outputs.image_tag }}"
```

### 🎙️ Say Before Committing & Pushing
> *"Now let's commit all our changes—`main.py`, `Dockerfile`, `.secrets.baseline`, `.github/workflows/ci.yml`, and `kustomize/overlays/`—and push to `main` to trigger the new pipeline."*

### Action 5b: Commit & Push
```bash
git add main.py Dockerfile .secrets.baseline .github/workflows/ci.yml kustomize/overlays/
git commit -m "fix: repair tests, multi-stage Dockerfile, CI scan/push, and Kustomize overlays"
git push origin main
```

---

## Step 6: GitHub Actions (LOOKUP) — Verify Green Run & Pin Image Tag

- **Open in Brave Browser:**
  - [GitHub Actions Tab](https://github.com/temitayocharles/brownfield-fastapi-gitops/actions) *(or your fork's `/actions` URL)*
  - [GitHub Packages (GHCR)](https://github.com/temitayocharles?tab=packages) *(or your GitHub profile `?tab=packages`)*

### 🎙️ Say First
> *"Step 6: Let's watch the new GitHub Actions workflow run in the browser and verify that `test`, `build`, and `scan` all turn green and publish our verified image to GHCR."*

### Action 6a: Verify Green Jobs & Package Visibility
1. Confirm **`test`** (`2 passed`), **`build`**, and **`scan`** (clean secret scan + zero `CRITICAL` Trivy findings + GHCR push) are all **green**.
2. Copy the 7-character SHA image tag from the `build`/`scan` logs.
3. Open **GitHub Packages** → `brownfield-fastapi-gitops` → **Package settings** → set visibility to **Public** so our local `k3d` cluster can pull it cleanly.

### 🎙️ Say After Seeing Green Pipeline (Before Pinning Tag)
> *"All three jobs are green and our verified image is live in GHCR. I'll now pin that exact 7-character SHA tag in `kustomize/overlays/staging/kustomization.yaml` line 12 and `kustomize/overlays/production/kustomization.yaml` line 15, then push to Git."*

### Action 6b: Pin Exact SHA Tag in Overlays & Push
```bash
# After updating newTag: <7-CHAR-SHA> in both overlay kustomization.yaml files:
git add kustomize/overlays/
git commit -m "chore(gitops): pin staging and production to verified image tag"
git push origin main
```

---

## Step 7: k3d (CREATE) — Create Local Kubernetes Cluster & Install Argo CD

- **Docs Link:** [k3d Official Docs](https://k3d.io/) (local CLI backed by Docker Desktop)

### 🎙️ Say First
> *"Step 7: Now I'm creating a local Kubernetes cluster named `gitops-demo` using `k3d`, installing Argo CD into the `argocd` namespace, and port-forwarding the Argo CD web UI to `https://localhost:8080`."*

### Action: Spin Up `k3d` Cluster & Install Argo CD
```bash
k3d cluster create gitops-demo --wait
kubectl cluster-info

kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl rollout status deployment/argocd-server -n argocd --timeout=180s

# Print initial Argo CD admin password
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d; echo

# Port-forward Argo CD Web UI (leave running in a dedicated terminal tab)
kubectl port-forward svc/argocd-server -n argocd 8080:443
```
**Expected output:** `deployment "argocd-server" successfully rolled out` and initial admin password printed.

### 🎙️ Say After Cluster & Argo CD Are Ready
> *"Our `gitops-demo` cluster is up and Argo CD is ready at `https://localhost:8080`. Let's open the Argo CD UI and set up our GitOps application."*

---

## Step 8: Argo CD (CREATE) — Set Up GitOps App & Rollback Drill

- **Web UI Link:** [Argo CD Local Web UI (`https://localhost:8080`)](https://localhost:8080) *(login: `admin` + password from Step 7)* • [Argo CD Docs](https://argo-cd.readthedocs.io/)

### 🎙️ Say First
> *"Step 8: I'm registering an Argo CD `Application` named `fastapi-sample-staging` that tracks `kustomize/overlays/staging` on `main` with automated sync, prune, and self-heal enabled. Notice we never run `kubectl apply` on the FastAPI app manifests—Argo CD reconciles everything strictly from Git."*

### Action 8a: Create & Register `argocd/application-staging.yaml` *(or use the "+ NEW APP" button in Argo CD Web UI)*
```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: fastapi-sample-staging
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/<YOUR_GITHUB_USERNAME>/brownfield-fastapi-gitops.git
    targetRevision: main
    path: kustomize/overlays/staging
  destination:
    server: https://kubernetes.default.svc
    namespace: staging
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
```

```bash
kubectl apply -f argocd/application-staging.yaml
```
Open [https://localhost:8080](https://localhost:8080) in Brave Browser and show **`fastapi-sample-staging`** turning **`Synced`** and **`Healthy`**.

### 🎙️ Say Before the GitOps Rollback Drill
> *"Argo CD has synced `fastapi-sample-staging` and shows `Synced` and `Healthy`. Now let's run the rollback drill required by `RUNBOOK.md`: I'll ship a tiny v2 change in `main.py` line 8, update the staging overlay tag once CI publishes v2, and then revert via Git only—never touching the cluster directly."*

### Action 8b: Ship v2 & Roll Back via Git Only
1. Add `"version": "v2",` to `main.py` line **8**, commit, push, wait for green CI, and update `newTag:` in `kustomize/overlays/staging/kustomization.yaml` (line **12**) to `<V2_SHA>`.
2. Confirm Argo CD syncs to `<V2_SHA>`.
3. Roll back using Git only:

```bash
git revert HEAD --no-edit
git push origin main
```
Watch [https://localhost:8080](https://localhost:8080) automatically reconcile back to **`Synced`** and **`Healthy`** on the previous revision.

### 🎙️ Say After Rollback Reconciles
> *"Argo CD detected the Git revert automatically and rolled the deployment back to the previous image with zero manual cluster commands. Let's verify everything in the cluster with `kubectl` and finish `RUNBOOK.md`."*

---

## Step 9: kubectl (LOOKUP) — Verify Pods, Health Endpoint & Finish `RUNBOOK.md`

- **Docs Link:** [kubectl CLI Reference](https://kubernetes.io/docs/reference/kubectl/) (local CLI)

### 🎙️ Say First
> *"Step 9: Finally, I'm using `kubectl` to inspect the synced pods and services in the `staging` namespace, confirm the running container is on our exact rolled-back GHCR image tag, and verify the live `/health` endpoint returns HTTP 200."*

### Action 9a: Verify Pods, Services, Image Tag & `/health` 200
```bash
kubectl get application fastapi-sample-staging -n argocd
kubectl get pods,svc -n staging
kubectl get pods -n staging -o jsonpath='{.items[0].spec.containers[0].image}'; echo

kubectl port-forward -n staging svc/fastapi-sample 8001:8000 &
curl -i http://localhost:8001/health
```
**Expected output:** `fastapi-sample` pod is `Running` (`1/1`), image matches the previous GHCR SHA, and `/health` returns `HTTP/1.1 200 OK` with `{"status":"ok"}`.

### 🎙️ Say Before Filling In `RUNBOOK.md`
> *"Everything in the cluster is healthy and verified. To wrap up, I'll replace every `TODO:` placeholder in `RUNBOOK.md` (lines 19–99) with the exact commands, image sizes, `RUNNER_TEMP` adversarial test proof, and rollback steps we just demonstrated, then commit and push."*

### Action 9b: Fill In `RUNBOOK.md` (Lines **19–99**) & Commit
- **Lines 19–23 (Prerequisites):** Cluster `gitops-demo` (`k3d`), Argo CD `https://localhost:8080`, Registry `ghcr.io/<YOUR_GITHUB_USERNAME>/brownfield-fastapi-gitops`.
- **Lines 31–35 (Section 1 — Pipeline):** `.github/workflows/ci.yml`; jobs `test`, `build`, `scan`; green run = 2/2 tests, clean secret scan, 0 CRITICAL Trivy, GHCR push on `main`.
- **Lines 39–41 (Section 2 — Tests):** `pytest -q` → `2 passed` (exit `0`).
- **Lines 45–49 (Section 3 — Secret scan):** `detect-secrets scan --baseline .secrets.baseline` → exit `0`, no findings; on failure, `scan` fails before `docker push` so deploy is skipped.
- **Lines 53–57 (Section 4 — Scanner binary proof):** `${RUNNER_TEMP}/bin/trivy`; competing binary first on `PATH` causes bare `trivy` to exit `42`, while `"${RUNNER_TEMP}/bin/trivy"` exits `0`; removing competing binary restores clean pass.
- **Lines 61–65 (Section 5 — Build image):** `docker build -t fastapi-sample:multi .`; Stage 2 uses `FROM python:3.12-slim AS runtime` + `appuser`; record single-stage vs. multi-stage sizes from Step 3.
- **Lines 69–71 (Section 6 — Scan image):** `"${RUNNER_TEMP}/bin/trivy" image --severity CRITICAL --exit-code 1 --ignore-unfixed <image>` → zero `CRITICAL` findings.
- **Lines 75–79 (Section 7 — GitOps deploy):** Overlays `kustomize/overlays/staging` & `kustomize/overlays/production`; Argo CD App `fastapi-sample-staging`; confirm `Synced` and `Healthy`.
- **Lines 83–85 (Section 8 — Confirm rollout):** `kubectl get pods -n staging -o jsonpath='{.items[0].spec.containers[0].image}'`; `curl -i http://localhost:8001/health` → HTTP `200`.
- **Lines 89–91 (Section 9 — Roll back):** `git revert <bad-overlay-commit> --no-edit && git push origin main`; confirm `Synced` & `Healthy` on previous revision, pods on previous image, `/health` `200`.
- **Lines 95–99 (Section 10 — Failure triage):** First 3 checks: (1) GitHub Actions logs, (2) `kubectl describe application fastapi-sample-staging -n argocd`, (3) `kubectl describe pod -n staging` & `kubectl logs -n staging -l app=fastapi-sample`. Red `test` = unit/contract failure (`build`/`scan` skipped). Failed `scan` = secret or `CRITICAL` CVE found (GHCR push skipped).

```bash
git add RUNBOOK.md
git commit -m "docs: complete GitOps deployment and rollback runbook"
git push origin main
```

### 🎙️ Closing Narration
> *"And that completes all nine steps: we diagnosed the red pipeline in Brave Browser, fixed the tests and security config in Positron, built and verified a slim multi-stage container with Docker, created clean Kustomize overlays, shipped a hardened GitHub Actions pipeline with `GITHUB_TOKEN` and `$RUNNER_TEMP/bin/trivy`, deployed to `k3d` via Argo CD with a proven Git-only rollback, verified `/health` with `kubectl`, and completed `RUNBOOK.md`."*
