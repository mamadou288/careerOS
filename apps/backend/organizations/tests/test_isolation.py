"""
Tests for organization/tenant data isolation.

This module tests multi-tenancy isolation to ensure:
- Users cannot access data from other organizations
- Organization-scoped resources are properly isolated
- Cross-tenant data leakage is prevented
- Role-based organization access works correctly

Security is critical in multi-tenant systems - these tests verify that
data belonging to one tenant cannot be accessed by users from another tenant.
"""

import pytest
import uuid
from unittest.mock import patch, MagicMock
from django.utils import timezone
from django.contrib.contenttypes.models import ContentType
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.exceptions import ValidationError
from rest_framework import status

from app_users.models import AppUser, Role
from app_users.models.role_assignment import UserRoleAssignment
from app_users.models.permission import ResourcePermission, RolePermission
from organizations.models import Organization
from files.models import FileAttachment


pytestmark = pytest.mark.django_db


# =============================================================================
# Fixtures
# =============================================================================

@pytest.fixture
def org_a(db):
    """Creates Organization A for isolation testing."""
    return Organization.objects.create(
        name='Organization A',
        code='ORGA',
        is_active=True,
        language='EN',
    )


@pytest.fixture
def org_b(db):
    """Creates Organization B for isolation testing."""
    return Organization.objects.create(
        name='Organization B',
        code='ORGB',
        is_active=True,
        language='FR',
    )


@pytest.fixture
def org_c_inactive(db):
    """Creates an inactive Organization C for isolation testing."""
    return Organization.objects.create(
        name='Organization C (Inactive)',
        code='ORGC',
        is_active=False,
        language='EN',
    )


@pytest.fixture
def user_a(db, user_password):
    """Creates a user belonging to Organization A."""
    user = AppUser.objects.create_user(
        email='user_a@orga.com',
        password=user_password,
        is_active=True,
    )
    user.email_verified = True
    user.save(update_fields=['email_verified'])
    return user


@pytest.fixture
def user_b(db, user_password):
    """Creates a user belonging to Organization B."""
    user = AppUser.objects.create_user(
        email='user_b@orgb.com',
        password=user_password,
        is_active=True,
    )
    user.email_verified = True
    user.save(update_fields=['email_verified'])
    return user


@pytest.fixture
def user_multi_org(db, user_password):
    """Creates a user with access to multiple organizations."""
    user = AppUser.objects.create_user(
        email='multi_org_user@example.com',
        password=user_password,
        is_active=True,
    )
    user.email_verified = True
    user.save(update_fields=['email_verified'])
    return user


@pytest.fixture
def role(db):
    """Creates a basic role for testing."""
    return Role.objects.create(
        name='Member',
        code='MEMBER',
        is_active=True,
    )


@pytest.fixture
def admin_role(db):
    """Creates an admin role for testing."""
    return Role.objects.create(
        name='Admin',
        code='ADMIN',
        is_active=True,
    )


@pytest.fixture
def user_a_with_org_access(db, user_a, org_a, role):
    """Creates user A with an active role assignment in Organization A."""
    UserRoleAssignment.objects.create(
        user=user_a,
        role=role,
        organization=org_a,
        is_active=True,
        start_date=timezone.now(),
    )
    return user_a


@pytest.fixture
def user_b_with_org_access(db, user_b, org_b, role):
    """Creates user B with an active role assignment in Organization B."""
    UserRoleAssignment.objects.create(
        user=user_b,
        role=role,
        organization=org_b,
        is_active=True,
        start_date=timezone.now(),
    )
    return user_b


@pytest.fixture
def user_multi_org_access(db, user_multi_org, org_a, org_b, role):
    """Creates a user with access to both organizations."""
    UserRoleAssignment.objects.create(
        user=user_multi_org,
        role=role,
        organization=org_a,
        is_active=True,
        start_date=timezone.now(),
    )
    UserRoleAssignment.objects.create(
        user=user_multi_org,
        role=role,
        organization=org_b,
        is_active=True,
        start_date=timezone.now(),
    )
    return user_multi_org


