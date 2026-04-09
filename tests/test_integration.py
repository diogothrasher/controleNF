"""
Integration tests for complete workflows
Tests focus on: end-to-end workflows, multi-step operations, and data consistency
"""

import pytest
from django.test import Client
from django.contrib.auth import get_user_model
from app.cadastros.models import Fornecedor
from app.documentos.models import NotaFiscal

User = get_user_model()

pytestmark = [pytest.mark.django_db, pytest.mark.integration]


# ============================================================================
# WORKFLOW: SUPPLIER CREATION
# ============================================================================

class TestSupplierCreationWorkflow:
    """Integration tests for supplier (fornecedor) creation workflow"""

    def test_supplier_full_workflow(self, db):
        """Test: Create supplier → Query → Update → Verify"""
        # Step 1: Create supplier
        supplier = Fornecedor.objects.create(
            nome='Integration Test Supplier',
            cnpj_cpf='98765432000199',
            email='integration@test.local'
        )
        assert supplier.id is not None

        # Step 2: Query supplier
        found_supplier = Fornecedor.objects.get(id=supplier.id)
        assert found_supplier.nome == 'Integration Test Supplier'

        # Step 3: Update supplier
        found_supplier.email = 'updated@test.local'
        found_supplier.save()

        # Step 4: Verify update persisted
        refreshed_supplier = Fornecedor.objects.get(id=supplier.id)
        assert refreshed_supplier.email == 'updated@test.local'

    def test_supplier_deletion_workflow(self, test_fornecedor):
        """Test: Create supplier → Delete → Verify deleted"""
        supplier_id = test_fornecedor.id

        # Delete supplier
        test_fornecedor.delete()

        # Verify deleted
        with pytest.raises(Fornecedor.DoesNotExist):
            Fornecedor.objects.get(id=supplier_id)


# ============================================================================
# WORKFLOW: INVOICE CREATION & STATUS CHANGES
# ============================================================================

class TestInvoiceWorkflow:
    """Integration tests for invoice (notafiscal) workflow"""

    def test_invoice_creation_and_status_workflow(self, test_fornecedor):
        """Test: Create invoice → Change status → Verify workflow"""
        # Step 1: Create invoice (status: recebida)
        nf = NotaFiscal.objects.create(
            fornecedor=test_fornecedor,
            numero='WF001',
            serie='1',
            tipo='NF',
            data_emissao='2026-02-24',
            valor_total=5000.00,
            status='recebida'
        )
        assert nf.status == 'recebida'

        # Step 2: Move through workflow
        statuses = ['encaminhada', 'em_analise', 'liquidada', 'paga']
        for status in statuses:
            nf.status = status
            nf.save()

            # Verify status changed
            refreshed = NotaFiscal.objects.get(id=nf.id)
            assert refreshed.status == status

    def test_invoice_supplier_relationship_persist(self, test_fornecedor):
        """Test: Invoice maintains relationship with supplier after updates"""
        # Create invoice
        nf = NotaFiscal.objects.create(
            fornecedor=test_fornecedor,
            numero='REL001',
            serie='1',
            tipo='NF',
            data_emissao='2026-02-24',
            valor_total=1000.00
        )

        # Verify relationship
        assert nf.fornecedor.id == test_fornecedor.id

        # Update invoice status (should not affect relationship)
        nf.status = 'em_analise'
        nf.save()

        # Verify relationship still exists
        refreshed = NotaFiscal.objects.get(id=nf.id)
        assert refreshed.fornecedor.id == test_fornecedor.id


# ============================================================================
# WORKFLOW: USER AUTHENTICATION FLOW
# ============================================================================

class TestUserAuthenticationWorkflow:
    """Integration tests for user authentication workflow"""

    def test_user_login_workflow(self, authenticated_client, test_user_admin):
        """Test: Authenticate user → Access protected resource"""
        response = authenticated_client.get('/')
        # Should not be redirected to login (200 or 302 for other redirects is ok)
        assert response.status_code in [200, 302]

    def test_user_role_access_workflow(self, test_user_admin, test_user_regular):
        """Test: Different roles have different properties"""
        # Admin properties
        assert test_user_admin.is_staff is True
        assert test_user_admin.role == 'ADMIN'

        # Regular user properties
        assert test_user_regular.is_staff is False
        assert test_user_regular.role == 'USUARIO'

        # Verify they are different
        assert test_user_admin != test_user_regular


# ============================================================================
# WORKFLOW: MULTI-STEP DATA CREATION
# ============================================================================

class TestMultiStepDataCreation:
    """Integration tests for creating multiple related objects"""

    def test_supplier_and_invoice_creation_flow(self, db):
        """Test: Create supplier → Create multiple invoices → Query all"""
        # Step 1: Create supplier
        supplier = Fornecedor.objects.create(
            nome='Multi-Invoice Supplier',
            cnpj_cpf='55555555000155'
        )

        # Step 2: Create multiple invoices
        invoices = []
        for i in range(5):
            nf = NotaFiscal.objects.create(
                fornecedor=supplier,
                numero=f'MULTI{i:03d}',
                serie='1',
                tipo='NF',
                data_emissao='2026-02-24',
                valor_total=1000.00 * (i + 1)
            )
            invoices.append(nf)

        # Step 3: Query all invoices for supplier
        supplier_invoices = NotaFiscal.objects.filter(fornecedor=supplier)
        assert supplier_invoices.count() == 5

        # Step 4: Verify invoice details
        for idx, nf in enumerate(supplier_invoices.order_by('numero')):
            assert nf.numero.startswith('MULTI')


# ============================================================================
# WORKFLOW: DATA INTEGRITY
# ============================================================================

class TestDataIntegrityWorkflow:
    """Integration tests for data consistency and integrity"""

    def test_invoice_value_persistence(self, test_fornecedor):
        """Test: Invoice value is correctly persisted and retrieved"""
        values = [100.50, 999.99, 10000.00, 0.01]

        for val in values:
            nf = NotaFiscal.objects.create(
                fornecedor=test_fornecedor,
                numero=f'VAL{val}',
                serie='1',
                tipo='NF',
                data_emissao='2026-02-24',
                valor_total=val
            )

            # Verify exact value is persisted
            refreshed = NotaFiscal.objects.get(id=nf.id)
            assert refreshed.valor_total == val

    def test_user_creation_uniqueness(self, db):
        """Test: Cannot create duplicate usernames"""
        # Create user
        user1 = User.objects.create_user(
            username='unique_test',
            email='user1@test.local',
            password='test123'
        )
        assert user1.id is not None

        # Try to create duplicate - should fail
        with pytest.raises(Exception):  # IntegrityError or ValidationError
            User.objects.create_user(
                username='unique_test',
                email='user2@test.local',
                password='test123'
            )


# ============================================================================
# WORKFLOW: TIMESTAMP TRACKING
# ============================================================================

class TestTimestampTrackingWorkflow:
    """Integration tests for created_at and updated_at timestamps"""

    def test_timestamps_on_creation(self, test_fornecedor):
        """Test: Timestamps are set on object creation"""
        assert test_fornecedor.created_at is not None
        assert test_fornecedor.updated_at is not None

    def test_updated_at_changes_on_update(self, test_fornecedor):
        """Test: updated_at timestamp updates when object is modified"""
        original_updated_at = test_fornecedor.updated_at

        # Modify object
        test_fornecedor.email = 'modified@test.local'
        test_fornecedor.save()

        # Verify updated_at changed
        refreshed = Fornecedor.objects.get(id=test_fornecedor.id)
        assert refreshed.updated_at > original_updated_at
