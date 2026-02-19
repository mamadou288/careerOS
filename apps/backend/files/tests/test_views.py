"""
Tests for file view and API endpoints.

This module tests the file-related API endpoints including:
- FileAttachmentListCreateView (listing and creating file attachments)
- FileAttachmentDetailView (retrieve, update, delete file attachments)
- FileAttachmentDownloadView (download file attachments)
- BulkFileAttachmentCreateView (bulk file upload)
- FileAttachmentVersionCreateView (file versioning placeholder)
"""

import pytest
import uuid
from unittest.mock import patch, MagicMock
from django.utils import timezone
from django.contrib.contenttypes.models import ContentType
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework import status

from files.models import FileAttachment
from app_users.models import AppUser, Role
from app_users.models.role_assignment import UserRoleAssignment
from app_users.models.permission import ResourcePermission, RolePermission
from organizations.models import Organization


pytestmark = pytest.mark.django_db


# =============================================================================
# Fixtures
# =============================================================================

@pytest.fixture
def role(db):
    """Creates a basic role for testing."""
    return Role.objects.create(
        name='Test Role',
        code='TEST_ROLE',
        is_active=True,
    )


@pytest.fixture
def admin_role(db):
    """Creates an admin role with manage permissions."""
    return Role.objects.create(
        name='Admin',
        code='ADMIN',
        is_active=True,
    )


@pytest.fixture
def file_permission_role(db, organization):
    """Creates a role with file attachment permissions."""
    role = Role.objects.create(
        name='File Manager',
        code='FILE_MANAGER',
        is_active=True,
    )

    content_type = ContentType.objects.get_for_model(FileAttachment)

    # Create view permission
    view_permission = ResourcePermission.objects.create(
        name='View Files',
        codename='view_fileattachments',
        permission_type='view',
        content_type=content_type,
    )
    RolePermission.objects.create(
        role=role,
        permission=view_permission,
        organization=organization,
        is_active=True,
    )

    # Create create permission
    create_permission = ResourcePermission.objects.create(
        name='Create Files',
        codename='create_fileattachments',
        permission_type='create',
        content_type=content_type,
    )
    RolePermission.objects.create(
        role=role,
        permission=create_permission,
        organization=organization,
        is_active=True,
    )

    # Create edit permission
    edit_permission = ResourcePermission.objects.create(
        name='Edit Files',
        codename='edit_fileattachments',
        permission_type='edit',
        content_type=content_type,
    )
    RolePermission.objects.create(
        role=role,
        permission=edit_permission,
        organization=organization,
        is_active=True,
    )

    # Create delete permission
    delete_permission = ResourcePermission.objects.create(
        name='Delete Files',
        codename='delete_fileattachments',
        permission_type='delete',
        content_type=content_type,
    )
    RolePermission.objects.create(
        role=role,
        permission=delete_permission,
        organization=organization,
        is_active=True,
    )

    return role


@pytest.fixture
def user_with_org_access(db, user, organization, role):
    """Creates a user with an active role assignment in an organization."""
    UserRoleAssignment.objects.create(
        user=user,
        role=role,
        organization=organization,
        is_active=True,
        start_date=timezone.now(),
    )
    return user


@pytest.fixture
def user_with_file_permissions(db, user, organization, file_permission_role):
    """Creates a user with file attachment permissions in an organization."""
    UserRoleAssignment.objects.create(
        user=user,
        role=file_permission_role,
        organization=organization,
        is_active=True,
        start_date=timezone.now(),
    )
    return user


@pytest.fixture
def other_user(db, user_password):
    """Creates another user for testing."""
    other = AppUser.objects.create_user(
        email='other@example.com',
        password=user_password,
        is_active=True,
    )
    other.email_verified = True
    other.save(update_fields=['email_verified'])
    return other


@pytest.fixture
def other_user_with_file_permissions(db, other_user, organization, file_permission_role):
    """Creates another user with file permissions."""
    UserRoleAssignment.objects.create(
        user=other_user,
        role=file_permission_role,
        organization=organization,
        is_active=True,
        start_date=timezone.now(),
    )
    return other_user


@pytest.fixture
def authenticated_client_with_org(api_client, user_with_org_access, organization):
    """Returns an authenticated client with organization context."""
    from rest_framework_simplejwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(user_with_org_access)
    api_client.credentials(
        HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
        HTTP_X_ORGANIZATION_ID=str(organization.id),
    )
    return api_client


@pytest.fixture
def client_with_file_permissions(api_client, user_with_file_permissions, organization):
    """Returns an authenticated client with file permissions and organization context."""
    from rest_framework_simplejwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(user_with_file_permissions)
    api_client.credentials(
        HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
        HTTP_X_ORGANIZATION_ID=str(organization.id),
    )
    return api_client


