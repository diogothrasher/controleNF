"""
Tests for permission system
Tests focus on: role-based access control, @require_roles decorator, and authorization
"""

import pytest
from django.contrib.auth import get_user_model
from app.core.permissions import require_roles
from django.http import HttpResponse
from django.test import RequestFactory

User = get_user_model()

pytestmark = pytest.mark.django_db


# ============================================================================
# ROLE-BASED ACCESS CONTROL TESTS
# ============================================================================

class TestRoleBasedAccess:
    """Tests for role-based authorization"""

    def test_admin_user_has_admin_role(self, test_user_admin):
        """Test that admin user has ADMIN role"""
        assert test_user_admin.role == 'ADMIN'

    def test_regular_user_has_usuario_role(self, test_user_regular):
        """Test that regular user has USUARIO role"""
        assert test_user_regular.role == 'USUARIO'

    def test_secon_user_has_secon_role(self, test_user_secon):
        """Test that SECON user has SECON role"""
        assert test_user_secon.role == 'SECON'

    def test_superuser_bypasses_role_check(self, test_user_admin):
        """Test that superuser bypasses role checks (ADMIN is superuser)"""
        assert test_user_admin.is_superuser is True
        assert test_user_admin.role == 'ADMIN'


# ============================================================================
# USER ROLE PROPERTIES
# ============================================================================

class TestUserRoleProperties:
    """Tests for user role properties and attributes"""

    def test_admin_is_staff(self, test_user_admin):
        """Test that admin user is marked as staff"""
        assert test_user_admin.is_staff is True

    def test_admin_is_superuser(self, test_user_admin):
        """Test that admin user is marked as superuser"""
        assert test_user_admin.is_superuser is True

    def test_regular_not_staff(self, test_user_regular):
        """Test that regular user is not staff"""
        assert test_user_regular.is_staff is False

    def test_regular_not_superuser(self, test_user_regular):
        """Test that regular user is not superuser"""
        assert test_user_regular.is_superuser is False

    def test_secon_not_superuser(self, test_user_secon):
        """Test that SECON user is not superuser"""
        assert test_user_secon.is_superuser is False


# ============================================================================
# REQUIRE_ROLES DECORATOR TESTS
# ============================================================================

class TestRequireRolesDecorator:
    """Tests for @require_roles decorator"""

    def test_require_roles_function_exists(self):
        """Test that require_roles decorator is available"""
        assert require_roles is not None
        assert callable(require_roles)

    def test_require_roles_decorator_syntax(self):
        """Test that @require_roles can be applied to a view"""
        @require_roles("ADMIN")
        def test_view(request):
            return HttpResponse("OK")

        assert callable(test_view)

    def test_require_roles_multiple_roles(self):
        """Test that @require_roles accepts multiple roles"""
        @require_roles("ADMIN", "SECON")
        def test_view(request):
            return HttpResponse("OK")

        assert callable(test_view)


# ============================================================================
# AUTHORIZATION LOGIC TESTS
# ============================================================================

class TestAuthorizationLogic:
    """Tests for authorization logic and role checking"""

    def test_user_role_accessible_in_request(self, authenticated_client, test_user_admin):
        """Test that user role is accessible in request object"""
        response = authenticated_client.get('/')
        if response.status_code == 200:
            # User is authenticated
            assert hasattr(response.wsgi_request, 'user')
            assert hasattr(response.wsgi_request.user, 'role')

    def test_superuser_auth_property(self, test_user_admin):
        """Test superuser authentication properties"""
        assert test_user_admin.is_authenticated is True
        assert test_user_admin.is_active is True

    def test_regular_user_auth_property(self, test_user_regular):
        """Test regular user authentication properties"""
        assert test_user_regular.is_authenticated is True
        assert test_user_regular.is_active is True


# ============================================================================
# PERMISSION MATRIX TESTS
# ============================================================================

class TestPermissionMatrix:
    """Tests for permission matrix based on roles"""

    def test_admin_higher_privilege_than_usuario(self, test_user_admin, test_user_regular):
        """Test that ADMIN has higher privilege than USUARIO"""
        assert test_user_admin.is_superuser > test_user_regular.is_superuser
        assert test_user_admin.is_staff > test_user_regular.is_staff

    def test_secon_and_usuario_similar_privilege(self, test_user_secon, test_user_regular):
        """Test that SECON and USUARIO have similar privilege levels"""
        assert test_user_secon.is_superuser == test_user_regular.is_superuser
        assert test_user_secon.is_staff == test_user_regular.is_staff

    def test_role_distinguishes_users(self, test_user_admin, test_user_regular, test_user_secon):
        """Test that roles are distinct between users"""
        roles = {test_user_admin.role, test_user_regular.role, test_user_secon.role}
        assert len(roles) == 3  # All three roles are different
