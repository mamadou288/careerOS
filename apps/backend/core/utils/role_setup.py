"""
Utilities for setting up roles and permissions in the multi-tenant system.
"""
from django.contrib.contenttypes.models import ContentType
from django.db import transaction
from app_users.models.role import Role
from app_users.models.permission import ResourcePermission, RolePermission


def get_resource_types():
    """
    Map models to their plural and singular names.
    Returns a dictionary mapping model classes to [plural_name, singular_name].
    """
    from files.models import FileAttachment
    from app_users.models.invitation import Invitation
    from app_users.models.app_user import AppUser
    from organizations.models import Organization
    from notifications.models import Notification

    return {
        FileAttachment: ['file_attachments', 'FileAttachment'],
        Invitation: ['invitations', 'Invitation'],
        AppUser: ['users', 'User'],
        Organization: ['organizations', 'Organization'],
        Notification: ['notifications', 'Notification'],
        # Add more models as needed
    }


def get_roles_config():
    """
    Get system role definitions.
    Returns a list of role configuration dictionaries.
    """
    return [
        {
            'code': 'ADMIN',
            'name': 'Administrator',
            'description': 'Full administrative access to all resources',
            'is_system_role': True,
        },
        {
            'code': 'MANAGER',
            'name': 'Manager',
            'description': 'Management access to most resources',
            'is_system_role': True,
        },
        {
            'code': 'USER',
            'name': 'User',
            'description': 'Standard user with limited access',
            'is_system_role': True,
        },
    ]


def get_role_permissions():
    """
    Get default permissions for each role.
    Returns a dictionary mapping role codes to resource permissions.
    """
    return {
        'ADMIN': {
            'FileAttachment': ['manage'],
            'Invitation': ['manage'],
            'User': ['manage'],
            'Organization': ['manage'],
            'Notification': ['manage'],
        },
        'MANAGER': {
            'FileAttachment': ['view', 'create', 'edit'],
            'Invitation': ['view', 'create'],
            'User': ['view', 'edit'],
            'Organization': ['view'],
            'Notification': ['view', 'create', 'edit'],
        },
        'USER': {
            'FileAttachment': ['view', 'create'],
            'Invitation': ['view'],
            'User': ['view'],
            'Organization': ['view'],
            'Notification': ['view', 'edit'],
        },
    }


def create_resource_permissions(stdout=None):
    """
    Create permissions for all resource types.
    Creates: view, create, edit, delete, manage for each resource.
    """
    resource_types = get_resource_types()
    created_permissions = {}

    with transaction.atomic():
        for model_class, (plural_name, singular_name) in resource_types.items():
            content_type = ContentType.objects.get_for_model(model_class)

            for permission_type in ['view', 'create', 'edit', 'delete', 'manage']:
                codename = f"{permission_type}_{plural_name}"
                name = f"Can {permission_type} {plural_name}"

                permission, created = ResourcePermission.objects.get_or_create(
                    codename=codename,
                    defaults={
                        'name': name,
                        'permission_type': permission_type,
                        'content_type': content_type,
                    }
                )

                if created and stdout:
                    stdout.write(f'  Created permission: {name} ({codename})')

                if model_class not in created_permissions:
                    created_permissions[model_class] = {}
                created_permissions[model_class][permission_type] = permission

    return created_permissions


def create_roles(stdout=None):
    """
    Create or update system roles.
    """
    roles_config = get_roles_config()
    created_roles = {}

    with transaction.atomic():
        for role_data in roles_config:
            role, created = Role.objects.get_or_create(
                code=role_data['code'],
                defaults={
                    'name': role_data['name'],
                    'description': role_data['description'],
                    'is_system_role': role_data['is_system_role'],
                }
            )

            if not created:
                # Update existing role
                role.name = role_data['name']
                role.description = role_data['description']
                role.save()

            created_roles[role_data['code']] = role

            if stdout:
                action = 'Created' if created else 'Updated'
                stdout.write(f'  {action} role: {role.name} ({role.code})')

    return created_roles


def update_organization_permissions(organization, new_permissions=None, stdout=None):
    """
    Assign permissions to roles for an organization.

    Args:
        organization: The organization instance
        new_permissions: Optional dictionary of role_code -> resource -> permissions
        stdout: Optional output stream for logging
    """
    if new_permissions is None:
        new_permissions = get_role_permissions()

    roles = create_roles(stdout=stdout)
    permissions_map = create_resource_permissions(stdout=stdout)

    with transaction.atomic():
        for role_code, resource_perms in new_permissions.items():
            if role_code not in roles:
                if stdout:
                    stdout.write(
                        f'  Warning: Role {role_code} not found, skipping')
                continue

            role = roles[role_code]

            for resource_name, permission_types in resource_perms.items():
                # Find the model class
                resource_types = get_resource_types()
                model_class = None
                for model, (plural, singular) in resource_types.items():
                    if singular == resource_name or plural == resource_name.lower() + 's':
                        model_class = model
                        break

                if not model_class:
                    if stdout:
                        stdout.write(
                            f'  Warning: Resource {resource_name} not found, skipping')
                    continue

                content_type = ContentType.objects.get_for_model(model_class)

                for permission_type in permission_types:
                    if permission_type not in permissions_map.get(model_class, {}):
                        if stdout:
                            stdout.write(
                                f'  Warning: Permission {permission_type} for {resource_name} not found')
                        continue

                    permission = permissions_map[model_class][permission_type]

                    # Create or update RolePermission
                    role_permission, created = RolePermission.objects.get_or_create(
                        role=role,
                        permission=permission,
                        organization=organization,
                        defaults={
                            'is_active': True,
                        }
                    )

                    if not created and not role_permission.is_active:
                        role_permission.is_active = True
                        role_permission.save()

                    if stdout and created:
                        stdout.write(
                            f'  Assigned {permission_type} {resource_name} to {role.name} '
                            f'in {organization.name}'
                        )
