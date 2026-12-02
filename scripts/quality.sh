#!/bin/bash
set -e

# Anchor to project root regardless of where the script is invoked from
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PROJECT_ROOT"

SKIP_TRIVY="${SKIP_TRIVY:-false}"
if [ "${1:-}" = "--skip-trivy" ]; then
    SKIP_TRIVY="true"
fi

echo "====================================="
echo "   LibOps Quality Assurance Checks   "
echo "====================================="

echo "[1/4] Running Ruff Linter (Backend)..."
cd backend
uv run ruff check .
echo "Ruff Linter passed!"

echo ""
echo "[2/4] Running Pytest (Backend)..."
uv run pytest --cov=app --cov-report=xml --cov-report=term
echo "Pytest passed!"
cd ..

echo ""
echo "[3/4] Running Frontend Lint & Build Check..."
if command -v npm &> /dev/null && [ -d "frontend/node_modules" ]; then
    cd frontend
    npm run lint
    npm run build
    cd ..
    echo "Frontend lint and build passed!"
else
    echo "npm or frontend/node_modules not available locally; frontend build will be validated in Docker."
fi

echo ""
echo "[4/4] Running Trivy Vulnerability Scanner..."
if [ "$SKIP_TRIVY" = "true" ]; then
    echo "Skipping Trivy image scan (--skip-trivy)."
elif command -v trivy &> /dev/null; then
    trivy image "${DOCKER_IMAGE_BACKEND:-isshin693/libops-backend}"
    echo ""
    trivy image "${DOCKER_IMAGE_FRONTEND:-isshin693/libops-frontend}"
else
    echo "Trivy is not installed locally. Skipping image scan."
    echo "To scan, run: docker run --rm -v /var/run/docker.sock:/var/run/docker.sock aquasec/trivy image ${DOCKER_IMAGE_BACKEND:-isshin693/libops-backend}"
fi

echo ""
echo "====================================="
echo "   All Quality Checks Passed!        "
echo "====================================="
