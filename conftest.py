"""
Pytest configuration and fixtures for SECON project
"""

import os
import sys
import django
from pathlib import Path

# Setup Django before pytest runs
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'secon.settings')
os.environ.setdefault('DJANGO_DEBUG', 'true')
os.environ.setdefault('DB_ENGINE', 'sqlite')

# Add app directory to Python path
project_dir = Path(__file__).resolve().parent
app_dir = project_dir / 'app'
sys.path.insert(0, str(app_dir))

django.setup()

import pytest
from django.contrib.auth import get_user_model
from django.test.client import Client
from django.db import IntegrityError

User = get_user_model()


# ============================================================================
# PYTEST FIXTURES - TEST USERS
# ============================================================================

@pytest.fixture
def test_user_admin(db):
    """Create admin test user (ADMIN role)"""
    user = User.objects.create_user(
        username='test_admin',
        email='admin@test.local',
        password='test_password_123!',
        role='ADMIN',
        is_staff=True,
        is_superuser=True
    )
    return user


@pytest.fixture
def test_user_regular(db):
    """Create regular test user (USUARIO role)"""
    user = User.objects.create_user(
        username='test_usuario',
        email='usuario@test.local',
        password='test_password_123!',
        role='USUARIO',
        is_staff=False,
        is_superuser=False
    )
    return user


@pytest.fixture
def test_user_secon(db):
    """Create SECON role test user"""
    user = User.objects.create_user(
        username='test_secon',
        email='secon@test.local',
        password='test_password_123!',
        role='SECON',
        is_staff=False,
        is_superuser=False
    )
    return user


# ============================================================================
# PYTEST FIXTURES - SAMPLE DATA (Master Data)
# ============================================================================

@pytest.fixture
def test_secretaria(db):
    """Create test secretaria (department)"""
    from app.cadastros.models import Secretaria
    return Secretaria.objects.create(
        nome='Secretaria de Testes',
        siafi_code='123456'
    )


@pytest.fixture
def test_fornecedor(db):
    """Create test fornecedor (supplier)"""
    from app.cadastros.models import Fornecedor
    return Fornecedor.objects.create(
        nome='Fornecedor Teste Ltda',
        cnpj_cpf='12345678000190',
        email='fornecedor@test.local',
        telefone='(35) 3212-3456',
        endereco='Rua Teste, 123, Varginha - MG'
    )


@pytest.fixture
def test_notafiscal(db, test_fornecedor):
    """Create test notafiscal (invoice)"""
    from app.documentos.models import NotaFiscal
    nf = NotaFiscal.objects.create(
        fornecedor=test_fornecedor,
        numero='123456',
        serie='1',
        tipo='NF',
        data_emissao='2026-02-24',
        valor_total=1000.50,
        status='recebida'
    )
    return nf


@pytest.fixture
def test_ticket(db):
    """Create test ticket (weighing ticket)"""
    from app.documentos.models import Ticket
    ticket = Ticket.objects.create(
        placa_veiculo='ABC-1234',
        data='2026-02-24',
        horario='14:30:00',
        peso=5000.00,
        carga='Teste Carga',
        destino='Destino Teste'
    )
    return ticket


# ============================================================================
# PYTEST FIXTURES - DJANGO TEST CLIENT
# ============================================================================

@pytest.fixture
def client():
    """Create Django test client"""
    return Client()


@pytest.fixture
def authenticated_client(test_user_admin):
    """Create authenticated test client (logged in as admin)"""
    client = Client()
    client.force_login(test_user_admin)
    return client


@pytest.fixture
def authenticated_client_regular(test_user_regular):
    """Create authenticated test client (logged in as regular user)"""
    client = Client()
    client.force_login(test_user_regular)
    return client


# ============================================================================
# PYTEST FIXTURES - DATABASE
# ============================================================================

@pytest.fixture
def db_access_without_migrations(db):
    """
    Allow tests without migrations.
    This is useful for testing models directly without running full migrations.
    """
    pass


# ============================================================================
# PYTEST HOOKS & CONFIGURATION
# ============================================================================

def pytest_configure(config):
    """
    Configure pytest with custom markers and settings
    """
    config.addinivalue_line(
        "markers", "smoke: mark test as smoke test (quick sanity check)"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as integration test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow (deselect with '-m \"not slow\"')"
    )


def pytest_collection_modifyitems(config, items):
    """
    Automatically mark tests with markers based on test file location
    """
    for item in items:
        # Mark integration tests
        if "integration" in str(item.fspath):
            item.add_marker(pytest.mark.integration)


# ============================================================================
# CLEANUP & TEARDOWN
# ============================================================================

@pytest.fixture(scope='session', autouse=True)
def cleanup_test_environment():
    """
    Cleanup after all tests complete
    """
    yield
    # Cleanup code here if needed
    pass
