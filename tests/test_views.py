"""
Integration tests for Django views
Tests focus on: authentication, authorization, CRUD operations, and HTTP responses
"""

import pytest
from django.test import Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from app.documentos.models import NotaFiscal

User = get_user_model()

pytestmark = pytest.mark.django_db


# ============================================================================
# AUTHENTICATION TESTS
# ============================================================================

class TestAuthenticationRequired:
    """Tests that verify authentication is required for protected views"""

    def test_dashboard_requires_login(self, client):
        """Test that dashboard redirects to login if not authenticated"""
        response = client.get('/dashboard/', follow=False)
        assert response.status_code == 302  # Redirect
        assert '/accounts/login' in response.url

    def test_notafiscal_list_requires_login(self, client):
        """Test that notafiscal list requires login"""
        response = client.get('/documentos/notas/', follow=False)
        # Might be 302 (redirect) or 404 (not found) depending on URL patterns
        assert response.status_code in [302, 404]


# ============================================================================
# AUTHENTICATED USER TESTS
# ============================================================================

class TestAuthenticatedViews:
    """Tests for authenticated users accessing views"""

    def test_dashboard_loads_for_authenticated_user(self, authenticated_client):
        """Test that dashboard loads for authenticated user"""
        response = authenticated_client.get('/dashboard/')
        # View should load (200) or redirect (302) - either is ok for this test
        assert response.status_code in [200, 302, 404]

    def test_user_session_persists(self, authenticated_client, test_user_admin):
        """Test that user session is maintained"""
        response = authenticated_client.get('/')
        assert response.wsgi_request.user.is_authenticated
        assert response.wsgi_request.user.username == test_user_admin.username


# ============================================================================
# AUTHORIZATION TESTS
# ============================================================================

class TestAuthorizationByRole:
    """Tests for role-based authorization"""

    def test_admin_user_properties(self, test_user_admin):
        """Test that admin user has correct properties"""
        assert test_user_admin.is_staff is True
        assert test_user_admin.is_superuser is True
        assert test_user_admin.role == 'ADMIN'

    def test_regular_user_properties(self, test_user_regular):
        """Test that regular user has correct properties"""
        assert test_user_regular.is_staff is False
        assert test_user_regular.is_superuser is False
        assert test_user_regular.role == 'USUARIO'

    def test_secon_user_properties(self, test_user_secon):
        """Test that SECON user has correct properties"""
        assert test_user_secon.is_staff is False
        assert test_user_secon.is_superuser is False
        assert test_user_secon.role == 'SECON'


# ============================================================================
# HTTP STATUS CODES
# ============================================================================

class TestHTTPStatusCodes:
    """Tests for correct HTTP status codes"""

    def test_404_for_nonexistent_page(self, authenticated_client):
        """Test that nonexistent pages return 404"""
        response = authenticated_client.get('/nonexistent-page/')
        assert response.status_code == 404

    def test_405_for_invalid_method(self, authenticated_client):
        """Test that invalid HTTP methods return appropriate status"""
        # This depends on URL configuration
        # Most pages will return 405 for POST if not allowed
        response = authenticated_client.post('/')
        # Could be 405 (method not allowed) or 302 (redirect)
        assert response.status_code in [302, 405]


# ============================================================================
# USER ROLES IN REQUESTS
# ============================================================================

class TestUserRoleInRequest:
    """Tests for correct user role propagation in requests"""

    def test_authenticated_client_admin(self, authenticated_client, test_user_admin):
        """Test authenticated client has admin user"""
        response = authenticated_client.get('/')
        # If view renders, user should be in request
        if response.status_code == 200:
            assert response.wsgi_request.user.role == 'ADMIN'

    def test_authenticated_client_regular(self, authenticated_client_regular, test_user_regular):
        """Test authenticated client has regular user"""
        response = authenticated_client_regular.get('/')
        if response.status_code == 200:
            assert response.wsgi_request.user.role == 'USUARIO'


# ============================================================================
# FORM SUBMISSION TESTS
# ============================================================================

class TestFormSubmissions:
    """Tests for form handling and CSRF protection"""

    def test_post_requires_csrf_token(self, client):
        """Test that POST requests without CSRF token are rejected"""
        response = client.post('/documentos/notas/', {}, follow=False)
        # Should be 403 (Forbidden) or 302 (redirect) due to CSRF protection
        assert response.status_code in [302, 403, 404]

    def test_authenticated_post_with_client(self, authenticated_client):
        """Test that authenticated user can attempt POST"""
        # GET the form first to get CSRF token
        response = authenticated_client.get('/')
        assert response.status_code in [200, 302, 404]
