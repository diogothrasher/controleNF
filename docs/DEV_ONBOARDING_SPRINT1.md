# DEV Onboarding — Sprint 1 Implementation Checklist

**Handoff From:** @architect (Brownfield Discovery PHASES 1-10)
**To:** @dev (Story 4 — pytest setup)
**Date:** 2026-02-24
**Sprint Duration:** Weeks 1-2
**Status:** 🟢 READY TO START

---

## Quick Start (First Day)

### Morning (Hour 1-2)
- [ ] Read this document end-to-end (30 min)
- [ ] Read `docs/stories/epic-technical-debt.md` — **Story 4 section** (1 hour)
- [ ] Skim `docs/prd/technical-debt-assessment.md` for context (30 min)

### Afternoon (Hour 3-4)
- [ ] Setup pytest locally
- [ ] Create `pytest.ini` (template provided below)
- [ ] Create `conftest.py` with first fixture
- [ ] Commit: `test: initialize pytest setup [Story 4]`

### End of Day
- [ ] Verify `pytest --version` works
- [ ] Review `docs/stories/epic-technical-debt.md` Story 4 acceptance criteria one more time
- [ ] Send brief status to team

---

## Prerequisites Check

Before starting, verify:

### System Requirements
```bash
# Python 3.8+
python --version

# pip available
pip --version

# Git ready
git status
```

### Django Project Structure (Verify Exists)
```
app/
├── secon/
│   ├── settings.py ⬅️ Important: verify TEST settings
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── manage.py ⬅️ Important: will use for testing
├── cadastros/
├── documentos/
├── accounts/
└── ... (other apps)
```

### Database Setup
```bash
# Verify SQLite or PostgreSQL is available
# For development:
DB_ENGINE=sqlite DJANGO_DEBUG=true python app/manage.py runserver
# Should start without errors
```

### Current Test Status
```bash
# Check if pytest already exists
pytest --version
# Should output: pytest (version) or pytest command not found ✅
```

---

## Story 4: pytest Setup & Initial Tests

**Status:** NOT STARTED
**Effort:** 5 days
**Owner:** @dev
**Blockers:** None (can start immediately)
**Blocks:** Stories 5-9 (other teams depend on this)

### Acceptance Criteria Checklist

- [ ] **A1.** pytest installed and configured
  - [ ] `pytest.ini` exists in project root
  - [ ] `conftest.py` exists with test fixtures
  - [ ] `pytest --version` returns version info

- [ ] **A2.** Django test database configured
  - [ ] Test database auto-created on `pytest` run
  - [ ] Migrations auto-applied to test DB
  - [ ] Test data cleaned between test runs

- [ ] **A3.** Test fixtures available
  - [ ] `test_user_admin` fixture (ADMIN role user)
  - [ ] `test_user_regular` fixture (USUARIO role user)
  - [ ] `test_fornecedor` fixture (sample supplier)
  - [ ] `test_notafiscal` fixture (sample invoice)

- [ ] **A4.** 10 passing tests minimum
  - [ ] 3 model tests (uniqueness, validation, relationships)
  - [ ] 3 view tests (authentication, CRUD operations)
  - [ ] 2 permission tests (role-based access control)
  - [ ] 2 integration tests (full workflows)

- [ ] **A5.** Coverage reporting
  - [ ] `pytest --cov=app --cov-report=html` generates report
  - [ ] Coverage >= 20% minimum
  - [ ] Coverage report shows which files covered

- [ ] **A6.** CI/CD pipeline working
  - [ ] `.github/workflows/tests.yml` created
  - [ ] Pipeline triggers on push/PR to master
  - [ ] Tests pass in GitHub Actions
  - [ ] PR blocked if tests fail

- [ ] **A7.** All tests passing
  - [ ] `pytest` command runs all tests successfully
  - [ ] `pytest -v` shows test names and status
  - [ ] Exit code 0 (success)

---

## Implementation Steps

### Step 1: Install pytest (Today)
```bash
pip install pytest pytest-django pytest-cov pytest-mock
```

**Verify:**
```bash
pytest --version
# Output: pytest (version) -- (Python details)
```

---

### Step 2: Create pytest.ini (Today)
**File:** `pytest.ini` (project root)

```ini
[pytest]
DJANGO_SETTINGS_MODULE = secon.settings
python_files = tests.py test_*.py *_tests.py
testpaths = tests
addopts =
    --reuse-db
    --nomigrations
    --cov=app
    --cov-report=html
    --cov-report=term-missing
    -v
markers =
    slow: marks tests as slow (deselect with '-m "not slow"')
    integration: marks tests as integration tests
```

**Verify:**
```bash
cat pytest.ini
# Should show [pytest] section
```

---

### Step 3: Create conftest.py (Today)
**File:** `conftest.py` (project root)