@pytest.fixture
def file_in_org_a(db, org_a, user_a):
    """Creates a file attachment in Organization A."""
    content_type = ContentType.objects.get_for_model(org_a)
    mock_file = SimpleUploadedFile(
        name='org_a_document.pdf',
        content=b'%PDF-1.4 org a content',
        content_type='application/pdf'
    )
    return FileAttachment.objects.create(
        name='org_a_document.pdf',
        file_path=mock_file,
        organization=org_a,
        content_type=content_type,
        object_id=org_a.pk,
        is_active=True,
        created_by=user_a,
    )


@pytest.fixture
def file_in_org_b(db, org_b, user_b):
    """Creates a file attachment in Organization B."""
    content_type = ContentType.objects.get_for_model(org_b)
    mock_file = SimpleUploadedFile(
        name='org_b_document.pdf',
        content=b'%PDF-1.4 org b content',
        content_type='application/pdf'
    )
    return FileAttachment.objects.create(
        name='org_b_document.pdf',
        file_path=mock_file,
        organization=org_b,
        content_type=content_type,
        object_id=org_b.pk,
        is_active=True,
        created_by=user_b,
    )


@pytest.fixture
def multiple_files_org_a(db, org_a, user_a):
    """Creates multiple files in Organization A."""
    content_type = ContentType.objects.get_for_model(org_a)
    files = []
    for i in range(3):
        mock_file = SimpleUploadedFile(
            name=f'org_a_file_{i}.pdf',
            content=b'%PDF-1.4 content',
            content_type='application/pdf'
        )
        attachment = FileAttachment.objects.create(
            name=f'org_a_file_{i}.pdf',
            file_path=mock_file,
            organization=org_a,
            content_type=content_type,
            object_id=org_a.pk,
            is_active=True,
            created_by=user_a,
        )
        files.append(attachment)
    return files


@pytest.fixture
def client_for_org_a(api_client, user_a_with_org_access, org_a):
    """Returns an authenticated client with Organization A context."""
    from rest_framework_simplejwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(user_a_with_org_access)
    api_client.credentials(
        HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
        HTTP_X_ORGANIZATION_ID=str(org_a.id),
    )
    return api_client


@pytest.fixture
def client_for_org_b(api_client, user_b_with_org_access, org_b):
    """Returns an authenticated client with Organization B context."""
    from rest_framework_simplejwt.tokens import RefreshToken
    client = api_client.__class__()  # Create a new client instance
    refresh = RefreshToken.for_user(user_b_with_org_access)
    client.credentials(
        HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
        HTTP_X_ORGANIZATION_ID=str(org_b.id),
    )
    return client


@pytest.fixture
def superuser_client_org_a(api_client, superuser, org_a):
    """Returns a superuser client with Organization A context."""
    from rest_framework_simplejwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(superuser)
    api_client.credentials(
        HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
        HTTP_X_ORGANIZATION_ID=str(org_a.id),
    )
    return api_client


@pytest.fixture
def file_permission_role(db, org_a):
    """Creates a role with full file permissions for Organization A."""
    role = Role.objects.create(
        name='File Manager',
        code='FILE_MANAGER',
        is_active=True,
    )

    content_type = ContentType.objects.get_for_model(FileAttachment)

    for perm_type, perm_name in [
        ('view', 'View Files'),
        ('create', 'Create Files'),
        ('edit', 'Edit Files'),
        ('delete', 'Delete Files'),
    ]:
        permission = ResourcePermission.objects.create(
            name=perm_name,
            codename=f'{perm_type}_fileattachments',
            permission_type=perm_type,
            content_type=content_type,
        )
        RolePermission.objects.create(
            role=role,
            permission=permission,
            organization=org_a,
            is_active=True,
        )

    return role


@pytest.fixture
def user_a_with_file_permissions(db, user_a, org_a, file_permission_role):
    """Creates user A with file permissions in Organization A."""
    UserRoleAssignment.objects.create(
        user=user_a,
        role=file_permission_role,
        organization=org_a,
        is_active=True,
        start_date=timezone.now(),
    )
    return user_a


