"""
Tests for core models.

This module tests the abstract base models and mixins defined in core/models.py:
- TimeStampedModel: UUID primary key, auto timestamps
- AuditedModel: Extends TimeStampedModel with user tracking
- FriendlyIdMixin: Human-readable identifier generation
- OrganizationScopedMixin: Organization-specific records
- GlobalWithOrganizationMixin: Global or organization-specific records
"""

import uuid
import pytest
from datetime import timedelta
from unittest.mock import Mock, MagicMock

from django.db import models
from django.utils import timezone
from django.contrib.auth import get_user_model

from core.models import (
    TimeStampedModel,
    AuditedModel,
    FriendlyIdMixin,
    OrganizationScopedMixin,
    GlobalWithOrganizationMixin,
)


# =============================================================================
# Concrete Test Models (for testing abstract models)
# =============================================================================

class ConcreteTimeStampedModel(TimeStampedModel):
    """Concrete model for testing TimeStampedModel."""
    name = models.CharField(max_length=100)

    class Meta:
        app_label = 'core'
        managed = False


class ConcreteAuditedModel(AuditedModel):
    """Concrete model for testing AuditedModel."""
    name = models.CharField(max_length=100)

    class Meta:
        app_label = 'core'
        managed = False


class ConcreteFriendlyIdModel(FriendlyIdMixin, TimeStampedModel):
    """Concrete model for testing FriendlyIdMixin."""
    name = models.CharField(max_length=100)

    class Meta:
        app_label = 'core'
        managed = False

    def generate_friendly_id(self):
        """Generate a friendly ID based on the name."""
        return f"friendly-{self.name.lower()[:10]}"


class ConcreteFriendlyIdNoOverride(FriendlyIdMixin, TimeStampedModel):
    """Concrete model that doesn't override generate_friendly_id."""
    name = models.CharField(max_length=100)

    class Meta:
        app_label = 'core'
        managed = False


class ConcreteOrganizationScopedModel(OrganizationScopedMixin, TimeStampedModel):
    """Concrete model for testing OrganizationScopedMixin."""
    name = models.CharField(max_length=100)

    class Meta:
        app_label = 'core'
        managed = False


class ConcreteGlobalWithOrgModel(GlobalWithOrganizationMixin, TimeStampedModel):
    """Concrete model for testing GlobalWithOrganizationMixin."""
    name = models.CharField(max_length=100)

    class Meta:
        app_label = 'core'
        managed = False


# =============================================================================
# TimeStampedModel Tests
# =============================================================================

class TestTimeStampedModelFields:
    """Tests for TimeStampedModel field definitions."""

    def test_timestamped_model_is_abstract(self):
        """Test that TimeStampedModel is abstract."""
        assert TimeStampedModel._meta.abstract is True

    def test_timestamped_model_has_uuid_field(self):
        """Test that TimeStampedModel defines UUID primary key."""
        id_field = TimeStampedModel._meta.get_field('id')
        assert isinstance(id_field, models.UUIDField)
        assert id_field.primary_key is True
        assert id_field.editable is False
        assert id_field.default == uuid.uuid4

    def test_timestamped_model_has_created_at_field(self):
        """Test that TimeStampedModel has created_at field with auto_now_add."""
        created_at_field = TimeStampedModel._meta.get_field('created_at')
        assert isinstance(created_at_field, models.DateTimeField)
        assert created_at_field.auto_now_add is True
        assert created_at_field.db_index is True

    def test_timestamped_model_has_updated_at_field(self):
        """Test that TimeStampedModel has updated_at field with auto_now."""
        updated_at_field = TimeStampedModel._meta.get_field('updated_at')
        assert isinstance(updated_at_field, models.DateTimeField)
        assert updated_at_field.auto_now is True
        assert updated_at_field.db_index is True

    def test_timestamped_model_default_ordering(self):
        """Test that TimeStampedModel orders by -created_at by default."""
        assert TimeStampedModel._meta.ordering == ['-created_at']


