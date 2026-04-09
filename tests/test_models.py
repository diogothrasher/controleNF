"""
Unit tests for Django models
Tests focus on: uniqueness constraints, validation, relationships, and basic CRUD
"""

import pytest
from django.db import IntegrityError
from django.core.exceptions import ValidationError
from app.cadastros.models import Fornecedor, Secretaria
from app.documentos.models import NotaFiscal, Ticket
from app.accounts.models import User

pytestmark = pytest.mark.django_db


# ============================================================================
# FORNECEDOR MODEL TESTS
# ============================================================================

class TestFornecedorModel:
    """Tests for Fornecedor (Supplier) model"""

    def test_fornecedor_create_basic(self, test_fornecedor):
        """Test creating a basic fornecedor"""
        assert test_fornecedor.id is not None
        assert test_fornecedor.nome == 'Fornecedor Teste Ltda'
        assert test_fornecedor.cnpj_cpf == '12345678000190'

    def test_fornecedor_str_representation(self, test_fornecedor):
        """Test fornecedor string representation"""
        assert str(test_fornecedor) == test_fornecedor.nome

    def test_fornecedor_timestamps(self, test_fornecedor):
        """Test that created_at and updated_at are set (BaseModel)"""
        assert test_fornecedor.created_at is not None
        assert test_fornecedor.updated_at is not None


# ============================================================================
# NOTAFISCAL MODEL TESTS
# ============================================================================

class TestNotaFiscalModel:
    """Tests for NotaFiscal (Invoice) model"""

    def test_notafiscal_create_basic(self, test_notafiscal):
        """Test creating a basic invoice"""
        assert test_notafiscal.id is not None
        assert test_notafiscal.numero == '123456'
        assert test_notafiscal.status == 'recebida'
        assert test_notafiscal.valor_total == 1000.50

    def test_notafiscal_status_choices(self, test_fornecedor):
        """Test invoice status workflow"""
        nf = NotaFiscal.objects.create(
            fornecedor=test_fornecedor,
            numero='TEST001',
            serie='1',
            tipo='NF',
            data_emissao='2026-02-24',
            valor_total=500.00,
            status='recebida'
        )

        # Test status change
        valid_statuses = ['recebida', 'encaminhada', 'em_analise', 'liquidada',
                         'aguardando_pagamento', 'paga', 'devolvida', 'cancelada']
        for status in valid_statuses:
            nf.status = status
            nf.save()
            nf.refresh_from_db()
            assert nf.status == status

    def test_notafiscal_timestamps(self, test_notafiscal):
        """Test that created_at and updated_at are set"""
        assert test_notafiscal.created_at is not None
        assert test_notafiscal.updated_at is not None


# ============================================================================
# TICKET MODEL TESTS
# ============================================================================

class TestTicketModel:
    """Tests for Ticket (Weighing Ticket) model"""

    def test_ticket_create_basic(self, test_ticket):
        """Test creating a basic ticket"""
        assert test_ticket.id is not None
        assert test_ticket.placa_veiculo == 'ABC-1234'
        assert test_ticket.peso == 5000.00

    def test_ticket_timestamps(self, test_ticket):
        """Test that timestamps are set"""
        assert test_ticket.created_at is not None
        assert test_ticket.updated_at is not None


# ============================================================================
# USER MODEL TESTS
# ============================================================================

class TestUserModel:
    """Tests for custom User model"""

    def test_user_admin_create(self, test_user_admin):
        """Test creating admin user"""
        assert test_user_admin.is_staff is True
        assert test_user_admin.is_superuser is True
        assert test_user_admin.role == 'ADMIN'

    def test_user_regular_create(self, test_user_regular):
        """Test creating regular user (USUARIO)"""
        assert test_user_regular.is_staff is False
        assert test_user_regular.is_superuser is False
        assert test_user_regular.role == 'USUARIO'

    def test_user_password_hashing(self, db):
        """Test that passwords are hashed"""
        user = User.objects.create_user(
            username='hashedtest',
            email='hashedtest@test.local',
            password='plaintext_password'
        )
        assert user.password != 'plaintext_password'
        assert user.check_password('plaintext_password') is True

    def test_user_unique_username(self, test_user_admin, db):
        """Test that username uniqueness is enforced"""
        with pytest.raises(IntegrityError):
            User.objects.create_user(
                username=test_user_admin.username,
                email='duplicate@test.local',
                password='test123'
            )


# ============================================================================
# RELATIONSHIP TESTS
# ============================================================================

class TestModelRelationships:
    """Tests for model relationships and foreign keys"""

    def test_notafiscal_fornecedor_relationship(self, test_notafiscal, test_fornecedor):
        """Test NotaFiscal → Fornecedor relationship"""
        assert test_notafiscal.fornecedor == test_fornecedor
        assert test_fornecedor in Fornecedor.objects.all()

    def test_notafiscal_query_by_status(self, test_fornecedor):
        """Test querying invoices by status"""
        nf1 = NotaFiscal.objects.create(
            fornecedor=test_fornecedor,
            numero='QUERY001',
            serie='1',
            tipo='NF',
            data_emissao='2026-02-24',
            valor_total=1000.00,
            status='recebida'
        )
        nf2 = NotaFiscal.objects.create(
            fornecedor=test_fornecedor,
            numero='QUERY002',
            serie='1',
            tipo='NF',
            data_emissao='2026-02-24',
            valor_total=2000.00,
            status='paga'
        )

        recebidas = NotaFiscal.objects.filter(status='recebida')
        assert nf1 in recebidas
        assert nf2 not in recebidas


# ============================================================================
# VALIDATION TESTS
# ============================================================================

class TestModelValidation:
    """Tests for model field validation"""

    def test_notafiscal_requires_fornecedor(self, db):
        """Test that NotaFiscal requires fornecedor"""
        with pytest.raises(IntegrityError):
            NotaFiscal.objects.create(
                fornecedor=None,
                numero='NOVENDOR',
                serie='1',
                tipo='NF',
                data_emissao='2026-02-24',
                valor_total=1000.00
            )

    def test_ticket_requires_placa(self, db):
        """Test that Ticket requires placa_veiculo"""
        with pytest.raises(IntegrityError):
            Ticket.objects.create(
                placa_veiculo=None,
                data='2026-02-24',
                horario='14:30:00'
            )