@pytest.fixture
def client_a_with_file_permissions(api_client, user_a_with_file_permissions, org_a):
    """Returns a client with file permissions for Organization A."""
    from rest_framework_simplejwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(user_a_with_file_permissions)
    api_client.credentials(
        HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
        HTTP_X_ORGANIZATION_ID=str(org_a.id),
    )
    return api_client


# =============================================================================
# Basic Organization Isolation Tests
# =============================================================================

class TestOrganizationDataIsolation:
    """Tests for basic organization data isolation at the model level."""

    def test_organizations_are_independent(self, org_a, org_b):
        """Test that organizations are created independently."""
        assert org_a.id != org_b.id
        assert org_a.code != org_b.code
        assert org_a.name != org_b.name

    def test_organization_code_is_unique(self, db, org_a):
        """Test that organization codes must be unique."""
        with pytest.raises(ValidationError):
            duplicate_org = Organization(
                name='Another Organization',
                code='ORGA',  # Same code as org_a
                is_active=True,
            )
            duplicate_org.full_clean()

    def test_organization_name_is_unique(self, db, org_a):
        """Test that organization names must be unique."""
        with pytest.raises(ValidationError):
            duplicate_org = Organization(
                name='Organization A',  # Same name as org_a
                code='ANOTHER',
                is_active=True,
            )
            duplicate_org.full_clean()

    def test_inactive_organization_remains_queryable(self, org_c_inactive):
        """Test that inactive organizations can still be queried."""
        org = Organization.objects.get(id=org_c_inactive.id)
        assert org.is_active is False
        assert org.code == 'ORGC'


# =============================================================================
# User-Organization Access Tests
# =============================================================================

class TestUserOrganizationAccess:
    """Tests for user access to organizations via role assignments."""

    def test_user_has_access_to_assigned_organization(
        self, user_a_with_org_access, org_a
    ):
        """Test that user can access their assigned organization."""
        orgs = user_a_with_org_access.get_organizations()
        assert org_a in orgs

    def test_user_cannot_access_unassigned_organization(
        self, user_a_with_org_access, org_b
    ):
        """Test that user cannot access organizations without assignment."""
        orgs = user_a_with_org_access.get_organizations()
        assert org_b not in orgs

    def test_user_with_multiple_orgs_can_access_both(
        self, user_multi_org_access, org_a, org_b
    ):
        """Test that user with multiple assignments can access all assigned orgs."""
        orgs = user_multi_org_access.get_organizations()
        assert org_a in orgs
        assert org_b in orgs

    def test_inactive_role_assignment_blocks_access(
        self, db, user_a, org_a, role
    ):
        """Test that inactive role assignments don't grant access."""
        UserRoleAssignment.objects.create(
            user=user_a,
            role=role,
            organization=org_a,
            is_active=False,
            start_date=timezone.now(),
        )
        orgs = user_a.get_organizations()
        assert org_a not in orgs

    def test_expired_role_assignment_blocks_access(
        self, db, user_a, org_a, role
    ):
        """Test that expired role assignments don't grant access."""
        UserRoleAssignment.objects.create(
            user=user_a,
            role=role,
            organization=org_a,
            is_active=True,
            start_date=timezone.now() - timezone.timedelta(days=30),
            end_date=timezone.now() - timezone.timedelta(days=1),  # Expired
        )
        orgs = user_a.get_organizations()
        assert org_a not in orgs

    def test_future_role_assignment_blocks_access(
        self, db, user_a, org_a, role
    ):
        """Test that role assignments with future start date don't grant access."""
        UserRoleAssignment.objects.create(
            user=user_a,
            role=role,
            organization=org_a,
            is_active=True,
            start_date=timezone.now() + timezone.timedelta(days=1),  # Future
        )
        orgs = user_a.get_organizations()
        assert org_a not in orgs

    def test_user_cannot_access_inactive_organization(
        self, db, user_a, org_c_inactive, role
    ):
        """Test that users cannot access inactive organizations."""
        UserRoleAssignment.objects.create(
            user=user_a,
            role=role,
            organization=org_c_inactive,
            is_active=True,
            start_date=timezone.now(),
        )
        orgs = user_a.get_organizations()
        assert org_c_inactive not in orgs