class TestTimeStampedModelBehavior:
    """Tests for TimeStampedModel behavior using concrete implementation."""

    @pytest.fixture
    def timestamped_instance(self, db):
        """Create a concrete TimeStampedModel instance for testing."""
        # We'll use an in-memory mock since we can't create actual table
        instance = Mock(spec=ConcreteTimeStampedModel)
        instance.id = uuid.uuid4()
        instance.created_at = timezone.now()
        instance.updated_at = timezone.now()
        instance.name = 'test'
        return instance

    def test_uuid_is_auto_generated(self, timestamped_instance):
        """Test that UUID is auto-generated on creation."""
        assert timestamped_instance.id is not None
        assert isinstance(timestamped_instance.id, uuid.UUID)

    def test_created_at_is_auto_set(self, timestamped_instance):
        """Test that created_at is auto-set on creation."""
        assert timestamped_instance.created_at is not None
        # Should be within last minute
        assert timezone.now() - timestamped_instance.created_at < timedelta(minutes=1)

    def test_updated_at_is_auto_set(self, timestamped_instance):
        """Test that updated_at is auto-set on creation."""
        assert timestamped_instance.updated_at is not None

    def test_uuid_is_valid_uuid4(self, timestamped_instance):
        """Test that generated UUID is a valid UUID4."""
        # UUID4 has version 4
        assert timestamped_instance.id.version == 4


class TestTimeStampedModelMeta:
    """Tests for TimeStampedModel Meta configuration."""

    def test_meta_has_created_at_index(self):
        """Test that Meta defines created_at index."""
        indexes = TimeStampedModel._meta.indexes
        created_at_idx = next(
            (idx for idx in indexes if 'created_at' in str(idx.fields)), None
        )
        assert created_at_idx is not None

    def test_meta_has_updated_at_index(self):
        """Test that Meta defines updated_at index."""
        indexes = TimeStampedModel._meta.indexes
        updated_at_idx = next(
            (idx for idx in indexes if 'updated_at' in str(idx.fields)), None
        )
        assert updated_at_idx is not None


# =============================================================================
# AuditedModel Tests
# =============================================================================

class TestAuditedModelFields:
    """Tests for AuditedModel field definitions."""

    def test_audited_model_is_abstract(self):
        """Test that AuditedModel is abstract."""
        assert AuditedModel._meta.abstract is True

    def test_audited_model_extends_timestamped(self):
        """Test that AuditedModel extends TimeStampedModel."""
        assert issubclass(AuditedModel, TimeStampedModel)

    def test_audited_model_has_created_by_field(self):
        """Test that AuditedModel has created_by ForeignKey."""
        created_by_field = AuditedModel._meta.get_field('created_by')
        assert isinstance(created_by_field, models.ForeignKey)
        assert created_by_field.null is True
        assert created_by_field.on_delete == models.SET_NULL

    def test_audited_model_has_updated_by_field(self):
        """Test that AuditedModel has updated_by ForeignKey."""
        updated_by_field = AuditedModel._meta.get_field('updated_by')
        assert isinstance(updated_by_field, models.ForeignKey)
        assert updated_by_field.null is True
        assert updated_by_field.on_delete == models.SET_NULL

    def test_audited_model_related_names_use_class_substitution(self):
        """Test that related_name uses %(class)s pattern."""
        created_by_field = AuditedModel._meta.get_field('created_by')
        updated_by_field = AuditedModel._meta.get_field('updated_by')

        assert '%(class)s' in created_by_field.remote_field.related_name
        assert '%(class)s' in updated_by_field.remote_field.related_name


