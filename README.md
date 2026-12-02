# LibOps

**LibOps** is a full-stack library management system with a FastAPI/PostgreSQL backend, React/Vite/TypeScript frontend, Dockerized deployment, Terraform AWS infrastructure, and a Jenkins + SonarQube + Trivy CI/CD pipeline.

## Tech Stack

- **Backend:** FastAPI, SQLAlchemy, Alembic, PostgreSQL, Pydantic Settings, Ruff, Pytest
- **Frontend:** React, TypeScript, Vite, Nginx, Oxlint
- **Infrastructure & CI/CD:** Docker Compose, Jenkins, SonarQube, Trivy, Terraform

---

## Quick Start (Docker Compose — Recommended)

Ensure the external `jenkins_home` volume exists on a brand-new host:
```bash
docker volume create jenkins_home
```

Start the full local stack (`db`, `backend`, `frontend`, `jenkins`, `sonarqube`):
```bash
docker compose up -d --build
```

> Fresh PostgreSQL initialization automatically runs [01-init-sonarqube.sh](scripts/postgres-init/01-init-sonarqube.sh) to create the `sonarqube` database and role, so SonarQube boots cleanly even after `docker compose down -v`.

### Service URLs
- **Frontend (Nginx + API/Static proxy):** http://localhost:5174
- **Backend API:** http://localhost:8000
- **API Documentation (Swagger):** http://localhost:8000/docs
- **Jenkins:** http://localhost:8081
- **SonarQube:** http://localhost:9000 (initial default login on a fresh DB: `admin` / `admin`)

### Stop or Reset the Stack
```bash
# Stop containers (preserve data)
docker compose down

# Stop containers and wipe PostgreSQL + SonarQube data (external jenkins_home is preserved)
docker compose down -v
```

---

## Local Development (Manual Hot-Reload)

1. **Start PostgreSQL:**
   ```bash
   docker compose up -d db
   ```

2. **Run the Backend:**
   ```bash
   cd backend
   uv run alembic upgrade head
   uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
   ```
   *(If Windows throws `[WinError 10013]` on port `8000`, use `--port 8001` and set `VITE_API_URL=http://localhost:8001/api/v1` for Vite.)*

3. **Run the Frontend:**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
   Access Vite at `http://localhost:5173`.

---

## Quality Assurance & CI/CD Pipeline

### Local Quality Checks
Run backend lint (`ruff`), backend unit tests (`pytest`), frontend lint (`oxlint`) + production build (`tsc -b && vite build`), and optional Trivy container image scans:
```bash
bash scripts/quality.sh
# Or skip container image scanning:
bash scripts/quality.sh --skip-trivy
```
*(On Windows, execute `scripts/quality.sh` with Git Bash, or run `uv run ruff check .`, `uv run pytest -v`, `npm run lint`, and `npm run build` directly in PowerShell.)*

### Jenkins CI Pipeline (`Jenkinsfile`)
The Jenkins pipeline executes in the following order:
1. **Checkout** source from Git.
2. **Setup Environment** (`libops-env` -> `backend/.env`).
3. **Quality Checks** (`./scripts/quality.sh --skip-trivy`).
4. **SonarQube Analysis** (`sonar-scanner` against `http://sonarqube:9000` using [sonar-project.properties](sonar-project.properties)).
5. **Quality Gate** (`waitForQualityGate`).
6. **Docker Build** (`isshin693/libops-backend` & `isshin693/libops-frontend` with `${BUILD_ID}` and `latest` tags).
7. **Vulnerability Scan** (`trivy image` against the newly built `${BUILD_ID}` images).
8. **Docker Push** (pushes tagged and `latest` images to Docker Hub).

To launch Jenkins standalone on `libops_net`:
```bash
bash scripts/start-jenkins.sh
```

---

## Production Deployment & Infrastructure

Production runs via [docker-compose.prod.yml](docker-compose.prod.yml) (Nginx serves port `80` and proxies `/api/` and `/static/` to `backend:8000`):

1. Configure `.env` in the root directory:
   ```env
   DB_USER=appuser
   DB_PASSWORD=your_super_secret_password
   DB_NAME=libops
   SECRET_KEY=generate_a_random_32_char_string
   S3_BUCKET=libops-book-covers
   AWS_REGION=us-east-1
   DOCKER_IMAGE_BACKEND=isshin693/libops-backend
   DOCKER_IMAGE_FRONTEND=isshin693/libops-frontend
   ```

2. Deploy with Compose or [scripts/deploy.sh](scripts/deploy.sh):
   ```bash
   docker compose -f docker-compose.prod.yml up -d
   ```

AWS infrastructure definitions (`VPC`, `EC2`, `IAM`, `S3`, `CloudWatch`) live under `terraform/`.

---

*For step-by-step troubleshooting, reset instructions, and end-to-end verification details, see the [Run Guide](run_guide.md).*