```python
import os
import django
from django.conf import settings

# Setup Django before pytest runs
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'secon.settings')
django.setup()

import pytest
from django.contrib.auth import get_user_model
from django.test.client import Client

User = get_user_model()

# Fixtures for test users
@pytest.fixture
def test_user_admin(db):
    """Create admin test user"""
    return User.objects.create_user(
        username='admin_test',
        email='admin@test.com',
        password='test_password_123',
        role='ADMIN',
        is_staff=True,
        is_superuser=True
    )

@pytest.fixture
def test_user_regular(db):
    """Create regular test user"""
    return User.objects.create_user(
        username='user_test',
        email='user@test.com',
        password='test_password_123',
        role='USUARIO'
    )

@pytest.fixture
def test_user_secon(db):
    """Create SECON role test user"""
    return User.objects.create_user(
        username='secon_test',
        email='secon@test.com',
        password='test_password_123',
        role='SECON'
    )

# Fixtures for sample data
@pytest.fixture
def test_fornecedor(db):
    """Create test supplier"""
    from app.cadastros.models import Fornecedor
    return Fornecedor.objects.create(
        nome='Test Supplier',
        cnpj_cpf='12345678000190',
        email='test@supplier.com'
    )

@pytest.fixture
def test_client():
    """Create Django test client"""
    return Client()

# Fixtures for Django database (included by default)
@pytest.fixture
def db_access_without_migrations(db):
    """Allow tests without migrations"""
    pass
```

**Verify:**
```bash
python -c "import conftest; print('conftest.py loads OK')"
# Should print: conftest.py loads OK
```

---

### Step 4: Create First Test File (Day 1 Afternoon)
**File:** `tests/test_models.py`

```python
import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from app.cadastros.models import Fornecedor
from app.documentos.models import NotaFiscal
from app.accounts.models import User

pytestmark = pytest.mark.django_db

class TestFornecedorModel:
    """Tests for Fornecedor (Supplier) model"""

    def test_fornecedor_create(self, test_fornecedor):
        """Test creating a supplier"""
        assert test_fornecedor.id is not None
        assert test_fornecedor.nome == 'Test Supplier'
        assert test_fornecedor.cnpj_cpf == '12345678000190'

    def test_fornecedor_cnpj_unique(self, db, test_fornecedor):
        """Test CNPJ uniqueness constraint (Story 1 validation)"""
        # After Story 1 fix: UNIQUE constraint should prevent duplicates
        with pytest.raises(IntegrityError):
            Fornecedor.objects.create(
                nome='Duplicate Supplier',
                cnpj_cpf=test_fornecedor.cnpj_cpf  # Same CNPJ
            )

class TestNotaFiscalModel:
    """Tests for NotaFiscal (Invoice) model"""

    def test_notafiscal_create(self, db, test_fornecedor):
        """Test creating an invoice"""
        nf = NotaFiscal.objects.create(
            fornecedor=test_fornecedor,
            numero='123456',
            serie='1',
            tipo='NF',
            valor_total=1000.00,
            status='recebida'
        )
        assert nf.id is not None
        assert nf.status == 'recebida'

    def test_notafiscal_status_workflow(self, db, test_fornecedor):
        """Test invoice status workflow"""
        nf = NotaFiscal.objects.create(
            fornecedor=test_fornecedor,
            numero='789012',
            serie='1',
            tipo='NF',
            valor_total=500.00,
            status='recebida'
        )
        nf.status = 'encaminhada'
        nf.save()
        assert nf.status == 'encaminhada'

class TestUserModel:
    """Tests for User model"""

    def test_user_create_admin(self, test_user_admin):
        """Test creating admin user"""
        assert test_user_admin.is_staff is True
        assert test_user_admin.is_superuser is True

    def test_user_create_regular(self, test_user_regular):
        """Test creating regular user"""
        assert test_user_regular.is_staff is False
        assert test_user_regular.role == 'USUARIO'
```

**Verify:**
```bash
pytest tests/test_models.py -v
# Should show 6 tests passing (or failing if UNIQUE not yet implemented)
```

---

### Step 5: Create GitHub Actions CI/CD (Day 2)
**File:** `.github/workflows/tests.yml`

```yaml
name: Django Tests

on:
  push:
    branches: [ master ]
  pull_request:
    branches: [ master ]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ['3.10', '3.11']

    services:
      postgres:
        image: postgres:16
        env:
          POSTGRES_DB: secon_test
          POSTGRES_USER: secon
          POSTGRES_PASSWORD: test
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
        ports:
          - 5432:5432

    steps:
    - uses: actions/checkout@v3

    - name: Set up Python ${{ matrix.python-version }}
      uses: actions/setup-python@v4
      with:
        python-version: ${{ matrix.python-version }}

    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install pytest pytest-django pytest-cov

    - name: Run migrations
      run: |
        cd app
        python manage.py migrate

    - name: Run tests
      run: |
        pytest --cov=app --cov-report=xml

    - name: Upload coverage to Codecov
      uses: codecov/codecov-action@v3
      with:
        files: ./coverage.xml
        fail_ci_if_error: false
```