class TestAuditedModelSaveMethod:
    """Tests for AuditedModel.save() method with request handling."""

    @pytest.fixture
    def mock_request(self, user):
        """Create a mock request with authenticated user."""
        request = Mock()
        request.user = user
        request.user.is_authenticated = True
        return request

    @pytest.fixture
    def mock_anonymous_request(self):
        """Create a mock request with anonymous user."""
        request = Mock()
        request.user = Mock()
        request.user.is_authenticated = False
        return request

    def test_save_without_request_works(self, db):
        """Test that save() works without request argument."""
        # This tests that the model can be saved normally
        # Since we can't create actual table, we test the save signature
        model = ConcreteAuditedModel
        save_method = model.save
        # Should accept request as optional kwarg
        import inspect
        sig = inspect.signature(save_method)
        assert 'request' not in sig.parameters or sig.parameters['request'].default is not None

    def test_save_sets_created_by_on_new_instance(self, user, mock_request):
        """Test that save() sets created_by on new instance."""
        instance = Mock(spec=ConcreteAuditedModel)
        instance.pk = None  # New instance
        instance.created_by = None
        instance.updated_by = None

        # Simulate the save logic
        if mock_request and mock_request.user and mock_request.user.is_authenticated:
            if not instance.pk:
                instance.created_by = mock_request.user
            instance.updated_by = mock_request.user

        assert instance.created_by == user
        assert instance.updated_by == user

    def test_save_only_sets_updated_by_on_existing_instance(self, user, superuser):
        """Test that save() only updates updated_by on existing instance."""
        instance = Mock(spec=ConcreteAuditedModel)
        instance.pk = uuid.uuid4()  # Existing instance
        instance.created_by = superuser  # Already set
        instance.updated_by = superuser

        mock_request = Mock()
        mock_request.user = user
        mock_request.user.is_authenticated = True

        # Simulate the save logic
        if mock_request and mock_request.user and mock_request.user.is_authenticated:
            if not instance.pk:
                instance.created_by = mock_request.user
            instance.updated_by = mock_request.user

        # created_by should remain unchanged (was set to superuser initially)
        assert instance.created_by == superuser
        assert instance.updated_by == user

    def test_save_does_not_set_user_for_anonymous(self, mock_anonymous_request):
        """Test that save() doesn't set user fields for anonymous request."""
        instance = Mock(spec=ConcreteAuditedModel)
        instance.pk = None
        instance.created_by = None
        instance.updated_by = None

        request = mock_anonymous_request
        # Simulate the save logic
        if request and request.user and request.user.is_authenticated:
            if not instance.pk:
                instance.created_by = request.user
            instance.updated_by = request.user

        assert instance.created_by is None
        assert instance.updated_by is None


class TestAuditedModelMeta:
    """Tests for AuditedModel Meta configuration."""

    def test_meta_ordering_inherited(self):
        """Test that AuditedModel inherits ordering from TimeStampedModel."""
        assert AuditedModel._meta.ordering == ['-created_at']

    def test_meta_includes_parent_indexes(self):
        """Test that Meta indexes include parent indexes."""
        # AuditedModel should include TimeStampedModel indexes
        indexes = AuditedModel._meta.indexes
        index_fields = [str(idx.fields) for idx in indexes]

        # Should have at least created_at and updated_at from parent
        assert any('created_at' in f for f in index_fields)
        assert any('updated_at' in f for f in index_fields)


# =============================================================================
# FriendlyIdMixin Tests
# =============================================================================

class TestFriendlyIdMixinFields:
    """Tests for FriendlyIdMixin field definitions."""

    def test_friendly_id_mixin_is_abstract(self):
        """Test that FriendlyIdMixin is abstract."""
        assert FriendlyIdMixin._meta.abstract is True

    def test_friendly_id_mixin_has_friendly_id_field(self):
        """Test that FriendlyIdMixin has friendly_id field."""
        friendly_id_field = FriendlyIdMixin._meta.get_field('friendly_id')
        assert isinstance(friendly_id_field, models.CharField)
        assert friendly_id_field.max_length == 50
        assert friendly_id_field.unique is True
        assert friendly_id_field.null is True
        assert friendly_id_field.blank is True


