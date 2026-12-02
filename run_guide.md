# LibOps Run Guide

This guide covers running LibOps locally, resetting and operating Jenkins + SonarQube, running quality checks end-to-end, and deploying to production.

---

## 1. Local Development (Docker Compose — Recommended)

### Prerequisites
- Docker Desktop running
- Ensure the external `jenkins_home` volume exists before the first Compose run:
  ```bash
  docker volume create jenkins_home
  ```

### Start the Full Stack
From `e:\LibOps`, run:
```bash
docker compose up -d --build
```

What happens automatically on startup:
1. `libops_db` (`postgres:15-alpine`) initializes both the `libops` application database and the `sonarqube` database/user via `scripts/postgres-init/01-init-sonarqube.sh`.
2. `libops_backend` waits until Postgres is healthy, runs `alembic upgrade head`, and starts Uvicorn on port `8000`.
3. `libops_frontend` serves the React SPA on port `5174` and proxies `/api/` and `/static/` to `backend:8000` via `frontend/nginx.conf`.
4. `libops_jenkins` and `libops_sonarqube` start attached to the shared `libops_net` bridge network.

### Service URLs
- **Frontend (Nginx):** http://localhost:5174
- **Backend API:** http://localhost:8000
- **Health Check:** http://localhost:8000/health
- **Swagger UI:** http://localhost:8000/docs
- **Jenkins:** http://localhost:8081
- **SonarQube:** http://localhost:9000

### Stop or Wipe the Stack
```bash
# Stop and remove containers (preserves DB and SonarQube volumes)
docker compose down

# Wipe Postgres + SonarQube volumes and start fresh (external jenkins_home is preserved)
docker compose down -v
docker compose up -d --build
```
> **Note:** On a fresh volume wipe, SonarQube runs initial database migrations for ~30–60 seconds. During that window `http://localhost:9000/api/system/status` reports `STARTING` before transitioning to `UP`.

---

## 2. Local Development (Manual Hot-Reload)

1. **Start PostgreSQL:**
   ```powershell
   docker compose up -d db
   ```

2. **Start the Backend (`e:\LibOps\backend`):**
   ```powershell
   uv run alembic upgrade head
   uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
   ```
   - **Windows Port `8000` Note:** If Windows blocks binding port `8000` with `[WinError 10013]`, stop any conflicting Docker backend container or run on `--port 8001` and set `$env:VITE_API_URL = "http://localhost:8001/api/v1"` before running Vite.

3. **Start the Frontend (`e:\LibOps\frontend`):**
   ```powershell
   npm install
   npm run dev
   ```
   Open `http://localhost:5173`.

---

## 3. Quality Checks & CI/CD Pipeline

### Local Quality Checks (`scripts/quality.sh`)
- **Backend Ruff + Pytest + Frontend Lint/Build (without Trivy):**
  - **Linux / Git Bash on Windows:**
    ```bash
    bash scripts/quality.sh --skip-trivy
    ```
    *(On Windows, use Git Bash at `"C:\Program Files\Git\bin\bash.exe"` rather than WSL `bash.exe` unless `uv` is also installed inside WSL.)*
  - **PowerShell (step-by-step):**
    ```powershell
    cd e:\LibOps\backend; uv run ruff check .; uv run pytest -v
    cd e:\LibOps\frontend; npm run lint; npm run build
    ```
- **With Trivy Image Scan** (after images are built):
  ```bash
  bash scripts/quality.sh
  ```

### Jenkins & SonarQube Operations
- **Starting Jenkins via Compose (recommended):** `docker compose up -d jenkins`
- **Starting Jenkins standalone:** `bash scripts/start-jenkins.sh` (automatically ensures the `libops_net` network exists and removes stale `jenkins` / `libops_jenkins` containers).
- **Required Jenkins Credentials (`Manage Jenkins -> Credentials`):**
  - `libops-env` (Secret file -> copied to `backend/.env`)
  - `sonarqube-token` (Secret text -> SonarQube user token)
  - `docker-hub-credentials` (Username/password -> Docker Hub push)