**Verify:**
```bash
# Trigger workflow on push
git push origin master
# Check GitHub: Actions tab
```

---

### Step 6: Additional Test Files (Days 2-4)

Create more test files following same pattern:

**File:** `tests/test_views.py`
- Test view authentication (login required)
- Test view authorization (role-based)
- Test CRUD operations (create, read, update, delete)

**File:** `tests/test_permissions.py`
- Test @require_roles decorator
- Test ADMIN-only views
- Test role isolation

**File:** `tests/test_integration.py`
- Test full workflow: create → edit → delete
- Test authorization boundaries
- Test error scenarios

---

## Testing Workflow

### Running Tests Locally
```bash
# Run all tests
pytest

# Run specific file
pytest tests/test_models.py

# Run specific test
pytest tests/test_models.py::TestFornecedorModel::test_fornecedor_create

# Run with verbose output
pytest -v

# Run with coverage report
pytest --cov=app --cov-report=html
# Then open htmlcov/index.html

# Run fast tests only (skip slow)
pytest -m "not slow"

# Stop on first failure
pytest -x

# Show print statements
pytest -s
```

### Coverage Report
```bash
# Generate HTML coverage report
pytest --cov=app --cov-report=html

# View report
open htmlcov/index.html

# Check coverage for specific app
pytest --cov=app.documentos --cov-report=term-missing
```

---

## Weekly Checkpoints

### Friday End of Week 1 (Day 5)
**Minimum Viable Product (MVP):**
- [ ] pytest working locally
- [ ] conftest.py with 3 fixtures ✓
- [ ] 5 tests passing ✓
- [ ] Coverage > 15% ✓

**Commit:** `test: MVP pytest setup with 5 initial tests [Story 4]`

**Send Status:** Brief message to team with coverage report

---

### Friday End of Week 2 (Day 10)
**Story 4 Complete:**
- [ ] 10+ tests passing ✓
- [ ] Coverage > 30% ✓
- [ ] GitHub Actions CI passing ✓
- [ ] All acceptance criteria met ✓

**Commit:** `test: story 4 complete — pytest + 10 tests + CI/CD [Story 4]`

**Pull Request:** Create PR, await reviews, merge

---

## Troubleshooting

### pytest not found
```bash
pip install pytest pytest-django
python -m pytest --version
```

### "No module named 'secon'"
```bash
export PYTHONPATH=/path/to/app:$PYTHONPATH
pytest
```

### "django.core.exceptions.ImproperlyConfigured"
```bash
# Make sure DJANGO_SETTINGS_MODULE set in pytest.ini
cat pytest.ini | grep DJANGO_SETTINGS_MODULE
```

### Tests pass locally but fail in GitHub Actions
```bash
# Check database engine
# GitHub Actions uses PostgreSQL by default
# Local may use SQLite
# Solution: specify DB_ENGINE in GitHub Actions
```

### Import errors in tests
```bash
# Make sure tests/ directory has __init__.py
touch tests/__init__.py
```

---

## Key Reference Points

### Story 4 Details
**Location:** `docs/stories/epic-technical-debt.md` → Story 4

### Acceptance Criteria
**Location:** Same document, Story 4 → "Acceptance Criteria"

### Testing Strategy
**Location:** `docs/reviews/qa-review.md` → "Recommended Testing Strategy"

### Django Testing
**Location:** `CLAUDE.md` → Testing section

---

## Communication

### Daily
- Standups with @data-engineer (Stories 1-3 parallel work)
- Slack: Status updates mid-day if blocked

### Weekly
- Friday: Coverage report + test count to team
- Friday retrospective: What went well, what needs adjustment

### Blockers
- Reach out immediately if:
  - Cannot run pytest locally (environment issue)
  - Database setup unclear
  - CI/CD configuration problems
  - Acceptance criteria unclear

---

## Handoff Complete ✅

**From:** @architect (assessment complete)
**To:** @dev (implementation ready)
**Sprint:** 1 (Weeks 1-2)
**Task:** Story 4 — pytest setup + initial tests
**Status:** 🟢 READY TO START NOW

**Next Steps:**
1. Start with Step 1-3 TODAY (install pytest, create pytest.ini, conftest.py)
2. Verify tests run locally by Friday
3. Complete all 10 tests by Friday Week 2
4. Merge PR to master

Good luck! 🚀

---

**Questions?** Check docs/stories/epic-technical-debt.md first, then reach out to @architect