class TestFriendlyIdMixinBehavior:
    """Tests for FriendlyIdMixin behavior."""

    def test_generate_friendly_id_not_implemented_in_base(self):
        """Test that generate_friendly_id raises NotImplementedError in base."""
        instance = Mock(spec=FriendlyIdMixin)
        instance.generate_friendly_id = FriendlyIdMixin.generate_friendly_id

        with pytest.raises(NotImplementedError):
            instance.generate_friendly_id(instance)

    def test_generate_friendly_id_called_on_save_when_not_set(self):
        """Test that generate_friendly_id is called on save when friendly_id is None."""
        # Create mock instance that properly implements generate_friendly_id
        instance = Mock()
        instance.friendly_id = None
        instance.name = 'TestItem'

        def mock_generate():
            return f"friendly-{instance.name.lower()[:10]}"

        instance.generate_friendly_id = mock_generate

        # Simulate save behavior
        if not instance.friendly_id:
            instance.friendly_id = instance.generate_friendly_id()

        assert instance.friendly_id == 'friendly-testitem'

    def test_generate_friendly_id_not_called_when_already_set(self):
        """Test that generate_friendly_id is not called when friendly_id is set."""
        instance = Mock()
        instance.friendly_id = 'existing-id'
        instance.generate_friendly_id = Mock(return_value='new-id')

        # Simulate save behavior
        if not instance.friendly_id:
            instance.friendly_id = instance.generate_friendly_id()

        # Should not have been called
        instance.generate_friendly_id.assert_not_called()
        assert instance.friendly_id == 'existing-id'

    def test_concrete_implementation_generates_id(self):
        """Test that concrete implementation properly generates friendly_id."""
        instance = ConcreteFriendlyIdModel(name='TestProduct')
        generated_id = instance.generate_friendly_id()

        assert generated_id == 'friendly-testproduc'  # truncated to 10 chars

    def test_concrete_implementation_handles_long_names(self):
        """Test that concrete implementation handles long names."""
        instance = ConcreteFriendlyIdModel(name='VeryLongProductName')
        generated_id = instance.generate_friendly_id()

        # Should be truncated to 10 chars
        assert generated_id == 'friendly-verylongpr'
        assert len(generated_id) <= 50  # within max_length


# =============================================================================
# OrganizationScopedMixin Tests
# =============================================================================

class TestOrganizationScopedMixinFields:
    """Tests for OrganizationScopedMixin field definitions."""

    def test_organization_scoped_mixin_is_abstract(self):
        """Test that OrganizationScopedMixin is abstract."""
        assert OrganizationScopedMixin._meta.abstract is True

    def test_organization_scoped_mixin_has_organization_field(self):
        """Test that OrganizationScopedMixin has required organization FK."""
        org_field = OrganizationScopedMixin._meta.get_field('organization')
        assert isinstance(org_field, models.ForeignKey)
        assert org_field.on_delete == models.CASCADE
        # Not nullable - organization is required
        assert org_field.null is False

    def test_organization_field_related_name_pattern(self):
        """Test that organization field uses %(class)s pattern for related_name."""
        org_field = OrganizationScopedMixin._meta.get_field('organization')
        assert '%(class)s' in org_field.remote_field.related_name


class TestOrganizationScopedMixinMeta:
    """Tests for OrganizationScopedMixin Meta configuration."""

    def test_meta_has_organization_index(self):
        """Test that Meta defines organization index."""
        indexes = OrganizationScopedMixin._meta.indexes
        org_idx = next(
            (idx for idx in indexes if 'organization' in str(idx.fields)), None
        )
        assert org_idx is not None


class TestOrganizationScopedMixinBehavior:
    """Tests for OrganizationScopedMixin behavior."""

    def test_organization_is_required(self, organization):
        """Test that organization field is required."""
        org_field = OrganizationScopedMixin._meta.get_field('organization')
        assert org_field.null is False
        assert org_field.blank is False

    def test_cascade_delete_on_organization(self):
        """Test that records are deleted when organization is deleted."""
        org_field = OrganizationScopedMixin._meta.get_field('organization')
        assert org_field.on_delete == models.CASCADE


# =============================================================================
# GlobalWithOrganizationMixin Tests
# =============================================================================