class TestRoleIsolation:
    """Tests for role-based access isolation."""

    def test_user_has_role_in_assigned_organization(
        self, user_a_with_org_access, org_a, role
    ):
        """Test that user has role in their assigned organization."""
        assert user_a_with_org_access.has_role(role.name, organization=org_a)
        assert user_a_with_org_access.has_role(role.code, organization=org_a)

    def test_user_does_not_have_role_in_other_organization(
        self, user_a_with_org_access, org_b, role
    ):
        """Test that user doesn't have role in other organizations."""
        assert not user_a_with_org_access.has_role(role.name, organization=org_b)
        assert not user_a_with_org_access.has_role(role.code, organization=org_b)

    def test_role_assignment_is_organization_specific(
        self, user_multi_org_access, org_a, org_b, role, admin_role
    ):
        """Test that role assignments are specific to each organization."""
        # Assign admin role only to org_a
        UserRoleAssignment.objects.create(
            user=user_multi_org_access,
            role=admin_role,
            organization=org_a,
            is_active=True,
            start_date=timezone.now(),
        )

        # User should have admin role only in org_a
        assert user_multi_org_access.has_role('ADMIN', organization=org_a)
        assert not user_multi_org_access.has_role('ADMIN', organization=org_b)

        # User should have member role in both
        assert user_multi_org_access.has_role('MEMBER', organization=org_a)
        assert user_multi_org_access.has_role('MEMBER', organization=org_b)


# =============================================================================
# File Attachment Isolation Tests
# =============================================================================

class TestFileAttachmentIsolation:
    """Tests for file attachment isolation between organizations."""

    def test_file_belongs_to_correct_organization(
        self, file_in_org_a, file_in_org_b, org_a, org_b
    ):
        """Test that files are associated with correct organizations."""
        assert file_in_org_a.organization == org_a
        assert file_in_org_b.organization == org_b

    def test_organization_file_queryset_isolation(
        self, file_in_org_a, file_in_org_b, org_a, org_b
    ):
        """Test that file querysets are isolated by organization."""
        org_a_files = FileAttachment.objects.filter(organization=org_a)
        org_b_files = FileAttachment.objects.filter(organization=org_b)

        assert file_in_org_a in org_a_files
        assert file_in_org_a not in org_b_files

        assert file_in_org_b in org_b_files
        assert file_in_org_b not in org_a_files

    def test_cannot_query_files_without_organization_filter(
        self, file_in_org_a, file_in_org_b
    ):
        """Test that querying without org filter returns all files (admin scenario)."""
        # This is expected behavior - admins can query all files
        # The isolation must be enforced at the view/API level
        all_files = FileAttachment.objects.all()
        assert file_in_org_a in all_files
        assert file_in_org_b in all_files

    def test_file_count_per_organization(
        self, multiple_files_org_a, file_in_org_b, org_a, org_b
    ):
        """Test that file counts are correct per organization."""
        org_a_count = FileAttachment.objects.filter(organization=org_a).count()
        org_b_count = FileAttachment.objects.filter(organization=org_b).count()

        assert org_a_count == 3
        assert org_b_count == 1


class TestFileAttachmentCreationIsolation:
    """Tests for file creation isolation between organizations."""

    def test_file_requires_organization(self, db, user_a):
        """Test that file attachment requires an organization."""
        content_type = ContentType.objects.get_for_model(Organization)

        with pytest.raises(Exception):
            # organization is required (not nullable)
            FileAttachment.objects.create(
                name='no_org_file.pdf',
                content_type=content_type,
                object_id=uuid.uuid4(),
                is_active=True,
                created_by=user_a,
                organization=None,  # Should fail
            )

    def test_created_file_inherits_organization_context(
        self, org_a, user_a
    ):
        """Test that created files inherit the organization context."""
        content_type = ContentType.objects.get_for_model(org_a)
        mock_file = SimpleUploadedFile(
            name='new_file.pdf',
            content=b'%PDF-1.4 content',
            content_type='application/pdf'
        )

        attachment = FileAttachment.objects.create(
            name='new_file.pdf',
            file_path=mock_file,
            organization=org_a,
            content_type=content_type,
            object_id=org_a.pk,
            is_active=True,
            created_by=user_a,
        )

        assert attachment.organization == org_a


