.PHONY: help install dev-install test api-tests ui-tests performance security lint format \
        docker-build docker-run docker-clean allure-report clean docs pre-commit

# Цвета для вывода
RED=\033[0;31m
GREEN=\033[0;32m
YELLOW=\033[0;33m
BLUE=\033[0;34m
NC=\033[0m # No Color

help:
    @echo -e "\nAdvanced QA Framework Commands:\n"
    @echo -e "Development:"
    @echo "  make install         - Install production dependencies"
    @echo "  make dev-install     - Install all dependencies including dev"
    @echo "  make pre-commit      - Install pre-commit hooks"
    @echo ""
    @echo -e "Testing:"
    @echo "  make test            - Run all tests"
    @echo "  make api-tests       - Run API tests only"
    @echo "  make ui-tests        - Run UI tests only"
    @echo "  make performance     - Run performance tests"
    @echo "  make security        - Run security tests"
    @echo "  make smoke           - Run smoke tests"
    @echo "  make regression      - Run regression tests"
    @echo ""
    @echo -e "Code Quality:"
    @echo "  make lint            - Run all linters"
    @echo "  make format          - Format code with black and isort"
    @echo "  make type-check      - Run type checking with mypy"
    @echo "  make security-check  - Run security checks"
    @echo ""
    @echo -e "Docker:"
    @echo "  make docker-build    - Build Docker image"
    @echo "  make docker-run      - Run tests in Docker"
    @echo "  make docker-clean    - Clean Docker containers and images"
    @echo ""
    @echo -e "Reports:"
    @echo "  make allure-report   - Generate and open Allure report"
    @echo "  make html-report     - Generate HTML report"
    @echo "  make coverage        - Generate coverage report"
    @echo ""
    @echo -e "Utilities:"
    @echo "  make clean           - Clean up generated files"
    @echo "  make docs            - Generate documentation"
    @echo "  make update-deps     - Update dependencies"
    @echo ""

install:
    @echo -e "Installing production dependencies..."
    pip install -r requirements.txt
    playwright install --with-deps chromium firefox

dev-install:
    @echo -e "Installing all dependencies..."
    pip install -r requirements.txt
    pip install black flake8 mypy isort pylint bandit safety pre-commit
    playwright install --with-deps chromium firefox webkit
    pre-commit install

pre-commit:
    @echo -e "Running pre-commit on all files..."
    pre-commit run --all-files

test:
    @echo -e "Running all tests..."
    pytest tests/ -v \
        --alluredir=allure-results \
        --html=reports/html/report.html \
        --junitxml=reports/junit/junit.xml \
        --cov=src \
        --cov-report=html:reports/coverage

api-tests:
    @echo -e "Running API tests..."
    pytest tests/api/ -v -m api \
        --alluredir=allure-results/api \
        --cov=src/api \
        --cov-report=html:reports/coverage-api

ui-tests:
    @echo -e "Running UI tests..."
    pytest tests/ui/ -v -m ui \
        --alluredir=allure-results/ui \
        --html=reports/html/ui-report.html

performance:
    @echo -e "Running performance tests..."
    pytest tests/performance/ -v -m performance \
        --alluredir=allure-results/performance
    @echo -e "Running Locust load tests..."
    locust -f locust/locustfile.py --headless -u 100 -r 10 -t 1m --html=reports/locust-report.html

security:
    @echo -e "Running security tests..."
    pytest tests/security/ -v -m security
    bandit -r src -f html -o reports/bandit-report.html
    safety check --json -o reports/safety-report.json

smoke:
    @echo -e "Running smoke tests..."
    pytest tests/ -v -m smoke \
        --alluredir=allure-results/smoke

regression:
    @echo -e "Running regression tests..."
    pytest tests/ -v -m regression \
        --alluredir=allure-results/regression

lint:
    @echo -e "Running linters..."
    flake8 src tests --count --max-complexity=10
    black --check src tests
    isort --check-only src tests
    pylint src --exit-zero

format:
    @echo -e "Formatting code..."
    black src tests
    isort src tests

type-check:
    @echo -e "Running type checking..."
    mypy src --ignore-missing-imports

security-check:
    @echo -e "Running security checks..."
    bandit -r src -f json -o reports/bandit-report.json
    safety check --json -o reports/safety-report.json

docker-build:
    @echo -e "Building Docker image..."
    docker build -t qa-framework:latest -f docker/Dockerfile .

docker-run:
    @echo -e "Running tests in Docker..."
    docker-compose -f docker/docker-compose.yml up --build tests

docker-clean:
    @echo -e "Cleaning Docker containers and images..."
    docker-compose -f docker/docker-compose.yml down -v --rmi all
    docker system prune -f

allure-report:
    @echo -e "Generating Allure report..."
    allure generate allure-results -o allure-report --clean
    @echo -e "Opening Allure report..."
    allure open allure-report

html-report:
    @echo -e "Generating HTML report..."
    pytest tests/ --html=reports/html/full-report.html --self-contained-html

coverage:
    @echo -e "Generating coverage report..."
    pytest tests/ --cov=src --cov-report=html:reports/coverage
    @echo -e "Coverage report available at: reports/coverage/index.html"

docs:
    @echo -e "Generating documentation..."
    pdoc src --html -o docs/api --force
    @echo -e "Documentation available at: docs/api/index.html"

update-deps:
    @echo -e "Updating dependencies..."
    pip install --upgrade pip
    pip install -r requirements.txt --upgrade
    pip freeze > requirements.txt

clean:
    @echo -e "Cleaning up..."
    rm -rf \
        allure-results \
        allure-report \
        reports \
        screenshots \
        videos \
        logs \
        .pytest_cache \
        .coverage \
        htmlcov \
        .mypy_cache \
        __pycache__ \
        *.pyc \
        *.pyo \
        *.pyd \
        .Python \
        *.egg-info \
        dist \
        build
    find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
    find . -type f -name "*.pyc" -delete
    find . -type f -name "*.pyo" -delete
    find . -type f -name "*.pyd" -delete
    find . -type f -name ".coverage" -delete
    @echo -e "Clean complete!"

.PHONY: init
init: install dev-install pre-commit
    @echo -e "Framework initialized successfully!"
    @echo -e "Next steps:"
    @echo "1. Copy .env.example to .env and configure"
    @echo "2. Run 'make test' to verify installation"
    @echo "3. Check out the README.md for more information"