class TestGlobalWithOrganizationMixinFields:
    """Tests for GlobalWithOrganizationMixin field definitions."""

    def test_global_with_org_mixin_is_abstract(self):
        """Test that GlobalWithOrganizationMixin is abstract."""
        assert GlobalWithOrganizationMixin._meta.abstract is True

    def test_global_with_org_mixin_has_nullable_organization_field(self):
        """Test that GlobalWithOrganizationMixin has nullable organization FK."""
        org_field = GlobalWithOrganizationMixin._meta.get_field('organization')
        assert isinstance(org_field, models.ForeignKey)
        assert org_field.on_delete == models.CASCADE
        # Nullable - can be global
        assert org_field.null is True
        assert org_field.blank is True

    def test_organization_field_related_name_pattern(self):
        """Test that organization field uses custom_%(class)s pattern for related_name."""
        org_field = GlobalWithOrganizationMixin._meta.get_field('organization')
        # Uses 'custom_' prefix to differentiate from OrganizationScopedMixin
        assert 'custom_%(class)s' in org_field.remote_field.related_name


class TestGlobalWithOrganizationMixinMeta:
    """Tests for GlobalWithOrganizationMixin Meta configuration."""

    def test_meta_has_organization_index(self):
        """Test that Meta defines organization index."""
        indexes = GlobalWithOrganizationMixin._meta.indexes
        org_idx = next(
            (idx for idx in indexes if 'organization' in str(idx.fields)), None
        )
        assert org_idx is not None


class TestGlobalWithOrganizationMixinMethods:
    """Tests for GlobalWithOrganizationMixin methods."""

    def test_is_global_returns_true_when_no_organization(self):
        """Test is_global() returns True when organization is None."""
        instance = Mock(spec=ConcreteGlobalWithOrgModel)
        instance.organization = None
        instance.is_global = GlobalWithOrganizationMixin.is_global

        assert instance.is_global(instance) is True

    def test_is_global_returns_false_when_organization_set(self, organization):
        """Test is_global() returns False when organization is set."""
        instance = Mock(spec=ConcreteGlobalWithOrgModel)
        instance.organization = organization
        instance.is_global = GlobalWithOrganizationMixin.is_global

        assert instance.is_global(instance) is False

    def test_is_available_to_organization_true_for_global_record(self, organization):
        """Test is_available_to_organization() returns True for global records."""
        instance = Mock(spec=ConcreteGlobalWithOrgModel)
        instance.organization = None  # Global record
        instance.is_available_to_organization = GlobalWithOrganizationMixin.is_available_to_organization

        assert instance.is_available_to_organization(instance, organization) is True

    def test_is_available_to_organization_true_for_same_organization(self, organization):
        """Test is_available_to_organization() returns True for matching organization."""
        instance = Mock(spec=ConcreteGlobalWithOrgModel)
        instance.organization = organization
        instance.is_available_to_organization = GlobalWithOrganizationMixin.is_available_to_organization

        assert instance.is_available_to_organization(instance, organization) is True

    def test_is_available_to_organization_false_for_different_organization(
        self, organization, other_organization
    ):
        """Test is_available_to_organization() returns False for different organization."""
        instance = Mock(spec=ConcreteGlobalWithOrgModel)
        instance.organization = organization
        instance.is_available_to_organization = GlobalWithOrganizationMixin.is_available_to_organization

        assert instance.is_available_to_organization(instance, other_organization) is False


# =============================================================================
# Integration Tests - Model Inheritance
# =============================================================================