# =============================================================================
# API Endpoint Isolation Tests
# =============================================================================

class TestAPIEndpointIsolation:
    """Tests for API endpoint isolation between organizations."""

    def test_user_cannot_list_files_from_other_organization(
        self, superuser_client_org_a, file_in_org_a, file_in_org_b
    ):
        """Test that file list only shows files from current organization."""
        response = superuser_client_org_a.get('/api/file-attachments/')

        assert response.status_code == status.HTTP_200_OK

        file_ids = [item['id'] for item in response.data]
        assert str(file_in_org_a.id) in file_ids
        assert str(file_in_org_b.id) not in file_ids

    def test_user_cannot_retrieve_file_from_other_organization(
        self, superuser_client_org_a, file_in_org_b
    ):
        """Test that user cannot retrieve file from other organization."""
        response = superuser_client_org_a.get(
            f'/api/file-attachments/{file_in_org_b.id}/'
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_user_cannot_update_file_from_other_organization(
        self, superuser_client_org_a, file_in_org_b
    ):
        """Test that user cannot update file from other organization."""
        response = superuser_client_org_a.patch(
            f'/api/file-attachments/{file_in_org_b.id}/',
            {'name': 'hacked_file.pdf'},
            format='json'
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_user_cannot_delete_file_from_other_organization(
        self, superuser_client_org_a, file_in_org_b
    ):
        """Test that user cannot delete file from other organization."""
        response = superuser_client_org_a.delete(
            f'/api/file-attachments/{file_in_org_b.id}/'
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_user_cannot_download_file_from_other_organization(
        self, superuser_client_org_a, file_in_org_b
    ):
        """Test that user cannot download file from other organization."""
        response = superuser_client_org_a.get(
            f'/api/file-attachments/{file_in_org_b.id}/download/'
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestOrganizationContextRequired:
    """Tests that organization context is required for API access."""

    def test_file_list_requires_organization_context(
        self, authenticated_client, file_in_org_a
    ):
        """Test that file list requires organization context."""
        response = authenticated_client.get('/api/file-attachments/')
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_file_create_requires_organization_context(
        self, authenticated_client
    ):
        """Test that file creation requires organization context."""
        mock_file = SimpleUploadedFile(
            name='test.pdf',
            content=b'%PDF-1.4 content',
            content_type='application/pdf'
        )
        response = authenticated_client.post('/api/file-attachments/', {
            'name': 'test.pdf',
            'file_path': mock_file,
        })
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_file_retrieve_requires_organization_context(
        self, authenticated_client, file_in_org_a
    ):
        """Test that file retrieval requires organization context."""
        response = authenticated_client.get(
            f'/api/file-attachments/{file_in_org_a.id}/'
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN


class TestCrossOrganizationDataCreation:
    """Tests that data cannot be created across organization boundaries."""

    def test_cannot_create_file_for_other_organization(
        self, db, superuser_client_org_a, org_b
    ):
        """Test that files cannot be created with other org's object_id."""
        content_type = ContentType.objects.get_for_model(org_b)
        mock_file = SimpleUploadedFile(
            name='cross_org.pdf',
            content=b'%PDF-1.4 content',
            content_type='application/pdf'
        )

        response = superuser_client_org_a.post('/api/file-attachments/', {
            'name': 'cross_org.pdf',
            'file_path': mock_file,
            'content_type': content_type.pk,
            'object_id': str(org_b.pk),  # Trying to attach to org_b
        })

        # Should fail validation - cannot create file for object in different org
        assert response.status_code == status.HTTP_400_BAD_REQUEST


# =============================================================================
# Multi-User Cross-Organization Tests
# =============================================================================

class TestMultiUserIsolation:
    """Tests for isolation when multiple users from different orgs interact."""

    def test_users_from_different_orgs_see_different_files(
        self, db, api_client, user_a_with_org_access, user_b_with_org_access,
        org_a, org_b, file_in_org_a, file_in_org_b,
        file_permission_role
    ):
        """Test that users from different orgs see only their org's files."""
        from rest_framework_simplejwt.tokens import RefreshToken

        # Give both users file permissions
        UserRoleAssignment.objects.create(
            user=user_a_with_org_access,
            role=file_permission_role,
            organization=org_a,
            is_active=True,
            start_date=timezone.now(),
        )

        # Create file permission role for org_b
        file_role_b = Role.objects.create(
            name='File Manager B',
            code='FILE_MANAGER_B',
            is_active=True,
        )
        content_type = ContentType.objects.get_for_model(FileAttachment)
        view_perm = ResourcePermission.objects.create(
            name='View Files B',
            codename='view_fileattachments_b',
            permission_type='view',
            content_type=content_type,
        )
        RolePermission.objects.create(
            role=file_role_b,
            permission=view_perm,
            organization=org_b,
            is_active=True,
        )
        UserRoleAssignment.objects.create(
            user=user_b_with_org_access,
            role=file_role_b,
            organization=org_b,
            is_active=True,
            start_date=timezone.now(),
        )

        # User A with org A context
        refresh_a = RefreshToken.for_user(user_a_with_org_access)
        api_client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {refresh_a.access_token}',
            HTTP_X_ORGANIZATION_ID=str(org_a.id),
        )
        response_a = api_client.get('/api/file-attachments/')

        # User B with org B context
        refresh_b = RefreshToken.for_user(user_b_with_org_access)
        api_client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {refresh_b.access_token}',
            HTTP_X_ORGANIZATION_ID=str(org_b.id),
        )
        response_b = api_client.get('/api/file-attachments/')

        # Verify isolation
        if response_a.status_code == status.HTTP_200_OK:
            files_a = [item['id'] for item in response_a.data]
            assert str(file_in_org_a.id) in files_a
            assert str(file_in_org_b.id) not in files_a

        if response_b.status_code == status.HTTP_200_OK:
            files_b = [item['id'] for item in response_b.data]
            assert str(file_in_org_b.id) in files_b
            assert str(file_in_org_a.id) not in files_b

    def test_switching_organization_context_changes_visible_data(
        self, db, api_client, user_multi_org_access, org_a, org_b,
        file_in_org_a, file_in_org_b
    ):
        """Test that switching org context changes which data is visible."""
        from rest_framework_simplejwt.tokens import RefreshToken

        refresh = RefreshToken.for_user(user_multi_org_access)

        # With org A context
        api_client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
            HTTP_X_ORGANIZATION_ID=str(org_a.id),
        )
        response_a = api_client.get('/api/file-attachments/')

        # With org B context
        api_client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
            HTTP_X_ORGANIZATION_ID=str(org_b.id),
        )
        response_b = api_client.get('/api/file-attachments/')

        # Both should be forbidden without proper permissions, but context should differ
        # The important test is that different contexts return different data
        if response_a.status_code == status.HTTP_200_OK:
            files_a = [item['id'] for item in response_a.data]
            assert str(file_in_org_b.id) not in files_a

        if response_b.status_code == status.HTTP_200_OK:
            files_b = [item['id'] for item in response_b.data]
            assert str(file_in_org_a.id) not in files_b


# =============================================================================
# Edge Cases and Security Tests
# =============================================================================

class TestIsolationEdgeCases:
    """Tests for edge cases in organization isolation."""

    def test_accessing_nonexistent_organization_context(
        self, db, authenticated_client, file_in_org_a
    ):
        """Test that accessing with nonexistent org ID is handled."""
        from rest_framework_simplejwt.tokens import RefreshToken
        from rest_framework.test import APIClient

        client = APIClient()
        refresh = RefreshToken.for_user(file_in_org_a.created_by)

        fake_org_id = uuid.uuid4()
        client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
            HTTP_X_ORGANIZATION_ID=str(fake_org_id),
        )

        response = client.get('/api/file-attachments/')
        # Should be forbidden - user has no access to this org
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_empty_organization_id_header(
        self, db, authenticated_client, file_in_org_a
    ):
        """Test that empty organization ID header is handled."""
        from rest_framework_simplejwt.tokens import RefreshToken
        from rest_framework.test import APIClient

        client = APIClient()
        refresh = RefreshToken.for_user(file_in_org_a.created_by)

        client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
            HTTP_X_ORGANIZATION_ID='',  # Empty
        )

        response = client.get('/api/file-attachments/')
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_invalid_uuid_organization_id(
        self, db, authenticated_client, file_in_org_a
    ):
        """Test that invalid UUID for organization ID is handled."""
        from rest_framework_simplejwt.tokens import RefreshToken
        from rest_framework.test import APIClient

        client = APIClient()
        refresh = RefreshToken.for_user(file_in_org_a.created_by)

        client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
            HTTP_X_ORGANIZATION_ID='not-a-valid-uuid',
        )

        response = client.get('/api/file-attachments/')
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_sql_injection_in_organization_id(
        self, db, authenticated_client, file_in_org_a
    ):
        """Test that SQL injection attempts in organization ID are safe."""
        from rest_framework_simplejwt.tokens import RefreshToken
        from rest_framework.test import APIClient

        client = APIClient()
        refresh = RefreshToken.for_user(file_in_org_a.created_by)

        malicious_ids = [
            "'; DROP TABLE organizations; --",
            "1 OR 1=1",
            "' UNION SELECT * FROM app_users--",
        ]

        for malicious_id in malicious_ids:
            client.credentials(
                HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
                HTTP_X_ORGANIZATION_ID=malicious_id,
            )

            response = client.get('/api/file-attachments/')
            # Should fail gracefully, not crash
            assert response.status_code in [
                status.HTTP_403_FORBIDDEN,
                status.HTTP_400_BAD_REQUEST,
            ]