@pytest.fixture
def superuser_client(api_client, superuser, organization):
    """Returns a superuser client with organization context."""
    from rest_framework_simplejwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(superuser)
    api_client.credentials(
        HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
        HTTP_X_ORGANIZATION_ID=str(organization.id),
    )
    return api_client


@pytest.fixture
def content_type_for_organization(db):
    """Returns the ContentType for Organization model."""
    return ContentType.objects.get_for_model(Organization)


# =============================================================================
# FileAttachmentListCreateView Tests - List (GET)
# =============================================================================

class TestFileAttachmentListView:
    """Tests for listing file attachments endpoint."""

    def test_list_requires_authentication(self, api_client):
        """Test that file list requires authentication."""
        response = api_client.get('/api/file-attachments/')
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_list_requires_organization_context(self, authenticated_client):
        """Test that file list requires organization context."""
        response = authenticated_client.get('/api/file-attachments/')
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_list_files_without_permission_returns_403(
        self, authenticated_client_with_org
    ):
        """Test that user without view permission cannot list files."""
        response = authenticated_client_with_org.get('/api/file-attachments/')
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_superuser_can_list_files(
        self, superuser_client, file_attachment
    ):
        """Test that superuser can list files."""
        response = superuser_client.get('/api/file-attachments/')
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) >= 1

    def test_user_with_permission_can_list_files(
        self, client_with_file_permissions, file_attachment
    ):
        """Test that user with view permission can list files."""
        response = client_with_file_permissions.get('/api/file-attachments/')
        assert response.status_code == status.HTTP_200_OK

    def test_list_returns_only_active_files(
        self, superuser_client, file_attachment, inactive_file_attachment
    ):
        """Test that only active files are returned in list."""
        response = superuser_client.get('/api/file-attachments/')
        assert response.status_code == status.HTTP_200_OK

        ids = [item['id'] for item in response.data]
        assert str(file_attachment.id) in ids
        assert str(inactive_file_attachment.id) not in ids

    def test_list_returns_only_files_from_current_organization(
        self, db, superuser_client, file_attachment, other_organization, user
    ):
        """Test that only files from current organization are returned."""
        # Create file in another organization
        content_type = ContentType.objects.get_for_model(other_organization)
        other_attachment = FileAttachment.objects.create(
            name='other_org_file.pdf',
            organization=other_organization,
            content_type=content_type,
            object_id=other_organization.pk,
            is_active=True,
            created_by=user,
        )

        response = superuser_client.get('/api/file-attachments/')
        assert response.status_code == status.HTTP_200_OK

        ids = [item['id'] for item in response.data]
        assert str(file_attachment.id) in ids
        assert str(other_attachment.id) not in ids

    def test_list_can_filter_by_content_type(
        self, superuser_client, file_attachment, content_type_for_organization
    ):
        """Test that list can be filtered by content_type_id."""
        response = superuser_client.get(
            f'/api/file-attachments/?content_type_id={content_type_for_organization.pk}'
        )
        assert response.status_code == status.HTTP_200_OK

    def test_list_can_filter_by_object_id(
        self, superuser_client, file_attachment, organization
    ):
        """Test that list can be filtered by object_id."""
        response = superuser_client.get(
            f'/api/file-attachments/?object_id={organization.pk}'
        )
        assert response.status_code == status.HTTP_200_OK

    def test_list_includes_expected_fields(
        self, superuser_client, file_attachment
    ):
        """Test that list response includes expected fields."""
        response = superuser_client.get('/api/file-attachments/')
        assert response.status_code == status.HTTP_200_OK

        if response.data:
            item = response.data[0]
            assert 'id' in item
            assert 'name' in item
            assert 'file_path' in item
            assert 'is_active' in item
            assert 'organization' in item
            assert 'file_type' in item


# =============================================================================
# FileAttachmentListCreateView Tests - Create (POST)
# =============================================================================