- **After a `docker compose down -v` Reset:**
  1. Wait until SonarQube (`http://localhost:9000/api/system/status`) returns `UP`.
  2. Sign in to SonarQube with the fresh default credentials `admin` / `admin` and set a new password when prompted.
  3. Generate a new User Token in SonarQube (**My Account -> Security -> Tokens**) and update the `sonarqube-token` credential in Jenkins.
  4. Re-add the SonarQube Webhook (**Administration -> Configuration -> Webhooks -> Create**) pointing to `http://jenkins:8080/sonarqube-webhook/` so `waitForQualityGate` receives completion callbacks.
  5. Note that the `LibOps-Pipeline` Jenkins job checks out `Jenkinsfile` from `https://github.com/safiq-gh/.LibOps..git` (`*/main`); commit and push local changes before running a remote SCM pipeline build.

---

## 4. Production Deployment & Terraform

### Production `.env`
Create `.env` on the production host (do **not** use development defaults):
```env
DB_USER=appuser
DB_PASSWORD=your_super_secret_password
DB_NAME=libops
SECRET_KEY=generate_a_random_32_char_string
S3_BUCKET=libops-book-covers
AWS_REGION=us-east-1
DOMAIN_NAME=your-subdomain.duckdns.org
DOCKER_IMAGE_BACKEND=isshin693/libops-backend
DOCKER_IMAGE_FRONTEND=isshin693/libops-frontend
```

### Start Production Stack & Automatic HTTPS (DuckDNS + Caddy)
```bash
docker compose -f docker-compose.prod.yml up -d
```
- **Domain & Free SSL (DuckDNS):** Claim a free subdomain at `duckdns.org` pointing to your EC2 public IP, set `DOMAIN_NAME=your-subdomain.duckdns.org` in `.env` (leave `:80` for plain HTTP over IP), and make sure `terraform/security.tf` (`terraform apply`) has ports `80` and `443` open.
- **Routing:** Caddy listens on ports `80` and `443`, provisions/renews free Let's Encrypt TLS certificates automatically (`Caddyfile`), and forwards traffic to `frontend:80`, which proxies `/api/` and `/static/` internally to `backend:8000`.
- `scripts/deploy.sh` pulls `origin/main`, generates a starter `.env` with `isshin693/libops-*` image names if absent, pulls production images, and starts `docker-compose.prod.yml`.

### Terraform Validation (`e:\LibOps\terraform`)
```powershell
cd e:\LibOps\terraform
terraform validate
```

---

## 5. End-to-End Audit Fixes & Verified Status

### Key Fixes Applied
- **Automated SonarQube DB Initialization:** Added [scripts/postgres-init/01-init-sonarqube.sh](scripts/postgres-init/01-init-sonarqube.sh) and mounted `/docker-entrypoint-initdb.d` in `docker-compose.yml` so fresh Postgres boots always create the `sonarqube` role and database.
- **Nginx Reverse Proxy & Cover Asset Routing:** Configured `location ^~ /api/` and `location ^~ /static/` in [frontend/nginx.conf](frontend/nginx.conf), set `ARG VITE_API_URL=/api/v1` in [frontend/Dockerfile](frontend/Dockerfile), and parameterized `BACKEND_URL` in [docker-compose.prod.yml](docker-compose.prod.yml).
- **CI Pipeline Ordering & Hygiene:** Updated [Jenkinsfile](Jenkinsfile) so `Docker Build` runs before `Vulnerability Scan` (`trivy image ...:${BUILD_ID}`), enhanced [scripts/quality.sh](scripts/quality.sh) with `--skip-trivy` and frontend checks, added `.dockerignore` files in `backend/` and `frontend/`, and excluded `__pycache__`/`*.pyc` in [sonar-project.properties](sonar-project.properties).
- **Script & Infra Alignment:** Attached `scripts/start-jenkins.sh` to `libops_net` (with explicit `name: libops_net` in `docker-compose.yml`), aligned `scripts/deploy.sh` image names to `isshin693/libops-*`, disabled CloudWatch handler attachment during `pytest` in `backend/app/core/logging.py`, and declared the `random` provider in `terraform/main.tf`.