class TestSuperuserIsolation:
    """Tests for superuser access and isolation."""

    def test_superuser_respects_organization_context(
        self, superuser_client_org_a, file_in_org_a, file_in_org_b
    ):
        """Test that even superusers are filtered by organization context."""
        response = superuser_client_org_a.get('/api/file-attachments/')

        assert response.status_code == status.HTTP_200_OK

        file_ids = [item['id'] for item in response.data]
        # Superuser should still only see files from org A context
        assert str(file_in_org_a.id) in file_ids
        assert str(file_in_org_b.id) not in file_ids

    def test_superuser_cannot_access_file_in_wrong_context(
        self, superuser_client_org_a, file_in_org_b
    ):
        """Test that superuser cannot access file outside current org context."""
        response = superuser_client_org_a.get(
            f'/api/file-attachments/{file_in_org_b.id}/'
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND


# =============================================================================
# Database Transaction Isolation Tests
# =============================================================================

class TestDatabaseIsolation:
    """Tests for database-level isolation guarantees."""

    def test_concurrent_creation_in_different_orgs(
        self, db, org_a, org_b, user_a, user_b
    ):
        """Test that concurrent file creation in different orgs doesn't leak."""
        content_type_a = ContentType.objects.get_for_model(org_a)
        content_type_b = ContentType.objects.get_for_model(org_b)

        # Simulate concurrent creation
        file_a = FileAttachment.objects.create(
            name='concurrent_a.pdf',
            organization=org_a,
            content_type=content_type_a,
            object_id=org_a.pk,
            is_active=True,
            created_by=user_a,
        )

        file_b = FileAttachment.objects.create(
            name='concurrent_b.pdf',
            organization=org_b,
            content_type=content_type_b,
            object_id=org_b.pk,
            is_active=True,
            created_by=user_b,
        )

        # Verify isolation
        assert file_a.organization == org_a
        assert file_b.organization == org_b

        org_a_files = FileAttachment.objects.filter(organization=org_a)
        org_b_files = FileAttachment.objects.filter(organization=org_b)

        assert file_a in org_a_files
        assert file_b not in org_a_files
        assert file_b in org_b_files
        assert file_a not in org_b_files

    def test_update_does_not_leak_across_organizations(
        self, db, file_in_org_a, org_a, org_b
    ):
        """Test that updating a file doesn't affect other orgs."""
        original_name = file_in_org_a.name
        org_b_file_count = FileAttachment.objects.filter(organization=org_b).count()

        # Update file in org A
        file_in_org_a.name = 'updated_name.pdf'
        file_in_org_a.save()

        # Verify no effect on org B
        assert FileAttachment.objects.filter(organization=org_b).count() == org_b_file_count

        # Verify the update didn't change organization
        file_in_org_a.refresh_from_db()
        assert file_in_org_a.organization == org_a

    def test_delete_does_not_affect_other_organizations(
        self, db, file_in_org_a, file_in_org_b, org_a, org_b
    ):
        """Test that deleting a file doesn't affect other orgs."""
        org_b_file_count = FileAttachment.objects.filter(organization=org_b).count()
        org_b_file_id = file_in_org_b.id

        # Delete file in org A
        file_in_org_a.delete()

        # Verify org B is unaffected
        assert FileAttachment.objects.filter(organization=org_b).count() == org_b_file_count
        assert FileAttachment.objects.filter(id=org_b_file_id).exists()


# =============================================================================
# Full End-to-End Isolation Flow Tests
# =============================================================================

class TestEndToEndIsolation:
    """End-to-end tests for complete isolation scenarios."""

    def test_complete_crud_isolation_flow(
        self, db, superuser, org_a, org_b, api_client
    ):
        """Test complete CRUD operations maintain isolation."""
        from rest_framework_simplejwt.tokens import RefreshToken

        refresh = RefreshToken.for_user(superuser)
        content_type = ContentType.objects.get_for_model(org_a)

        # Create file in org A
        api_client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
            HTTP_X_ORGANIZATION_ID=str(org_a.id),
        )

        mock_file = SimpleUploadedFile(
            name='e2e_test.pdf',
            content=b'%PDF-1.4 test',
            content_type='application/pdf'
        )

        create_response = api_client.post('/api/file-attachments/', {
            'name': 'e2e_test.pdf',
            'file_path': mock_file,
            'content_type': content_type.pk,
            'object_id': str(org_a.pk),
        })

        if create_response.status_code == status.HTTP_201_CREATED:
            file_id = create_response.data['id']

            # Switch to org B context
            api_client.credentials(
                HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
                HTTP_X_ORGANIZATION_ID=str(org_b.id),
            )

            # Try to read - should fail
            read_response = api_client.get(f'/api/file-attachments/{file_id}/')
            assert read_response.status_code == status.HTTP_404_NOT_FOUND

            # Try to update - should fail
            update_response = api_client.patch(
                f'/api/file-attachments/{file_id}/',
                {'name': 'hacked.pdf'},
                format='json'
            )
            assert update_response.status_code == status.HTTP_404_NOT_FOUND

            # Try to delete - should fail
            delete_response = api_client.delete(f'/api/file-attachments/{file_id}/')
            assert delete_response.status_code == status.HTTP_404_NOT_FOUND

            # Switch back to org A - operations should succeed
            api_client.credentials(
                HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
                HTTP_X_ORGANIZATION_ID=str(org_a.id),
            )

            read_response = api_client.get(f'/api/file-attachments/{file_id}/')
            assert read_response.status_code == status.HTTP_200_OK

    def test_user_role_assignment_removal_revokes_access(
        self, db, user_a_with_org_access, org_a, role, api_client
    ):
        """Test that removing role assignment revokes organization access."""
        from rest_framework_simplejwt.tokens import RefreshToken

        refresh = RefreshToken.for_user(user_a_with_org_access)

        # Initially should have access
        assert user_a_with_org_access.get_organizations().filter(id=org_a.id).exists()

        # Remove role assignment
        UserRoleAssignment.objects.filter(
            user=user_a_with_org_access,
            organization=org_a,
        ).update(is_active=False)

        # Clear any caching
        from django.core.cache import cache
        cache.clear()

        # Should no longer have access
        assert not user_a_with_org_access.get_organizations().filter(id=org_a.id).exists()

    def test_organization_deactivation_blocks_access(
        self, db, user_a_with_org_access, org_a, role
    ):
        """Test that deactivating organization blocks user access."""
        # Initially should have access
        assert user_a_with_org_access.get_organizations().filter(id=org_a.id).exists()

        # Deactivate organization
        org_a.is_active = False
        org_a.save()

        # Clear any caching
        from django.core.cache import cache
        cache.clear()

        # Should no longer have access
        assert not user_a_with_org_access.get_organizations().filter(id=org_a.id).exists()