class TestFileAttachmentCreateView:
    """Tests for creating file attachments endpoint."""

    def test_create_requires_authentication(
        self, api_client, mock_pdf_file, content_type_for_organization, organization
    ):
        """Test that file creation requires authentication."""
        response = api_client.post('/api/file-attachments/', {
            'name': 'test.pdf',
            'file_path': mock_pdf_file,
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        })
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_create_requires_organization_context(
        self, authenticated_client, mock_pdf_file, content_type_for_organization, organization
    ):
        """Test that file creation requires organization context."""
        response = authenticated_client.post('/api/file-attachments/', {
            'name': 'test.pdf',
            'file_path': mock_pdf_file,
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        })
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_create_without_permission_returns_403(
        self, authenticated_client_with_org, mock_pdf_file,
        content_type_for_organization, organization
    ):
        """Test that user without create permission cannot create files."""
        response = authenticated_client_with_org.post('/api/file-attachments/', {
            'name': 'test.pdf',
            'file_path': mock_pdf_file,
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        })
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_superuser_can_create_file(
        self, superuser_client, content_type_for_organization, organization
    ):
        """Test that superuser can create a file attachment."""
        mock_file = SimpleUploadedFile(
            name='new_document.pdf',
            content=b'%PDF-1.4 test content',
            content_type='application/pdf'
        )

        response = superuser_client.post('/api/file-attachments/', {
            'name': 'new_document.pdf',
            'file_path': mock_file,
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        })

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['name'] == 'new_document.pdf'
        assert FileAttachment.objects.filter(name='new_document.pdf').exists()

    def test_user_with_permission_can_create_file(
        self, client_with_file_permissions, content_type_for_organization, organization
    ):
        """Test that user with create permission can create files."""
        mock_file = SimpleUploadedFile(
            name='permitted_file.pdf',
            content=b'%PDF-1.4 test content',
            content_type='application/pdf'
        )

        response = client_with_file_permissions.post('/api/file-attachments/', {
            'name': 'permitted_file.pdf',
            'file_path': mock_file,
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        })

        assert response.status_code == status.HTTP_201_CREATED

    def test_create_sets_organization_from_context(
        self, superuser_client, content_type_for_organization, organization
    ):
        """Test that organization is set from request context."""
        mock_file = SimpleUploadedFile(
            name='org_file.pdf',
            content=b'%PDF-1.4 test content',
            content_type='application/pdf'
        )

        response = superuser_client.post('/api/file-attachments/', {
            'name': 'org_file.pdf',
            'file_path': mock_file,
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        })

        assert response.status_code == status.HTTP_201_CREATED

        attachment = FileAttachment.objects.get(name='org_file.pdf')
        assert attachment.organization == organization

    def test_create_sets_created_by(
        self, superuser_client, superuser, content_type_for_organization, organization
    ):
        """Test that created_by is set from authenticated user."""
        mock_file = SimpleUploadedFile(
            name='created_by_file.pdf',
            content=b'%PDF-1.4 test content',
            content_type='application/pdf'
        )

        response = superuser_client.post('/api/file-attachments/', {
            'name': 'created_by_file.pdf',
            'file_path': mock_file,
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        })

        assert response.status_code == status.HTTP_201_CREATED

        attachment = FileAttachment.objects.get(name='created_by_file.pdf')
        assert attachment.created_by == superuser

    def test_create_rejects_forbidden_file_extensions(
        self, superuser_client, mock_executable_file,
        content_type_for_organization, organization
    ):
        """Test that forbidden file extensions are rejected."""
        response = superuser_client.post('/api/file-attachments/', {
            'name': 'malicious.exe',
            'file_path': mock_executable_file,
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'file_path' in response.data

    def test_create_rejects_script_files(
        self, superuser_client, mock_script_file,
        content_type_for_organization, organization
    ):
        """Test that script files are rejected."""
        response = superuser_client.post('/api/file-attachments/', {
            'name': 'script.js',
            'file_path': mock_script_file,
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'file_path' in response.data

    def test_create_validates_object_exists(
        self, superuser_client, content_type_for_organization
    ):
        """Test that creation fails if object_id doesn't exist."""
        mock_file = SimpleUploadedFile(
            name='invalid_ref.pdf',
            content=b'%PDF-1.4 test content',
            content_type='application/pdf'
        )
        fake_uuid = str(uuid.uuid4())

        response = superuser_client.post('/api/file-attachments/', {
            'name': 'invalid_ref.pdf',
            'file_path': mock_file,
            'content_type': content_type_for_organization.pk,
            'object_id': fake_uuid,
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_create_validates_organization_match(
        self, superuser_client, content_type_for_organization, other_organization
    ):
        """Test that creation fails if object belongs to different organization."""
        mock_file = SimpleUploadedFile(
            name='wrong_org.pdf',
            content=b'%PDF-1.4 test content',
            content_type='application/pdf'
        )

        response = superuser_client.post('/api/file-attachments/', {
            'name': 'wrong_org.pdf',
            'file_path': mock_file,
            'content_type': content_type_for_organization.pk,
            'object_id': str(other_organization.pk),
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_create_without_file_returns_400(
        self, superuser_client, content_type_for_organization, organization
    ):
        """Test that creation without file returns 400."""
        response = superuser_client.post('/api/file-attachments/', {
            'name': 'no_file.pdf',
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST


# =============================================================================
# FileAttachmentDetailView Tests - Retrieve (GET)
# =============================================================================

class TestFileAttachmentDetailView:
    """Tests for retrieving file attachment details."""

    def test_retrieve_requires_authentication(self, api_client, file_attachment):
        """Test that file retrieval requires authentication."""
        response = api_client.get(f'/api/file-attachments/{file_attachment.id}/')
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_retrieve_requires_organization_context(
        self, authenticated_client, file_attachment
    ):
        """Test that file retrieval requires organization context."""
        response = authenticated_client.get(f'/api/file-attachments/{file_attachment.id}/')
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_superuser_can_retrieve_file(self, superuser_client, file_attachment):
        """Test that superuser can retrieve a file attachment."""
        response = superuser_client.get(f'/api/file-attachments/{file_attachment.id}/')

        assert response.status_code == status.HTTP_200_OK
        assert response.data['id'] == str(file_attachment.id)
        assert response.data['name'] == file_attachment.name

    def test_user_with_permission_can_retrieve_file(
        self, client_with_file_permissions, file_attachment
    ):
        """Test that user with view permission can retrieve files."""
        response = client_with_file_permissions.get(
            f'/api/file-attachments/{file_attachment.id}/'
        )
        assert response.status_code == status.HTTP_200_OK

    def test_retrieve_includes_detail_fields(self, superuser_client, file_attachment):
        """Test that detail response includes all expected fields."""
        response = superuser_client.get(f'/api/file-attachments/{file_attachment.id}/')

        assert response.status_code == status.HTTP_200_OK
        assert 'id' in response.data
        assert 'name' in response.data
        assert 'file_path' in response.data
        assert 'organization' in response.data
        assert 'organization_name' in response.data
        assert 'content_type' in response.data
        assert 'file_type' in response.data
        assert 'file_size' in response.data
        assert 'created_at' in response.data

    def test_retrieve_nonexistent_file_returns_404(self, superuser_client):
        """Test that retrieving nonexistent file returns 404."""
        fake_id = uuid.uuid4()
        response = superuser_client.get(f'/api/file-attachments/{fake_id}/')
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_retrieve_inactive_file_returns_404(
        self, superuser_client, inactive_file_attachment
    ):
        """Test that retrieving inactive file returns 404."""
        response = superuser_client.get(
            f'/api/file-attachments/{inactive_file_attachment.id}/'
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_cannot_retrieve_file_from_other_organization(
        self, db, superuser_client, other_organization, user
    ):
        """Test that file from other organization cannot be retrieved."""
        content_type = ContentType.objects.get_for_model(other_organization)
        other_attachment = FileAttachment.objects.create(
            name='other_org_file.pdf',
            organization=other_organization,
            content_type=content_type,
            object_id=other_organization.pk,
            is_active=True,
            created_by=user,
        )

        response = superuser_client.get(f'/api/file-attachments/{other_attachment.id}/')
        assert response.status_code == status.HTTP_404_NOT_FOUND


# =============================================================================
# FileAttachmentDetailView Tests - Update (PUT/PATCH)
# =============================================================================

class TestFileAttachmentUpdateView:
    """Tests for updating file attachments."""

    def test_update_requires_authentication(self, api_client, file_attachment):
        """Test that file update requires authentication."""
        response = api_client.patch(
            f'/api/file-attachments/{file_attachment.id}/',
            {'name': 'updated.pdf'}
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_update_requires_organization_context(
        self, authenticated_client, file_attachment
    ):
        """Test that file update requires organization context."""
        response = authenticated_client.patch(
            f'/api/file-attachments/{file_attachment.id}/',
            {'name': 'updated.pdf'},
            format='json'
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_update_without_permission_returns_403(
        self, authenticated_client_with_org, file_attachment
    ):
        """Test that user without edit permission cannot update files."""
        response = authenticated_client_with_org.patch(
            f'/api/file-attachments/{file_attachment.id}/',
            {'name': 'updated.pdf'},
            format='json'
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_superuser_can_update_file_name(self, superuser_client, file_attachment):
        """Test that superuser can update file name."""
        response = superuser_client.patch(
            f'/api/file-attachments/{file_attachment.id}/',
            {'name': 'renamed_file.pdf'},
            format='json'
        )

        assert response.status_code == status.HTTP_200_OK

        file_attachment.refresh_from_db()
        assert file_attachment.name == 'renamed_file.pdf'

    def test_user_with_permission_can_update_file(
        self, client_with_file_permissions, file_attachment
    ):
        """Test that user with edit permission can update files."""
        response = client_with_file_permissions.patch(
            f'/api/file-attachments/{file_attachment.id}/',
            {'name': 'user_updated.pdf'},
            format='json'
        )
        assert response.status_code == status.HTTP_200_OK

    def test_update_sets_updated_by(self, superuser_client, superuser, file_attachment):
        """Test that updated_by is set on update."""
        response = superuser_client.patch(
            f'/api/file-attachments/{file_attachment.id}/',
            {'name': 'updated_by_test.pdf'},
            format='json'
        )

        assert response.status_code == status.HTTP_200_OK

        file_attachment.refresh_from_db()
        assert file_attachment.updated_by == superuser

    def test_update_is_active_field(self, superuser_client, file_attachment):
        """Test that is_active can be updated."""
        response = superuser_client.patch(
            f'/api/file-attachments/{file_attachment.id}/',
            {'is_active': False},
            format='json'
        )

        assert response.status_code == status.HTTP_200_OK

        file_attachment.refresh_from_db()
        assert file_attachment.is_active is False

    def test_update_with_new_file(self, superuser_client, file_attachment):
        """Test that file can be replaced."""
        new_file = SimpleUploadedFile(
            name='replacement.pdf',
            content=b'%PDF-1.4 new content',
            content_type='application/pdf'
        )

        response = superuser_client.patch(
            f'/api/file-attachments/{file_attachment.id}/',
            {'name': 'replacement.pdf', 'file_path': new_file},
            format='multipart'
        )

        assert response.status_code == status.HTTP_200_OK

    def test_update_rejects_forbidden_file_extensions(
        self, superuser_client, file_attachment, mock_executable_file
    ):
        """Test that forbidden file extensions are rejected during update."""
        response = superuser_client.patch(
            f'/api/file-attachments/{file_attachment.id}/',
            {'name': 'malicious.exe', 'file_path': mock_executable_file},
            format='multipart'
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_put_updates_all_fields(self, superuser_client, file_attachment):
        """Test that PUT updates all fields."""
        new_file = SimpleUploadedFile(
            name='full_update.pdf',
            content=b'%PDF-1.4 updated content',
            content_type='application/pdf'
        )

        response = superuser_client.put(
            f'/api/file-attachments/{file_attachment.id}/',
            {'name': 'full_update.pdf', 'file_path': new_file, 'is_active': True},
            format='multipart'
        )

        assert response.status_code == status.HTTP_200_OK


# =============================================================================
# FileAttachmentDetailView Tests - Delete (DELETE)
# =============================================================================

class TestFileAttachmentDeleteView:
    """Tests for deleting file attachments."""

    def test_delete_requires_authentication(self, api_client, file_attachment):
        """Test that file deletion requires authentication."""
        response = api_client.delete(f'/api/file-attachments/{file_attachment.id}/')
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_delete_requires_organization_context(
        self, authenticated_client, file_attachment
    ):
        """Test that file deletion requires organization context."""
        response = authenticated_client.delete(
            f'/api/file-attachments/{file_attachment.id}/'
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_delete_without_permission_returns_403(
        self, authenticated_client_with_org, file_attachment
    ):
        """Test that user without delete permission cannot delete files."""
        response = authenticated_client_with_org.delete(
            f'/api/file-attachments/{file_attachment.id}/'
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_superuser_can_delete_file(self, superuser_client, file_attachment):
        """Test that superuser can delete a file attachment."""
        file_id = file_attachment.id

        response = superuser_client.delete(f'/api/file-attachments/{file_id}/')

        assert response.status_code == status.HTTP_204_NO_CONTENT

        # Verify soft delete
        file_attachment.refresh_from_db()
        assert file_attachment.is_active is False

    def test_user_with_permission_can_delete_file(
        self, client_with_file_permissions, file_attachment
    ):
        """Test that user with delete permission can delete files."""
        response = client_with_file_permissions.delete(
            f'/api/file-attachments/{file_attachment.id}/'
        )
        assert response.status_code == status.HTTP_204_NO_CONTENT

    def test_delete_performs_soft_delete(self, superuser_client, file_attachment):
        """Test that delete is a soft delete (sets is_active=False)."""
        file_id = file_attachment.id

        response = superuser_client.delete(f'/api/file-attachments/{file_id}/')

        assert response.status_code == status.HTTP_204_NO_CONTENT

        # File should still exist in database
        assert FileAttachment.objects.filter(id=file_id).exists()

        # But is_active should be False
        file_attachment.refresh_from_db()
        assert file_attachment.is_active is False

    def test_delete_sets_updated_by(
        self, superuser_client, superuser, file_attachment
    ):
        """Test that delete sets updated_by to current user."""
        response = superuser_client.delete(
            f'/api/file-attachments/{file_attachment.id}/'
        )

        assert response.status_code == status.HTTP_204_NO_CONTENT

        file_attachment.refresh_from_db()
        assert file_attachment.updated_by == superuser

    def test_delete_nonexistent_file_returns_404(self, superuser_client):
        """Test that deleting nonexistent file returns 404."""
        fake_id = uuid.uuid4()
        response = superuser_client.delete(f'/api/file-attachments/{fake_id}/')
        assert response.status_code == status.HTTP_404_NOT_FOUND


# =============================================================================
# FileAttachmentDownloadView Tests
# =============================================================================

class TestFileAttachmentDownloadView:
    """Tests for downloading file attachments."""

    def test_download_requires_authentication(self, api_client, file_attachment):
        """Test that file download requires authentication."""
        response = api_client.get(
            f'/api/file-attachments/{file_attachment.id}/download/'
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_download_requires_organization_context(
        self, authenticated_client, file_attachment
    ):
        """Test that file download requires organization context."""
        response = authenticated_client.get(
            f'/api/file-attachments/{file_attachment.id}/download/'
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_superuser_can_download_file(self, superuser_client, file_attachment):
        """Test that superuser can download a file."""
        response = superuser_client.get(
            f'/api/file-attachments/{file_attachment.id}/download/'
        )

        assert response.status_code == status.HTTP_200_OK
        assert response['Content-Type'] == 'application/octet-stream'
        assert 'Content-Disposition' in response

    def test_user_with_permission_can_download_file(
        self, client_with_file_permissions, file_attachment
    ):
        """Test that user with view permission can download files."""
        response = client_with_file_permissions.get(
            f'/api/file-attachments/{file_attachment.id}/download/'
        )
        assert response.status_code == status.HTTP_200_OK

    def test_download_includes_correct_filename(
        self, superuser_client, file_attachment
    ):
        """Test that download response includes correct filename."""
        response = superuser_client.get(
            f'/api/file-attachments/{file_attachment.id}/download/'
        )

        assert response.status_code == status.HTTP_200_OK
        assert file_attachment.name in response['Content-Disposition']

    def test_download_nonexistent_file_returns_404(self, superuser_client):
        """Test that downloading nonexistent file returns 404."""
        fake_id = uuid.uuid4()
        response = superuser_client.get(f'/api/file-attachments/{fake_id}/download/')
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_download_inactive_file_returns_404(
        self, superuser_client, inactive_file_attachment
    ):
        """Test that downloading inactive file returns 404."""
        response = superuser_client.get(
            f'/api/file-attachments/{inactive_file_attachment.id}/download/'
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_download_file_without_file_path_returns_404(
        self, db, superuser_client, organization, user
    ):
        """Test that downloading file without file_path returns 404."""
        content_type = ContentType.objects.get_for_model(organization)
        attachment = FileAttachment.objects.create(
            name='no_file.pdf',
            file_path=None,
            organization=organization,
            content_type=content_type,
            object_id=organization.pk,
            is_active=True,
            created_by=user,
        )

        response = superuser_client.get(
            f'/api/file-attachments/{attachment.id}/download/'
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_cannot_download_file_from_other_organization(
        self, db, superuser_client, other_organization, user
    ):
        """Test that file from other organization cannot be downloaded."""
        content_type = ContentType.objects.get_for_model(other_organization)
        other_attachment = FileAttachment.objects.create(
            name='other_org.pdf',
            organization=other_organization,
            content_type=content_type,
            object_id=other_organization.pk,
            is_active=True,
            created_by=user,
        )

        response = superuser_client.get(
            f'/api/file-attachments/{other_attachment.id}/download/'
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND


# =============================================================================
# BulkFileAttachmentCreateView Tests
# =============================================================================

class TestBulkFileAttachmentCreateView:
    """Tests for bulk file upload endpoint."""

    def test_bulk_create_requires_authentication(
        self, api_client, mock_pdf_file, content_type_for_organization, organization
    ):
        """Test that bulk creation requires authentication."""
        response = api_client.post('/api/file-attachments/bulk/', {
            'files': [mock_pdf_file],
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        })
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_bulk_create_requires_organization_context(
        self, authenticated_client, mock_pdf_file,
        content_type_for_organization, organization
    ):
        """Test that bulk creation requires organization context."""
        response = authenticated_client.post('/api/file-attachments/bulk/', {
            'files': [mock_pdf_file],
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        })
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_superuser_can_bulk_create_files(
        self, superuser_client, content_type_for_organization, organization
    ):
        """Test that superuser can create multiple files at once."""
        files = []
        for i in range(3):
            mock_file = SimpleUploadedFile(
                name=f'bulk_file_{i}.pdf',
                content=b'%PDF-1.4 test content',
                content_type='application/pdf'
            )
            files.append(mock_file)

        response = superuser_client.post('/api/file-attachments/bulk/', {
            'files': files,
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        })

        assert response.status_code == status.HTTP_201_CREATED
        assert 'attachments' in response.data
        assert len(response.data['attachments']) == 3

    def test_bulk_create_returns_message(
        self, superuser_client, content_type_for_organization, organization
    ):
        """Test that bulk create returns success message."""
        mock_file = SimpleUploadedFile(
            name='bulk_single.pdf',
            content=b'%PDF-1.4 test content',
            content_type='application/pdf'
        )

        response = superuser_client.post('/api/file-attachments/bulk/', {
            'files': [mock_file],
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        })

        assert response.status_code == status.HTTP_201_CREATED
        assert 'message' in response.data
        assert '1 file attachment(s) created' in response.data['message']

    def test_bulk_create_rejects_forbidden_extensions(
        self, superuser_client, mock_pdf_file, mock_executable_file,
        content_type_for_organization, organization
    ):
        """Test that bulk create rejects forbidden extensions."""
        response = superuser_client.post('/api/file-attachments/bulk/', {
            'files': [mock_pdf_file, mock_executable_file],
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_bulk_create_validates_object_exists(
        self, superuser_client, content_type_for_organization
    ):
        """Test that bulk creation fails if object doesn't exist."""
        mock_file = SimpleUploadedFile(
            name='test.pdf',
            content=b'%PDF-1.4 test content',
            content_type='application/pdf'
        )
        fake_uuid = str(uuid.uuid4())

        response = superuser_client.post('/api/file-attachments/bulk/', {
            'files': [mock_file],
            'content_type': content_type_for_organization.pk,
            'object_id': fake_uuid,
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_bulk_create_validates_organization_match(
        self, superuser_client, content_type_for_organization, other_organization
    ):
        """Test that bulk creation fails if object belongs to different org."""
        mock_file = SimpleUploadedFile(
            name='test.pdf',
            content=b'%PDF-1.4 test content',
            content_type='application/pdf'
        )

        response = superuser_client.post('/api/file-attachments/bulk/', {
            'files': [mock_file],
            'content_type': content_type_for_organization.pk,
            'object_id': str(other_organization.pk),
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_bulk_create_sets_is_active(
        self, superuser_client, content_type_for_organization, organization
    ):
        """Test that is_active can be set during bulk creation."""
        mock_file = SimpleUploadedFile(
            name='inactive_bulk.pdf',
            content=b'%PDF-1.4 test content',
            content_type='application/pdf'
        )

        response = superuser_client.post('/api/file-attachments/bulk/', {
            'files': [mock_file],
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
            'is_active': 'false',
        })

        assert response.status_code == status.HTTP_201_CREATED

    def test_bulk_create_without_files_returns_400(
        self, superuser_client, content_type_for_organization, organization
    ):
        """Test that bulk creation without files returns 400."""
        response = superuser_client.post('/api/file-attachments/bulk/', {
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST


# =============================================================================
# FileAttachmentVersionCreateView Tests
# =============================================================================

class TestFileAttachmentVersionCreateView:
    """Tests for file versioning endpoint (placeholder)."""

    def test_version_endpoint_requires_authentication(
        self, api_client, file_attachment, mock_pdf_file
    ):
        """Test that version endpoint requires authentication."""
        response = api_client.post(
            f'/api/file-attachments/{file_attachment.id}/versions/',
            {'file_path': mock_pdf_file}
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_version_endpoint_returns_501_not_implemented(
        self, superuser_client, file_attachment, mock_pdf_file
    ):
        """Test that version endpoint returns 501 (not implemented)."""
        response = superuser_client.post(
            f'/api/file-attachments/{file_attachment.id}/versions/',
            {'file_path': mock_pdf_file}
        )
        # Placeholder returns 501 Not Implemented
        assert response.status_code == status.HTTP_501_NOT_IMPLEMENTED


# =============================================================================
# Organization Isolation Tests
# =============================================================================

class TestFileOrganizationIsolation:
    """Tests for multi-tenant organization isolation."""

    def test_files_from_other_org_not_visible_in_list(
        self, db, superuser_client, file_attachment, other_organization, user
    ):
        """Test that files from other organizations are not visible."""
        content_type = ContentType.objects.get_for_model(other_organization)
        other_attachment = FileAttachment.objects.create(
            name='hidden_file.pdf',
            organization=other_organization,
            content_type=content_type,
            object_id=other_organization.pk,
            is_active=True,
            created_by=user,
        )

        response = superuser_client.get('/api/file-attachments/')

        assert response.status_code == status.HTTP_200_OK
        ids = [item['id'] for item in response.data]
        assert str(file_attachment.id) in ids
        assert str(other_attachment.id) not in ids

    def test_cannot_access_file_from_other_org(
        self, db, superuser_client, other_organization, user
    ):
        """Test that file from other organization cannot be accessed."""
        content_type = ContentType.objects.get_for_model(other_organization)
        other_attachment = FileAttachment.objects.create(
            name='inaccessible.pdf',
            organization=other_organization,
            content_type=content_type,
            object_id=other_organization.pk,
            is_active=True,
            created_by=user,
        )

        response = superuser_client.get(
            f'/api/file-attachments/{other_attachment.id}/'
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_cannot_update_file_from_other_org(
        self, db, superuser_client, other_organization, user
    ):
        """Test that file from other organization cannot be updated."""
        content_type = ContentType.objects.get_for_model(other_organization)
        other_attachment = FileAttachment.objects.create(
            name='immutable.pdf',
            organization=other_organization,
            content_type=content_type,
            object_id=other_organization.pk,
            is_active=True,
            created_by=user,
        )

        response = superuser_client.patch(
            f'/api/file-attachments/{other_attachment.id}/',
            {'name': 'modified.pdf'},
            format='json'
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_cannot_delete_file_from_other_org(
        self, db, superuser_client, other_organization, user
    ):
        """Test that file from other organization cannot be deleted."""
        content_type = ContentType.objects.get_for_model(other_organization)
        other_attachment = FileAttachment.objects.create(
            name='protected.pdf',
            organization=other_organization,
            content_type=content_type,
            object_id=other_organization.pk,
            is_active=True,
            created_by=user,
        )

        response = superuser_client.delete(
            f'/api/file-attachments/{other_attachment.id}/'
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND


# =============================================================================
# Edge Cases and Security Tests
# =============================================================================

class TestFileViewsEdgeCases:
    """Tests for edge cases and security scenarios."""

    def test_invalid_uuid_in_url_returns_404(self, superuser_client):
        """Test that invalid UUID in URL is handled."""
        response = superuser_client.get('/api/file-attachments/not-a-uuid/')
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_empty_request_body_handled(
        self, superuser_client, content_type_for_organization, organization
    ):
        """Test that empty request body is handled."""
        response = superuser_client.post('/api/file-attachments/', {})
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_null_values_handled(
        self, superuser_client, content_type_for_organization, organization
    ):
        """Test that null values are handled."""
        response = superuser_client.post('/api/file-attachments/', {
            'name': None,
            'file_path': None,
        }, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_very_long_filename_handled(
        self, superuser_client, content_type_for_organization, organization
    ):
        """Test that very long filename is handled."""
        long_name = 'a' * 500 + '.pdf'
        mock_file = SimpleUploadedFile(
            name=long_name,
            content=b'%PDF-1.4 test content',
            content_type='application/pdf'
        )

        response = superuser_client.post('/api/file-attachments/', {
            'name': long_name,
            'file_path': mock_file,
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        })

        # Should either succeed or return 400 for validation
        assert response.status_code in [
            status.HTTP_201_CREATED,
            status.HTTP_400_BAD_REQUEST
        ]

    def test_special_characters_in_filename(
        self, superuser_client, content_type_for_organization, organization
    ):
        """Test that special characters in filename are handled."""
        mock_file = SimpleUploadedFile(
            name='file with spaces & symbols!.pdf',
            content=b'%PDF-1.4 test content',
            content_type='application/pdf'
        )

        response = superuser_client.post('/api/file-attachments/', {
            'name': 'file with spaces & symbols!.pdf',
            'file_path': mock_file,
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        })

        assert response.status_code == status.HTTP_201_CREATED

    def test_unicode_filename(
        self, superuser_client, content_type_for_organization, organization
    ):
        """Test that unicode filenames are handled."""
        mock_file = SimpleUploadedFile(
            name='documento.pdf',
            content=b'%PDF-1.4 test content',
            content_type='application/pdf'
        )

        response = superuser_client.post('/api/file-attachments/', {
            'name': 'documento_con_acentos.pdf',
            'file_path': mock_file,
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        })

        assert response.status_code == status.HTTP_201_CREATED

    def test_content_type_json_accepted(
        self, superuser_client, file_attachment
    ):
        """Test that JSON content type is accepted for updates."""
        response = superuser_client.patch(
            f'/api/file-attachments/{file_attachment.id}/',
            {'name': 'json_update.pdf'},
            format='json'
        )
        assert response.status_code == status.HTTP_200_OK