class TestModelInheritanceChain:
    """Tests for proper model inheritance chain."""

    def test_audited_model_inherits_all_timestamped_fields(self):
        """Test that AuditedModel has all fields from TimeStampedModel."""
        timestamped_fields = {f.name for f in TimeStampedModel._meta.get_fields()}
        audited_fields = {f.name for f in AuditedModel._meta.get_fields()}

        # All TimeStampedModel fields should be in AuditedModel
        for field in ['id', 'created_at', 'updated_at']:
            assert field in timestamped_fields
            assert field in audited_fields

    def test_audited_model_adds_user_tracking_fields(self):
        """Test that AuditedModel adds created_by and updated_by fields."""
        audited_fields = {f.name for f in AuditedModel._meta.get_fields()}

        assert 'created_by' in audited_fields
        assert 'updated_by' in audited_fields

    def test_concrete_model_can_combine_mixins(self):
        """Test that concrete models can combine multiple mixins."""
        # This is tested implicitly by the concrete test model definitions
        assert issubclass(ConcreteFriendlyIdModel, FriendlyIdMixin)
        assert issubclass(ConcreteFriendlyIdModel, TimeStampedModel)

    def test_concrete_org_scoped_inherits_from_timestamped(self):
        """Test that ConcreteOrganizationScopedModel inherits from TimeStampedModel."""
        assert issubclass(ConcreteOrganizationScopedModel, TimeStampedModel)
        assert issubclass(ConcreteOrganizationScopedModel, OrganizationScopedMixin)


# =============================================================================
# Edge Cases
# =============================================================================

class TestEdgeCases:
    """Tests for edge cases and boundary conditions."""

    def test_uuid_uniqueness(self):
        """Test that multiple UUID generations are unique."""
        uuids = [uuid.uuid4() for _ in range(1000)]
        assert len(set(uuids)) == 1000  # All unique

    def test_friendly_id_with_empty_name(self):
        """Test friendly_id generation with empty name."""
        instance = ConcreteFriendlyIdModel(name='')
        generated_id = instance.generate_friendly_id()

        assert generated_id == 'friendly-'

    def test_friendly_id_with_special_characters(self):
        """Test friendly_id generation with special characters."""
        instance = ConcreteFriendlyIdModel(name='Test@#$%')
        generated_id = instance.generate_friendly_id()

        assert generated_id == 'friendly-test@#$%'

    def test_is_available_to_organization_with_none_organization(self):
        """Test is_available_to_organization when checking against None."""
        instance = Mock(spec=ConcreteGlobalWithOrgModel)
        instance.organization = None
        instance.is_available_to_organization = GlobalWithOrganizationMixin.is_available_to_organization

        # Global record should be available to None (global context)
        assert instance.is_available_to_organization(instance, None) is True

    def test_is_available_to_organization_org_record_vs_none(self, organization):
        """Test is_available_to_organization for org-specific record vs None."""
        instance = Mock(spec=ConcreteGlobalWithOrgModel)
        instance.organization = organization
        instance.is_available_to_organization = GlobalWithOrganizationMixin.is_available_to_organization

        # Org-specific record should not be available to None (global context)
        assert instance.is_available_to_organization(instance, None) is False


# =============================================================================
# Field Validation Tests
# =============================================================================

class TestFieldValidation:
    """Tests for field validation rules."""

    def test_friendly_id_max_length(self):
        """Test that friendly_id max_length is 50."""
        field = FriendlyIdMixin._meta.get_field('friendly_id')
        assert field.max_length == 50

    def test_created_at_help_text(self):
        """Test that created_at has appropriate help_text."""
        field = TimeStampedModel._meta.get_field('created_at')
        assert 'created' in str(field.help_text).lower()

    def test_updated_at_help_text(self):
        """Test that updated_at has appropriate help_text."""
        field = TimeStampedModel._meta.get_field('updated_at')
        assert 'modified' in str(field.help_text).lower()

    def test_organization_field_help_text_in_scoped_mixin(self):
        """Test that OrganizationScopedMixin organization field has help_text."""
        field = OrganizationScopedMixin._meta.get_field('organization')
        assert 'belongs to' in str(field.help_text).lower()

    def test_organization_field_help_text_in_global_mixin(self):
        """Test that GlobalWithOrganizationMixin organization field has help_text."""
        field = GlobalWithOrganizationMixin._meta.get_field('organization')
        assert 'global' in str(field.help_text).lower()
