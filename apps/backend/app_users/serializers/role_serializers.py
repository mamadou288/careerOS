from rest_framework import serializers
from app_users.models import Role
from app_users.models.role_assignment import UserRoleAssignment
from app_users.models.permission import ResourcePermission


class ResourcePermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResourcePermission
        fields = ['id', 'name', 'codename',
                  'permission_type', 'content_type', 'resource_id']


class RoleSerializer(serializers.ModelSerializer):
    # Note: Permissions are now organization-specific via RolePermission
    # This serializer doesn't include permissions directly
    # Use RolePermission endpoints to get permissions for a role in an organization

    class Meta:
        model = Role
        fields = ['id', 'name', 'code', 'description',
                  'is_active', 'is_system_role', 'parent_role']


class UserRoleAssignmentSerializer(serializers.ModelSerializer):
    role = RoleSerializer(read_only=True)
    organization_name = serializers.CharField(
        source='organization.name', read_only=True)
    organization_code = serializers.CharField(
        source='organization.code', read_only=True)

    class Meta:
        model = UserRoleAssignment
        fields = [
            'id', 'friendly_id', 'role', 'organization', 'organization_name', 'organization_code',
            'is_active', 'start_date', 'end_date', 'assigned_by',
            'created_at', 'updated_at', 'created_by', 'updated_by'
        ]
        read_only_fields = ['id', 'friendly_id', 'created_at',
                            'updated_at', 'created_by', 'updated_by']


class RoleAssignmentSerializer(serializers.Serializer):
    role_id = serializers.UUIDField(required=True)
    organization_id = serializers.UUIDField(required=True)
    start_date = serializers.DateTimeField(required=False)
    end_date = serializers.DateTimeField(required=False, allow_null=True)


class PermissionCheckSerializer(serializers.Serializer):
    permission_codename = serializers.CharField(required=True)
    has_permission = serializers.BooleanField(read_only=True)


class RoleCheckSerializer(serializers.Serializer):
    role_name = serializers.CharField(required=True)
    has_role = serializers.BooleanField(read_only=True)
