import re
import uuid
import warnings
from django.db import models
from django.db.models import Q
from django.utils import timezone
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.validators import EmailValidator
from django.contrib.auth.models import AbstractUser, BaseUserManager, Group, Permission
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes

from app.settings import (
    ACCOUNT_LOCKOUT_MINUTES,
    MAX_LOGIN_ATTEMPTS,
    PASSWORD_EXPIRY_DAYS,
    TOKEN_EXPIRY_HOURS,
    PASSWORD_MIN_LENGTH
)
from auditlog.registry import auditlog


class AppUserManager(BaseUserManager):
    PASSWORD_SPECIAL_CHARS = r'[!@#$%^&*(),.?":{}|<>]'
    PASSWORD_MIN_LENGTH = PASSWORD_MIN_LENGTH

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("The Email field must be set")
        email = self.normalize_email(email)

        # Validate password if provided
        if password:
            self.validate_password(password)

        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)

        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, password, **extra_fields)

    def validate_password(self, password):
        """Validate password complexity."""
        if len(password) < self.PASSWORD_MIN_LENGTH:
            raise ValidationError(
                f"Password must be at least {self.PASSWORD_MIN_LENGTH} characters long")
        if not re.search(r'[A-Z]', password):
            raise ValidationError(
                "Password must contain at least one uppercase letter")
        if not re.search(r'[a-z]', password):
            raise ValidationError(
                "Password must contain at least one lowercase letter")
        if not re.search(r'\d', password):
            raise ValidationError("Password must contain at least one number")
        if not re.search(self.PASSWORD_SPECIAL_CHARS, password):
            raise ValidationError(
                "Password must contain at least one special character")


@auditlog.register(exclude_fields=['password', 'password_reset_token', 'email_verification_token'])
class AppUser(AbstractUser):
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(
        unique=True,
        validators=[EmailValidator()],
        error_messages={
            'unique': 'A user with that email already exists.',
        }
    )
    username = None  # Remove the username field

    # Security fields
    failed_login_attempts = models.IntegerField(default=0)
    last_failed_login = models.DateTimeField(null=True, blank=True)
    account_locked_until = models.DateTimeField(null=True, blank=True)
    password_changed_at = models.DateTimeField(auto_now_add=True)
    last_active = models.DateTimeField(auto_now=True)
    force_password_change = models.BooleanField(default=False)
    last_password_reset = models.DateTimeField(null=True, blank=True)
    password_reset_token = models.UUIDField(null=True, blank=True)
    password_reset_token_created = models.DateTimeField(null=True, blank=True)

    # Account status
    email_verified = models.BooleanField(default=False)
    email_verification_token = models.UUIDField(null=True, blank=True)
    email_verification_sent_at = models.DateTimeField(null=True, blank=True)

    # Audit fields
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deactivated_at = models.DateTimeField(null=True, blank=True)
    deactivated_by = models.ForeignKey(
        'self',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='deactivated_users'
    )

    objects = AppUserManager()

    groups = models.ManyToManyField(
        Group,
        related_name="appuser_set",
        blank=True,
        help_text="The groups this user belongs to.",
        verbose_name="groups"
    )
    user_permissions = models.ManyToManyField(
        Permission,
        related_name="appuser_permission_set",
        blank=True,
        help_text="Specific permissions for this user.",
        verbose_name="user permissions"
    )

    class Meta:
        verbose_name = 'App User'
        verbose_name_plural = 'App Users'
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['is_active', 'email_verified']),
            models.Index(fields=['last_active']),
        ]

    def __str__(self):
        return self.email

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def record_failed_login(self):
        self.failed_login_attempts += 1
        self.last_failed_login = timezone.now()

        # Lock account after MAX_LOGIN_ATTEMPTS
        if self.failed_login_attempts >= MAX_LOGIN_ATTEMPTS:
            self.account_locked_until = timezone.now() + timezone.timedelta(
                minutes=ACCOUNT_LOCKOUT_MINUTES
            )

        self.save(update_fields=['failed_login_attempts',
                  'last_failed_login', 'account_locked_until'])

    def reset_failed_login_attempts(self):
        self.failed_login_attempts = 0
        self.last_failed_login = None
        self.account_locked_until = None
        self.save(update_fields=['failed_login_attempts',
                  'last_failed_login', 'account_locked_until'])

    def is_account_locked(self):
        """Check if the user account is currently locked."""
        return (
            self.account_locked_until is not None and
            self.account_locked_until > timezone.now()
        )

    def set_password(self, raw_password):
        if raw_password:
            self.__class__.objects.validate_password(raw_password)
        super().set_password(raw_password)
        self.password_changed_at = timezone.now()
        self.force_password_change = False

    def generate_password_reset_token(self):
        """Generate a password reset token."""
        self.password_reset_token = uuid.uuid4()
        self.password_reset_token_created = timezone.now()
        self.save(update_fields=['password_reset_token',
                  'password_reset_token_created'])
        return self.password_reset_token

    def generate_email_verification_token(self):
        """
        Generate a UUID-based email verification token.
        Returns the token UUID.
        """
        self.email_verification_token = uuid.uuid4()
        self.email_verification_sent_at = timezone.now()
        self.save(update_fields=[
                  'email_verification_token', 'email_verification_sent_at'])
        return self.email_verification_token

    def generate_verification_token(self):
        """
        Generate a secure token for email verification using Django's token generator.
        Returns a tuple of (uid, token) for email verification.
        """
        token = default_token_generator.make_token(self)
        uid = urlsafe_base64_encode(force_bytes(self.pk))
        return uid, token

    def verify_email(self, token):
        """
        Verify the user's email using the provided token.
        """
        try:
            is_valid = default_token_generator.check_token(self, token)
            if is_valid:
                self.email_verified = True
                self.save(update_fields=['email_verified'])
            return is_valid
        except Exception:
            return False

    def deactivate(self, deactivated_by=None):
        """Safely deactivate the user account."""
        self.is_active = False
        self.deactivated_at = timezone.now()
        self.deactivated_by = deactivated_by
        self.save(update_fields=['is_active',
                  'deactivated_at', 'deactivated_by'])

    def reactivate(self):
        """Reactivate the user account."""
        self.is_active = True
        self.deactivated_at = None
        self.deactivated_by = None
        self.failed_login_attempts = 0
        self.account_locked_until = None
        self.save(update_fields=[
            'is_active', 'deactivated_at', 'deactivated_by',
            'failed_login_attempts', 'account_locked_until'
        ])

    def update_last_active(self):
        """Update the last active timestamp."""
        self.last_active = timezone.now()
        self.save(update_fields=['last_active'])

    def requires_password_change(self):
        """Check if user needs to change their password."""
        if self.force_password_change:
            return True

        if not self.password_changed_at:
            return False

        days_since_change = (timezone.now() - self.password_changed_at).days
        return days_since_change >= PASSWORD_EXPIRY_DAYS

    def get_full_name(self):
        """Get user's full name, delegating to profile if it exists."""
        try:
            profile = getattr(self, 'profile', None)
            if profile:
                if profile.first_name and profile.last_name:
                    return f"{profile.first_name} {profile.last_name}"
                elif profile.first_name:
                    return profile.first_name
        except Exception:
            pass
        return self.email

    @classmethod
    def normalize_email_address(cls, email):
        """Normalize email address by lowercasing and stripping whitespace."""
        return email.lower().strip() if email else None

    @classmethod
    def validate_reset_email(cls, email):
        """Validate email for password reset."""
        try:
            user = cls.objects.get(email=cls.normalize_email_address(email))
            if not user.is_active:
                raise ValidationError('This account is inactive.')
            return user
        except cls.DoesNotExist:
            # Don't reveal whether a user exists
            return None

    def is_token_expired(self, token_created_at):
        """Check if a token has expired."""
        if not token_created_at:
            return True
        expiry_time = token_created_at + \
            timezone.timedelta(hours=TOKEN_EXPIRY_HOURS)
        return timezone.now() > expiry_time

    def validate_password_reset_token(self, token):
        """Validate password reset token."""
        if not self.password_reset_token or str(self.password_reset_token) != str(token):
            raise ValidationError('Invalid reset token.')
        if self.is_token_expired(self.password_reset_token_created):
            raise ValidationError('Reset token has expired.')

    def get_active_roles(self, organization=None):
        """
        Get all active roles for the user, optionally filtered by organization.

        This method considers:
        - Active role assignments (is_active=True)
        - Current time is within start_date and end_date range
        - Role itself is active (is_active=True)
        - Optionally filters by organization

        Args:
            organization: Optional organization instance to filter by
        Returns:
            QuerySet: A queryset of active Role objects
        """
        # Import here to avoid circular imports
        from app_users.models.role import Role

        cache_key = f"user_roles_{self.id}"
        if organization:
            cache_key = f"{cache_key}_{organization.id}"

        cached_roles = cache.get(cache_key)
        if cached_roles is not None:
            return Role.objects.filter(id__in=cached_roles, is_active=True)

        # Build query
        now = timezone.now()
        query = Role.objects.filter(
            user_assignments__user=self,
            user_assignments__is_active=True,
            user_assignments__start_date__lte=now,
            is_active=True
        ).exclude(
            user_assignments__end_date__isnull=False,
            user_assignments__end_date__lte=now
        )

        # Filter by organization if provided
        if organization:
            query = query.filter(user_assignments__organization=organization)

        active_roles = query.distinct()

        # Cache the results
        cache.set(
            cache_key,
            list(active_roles.values_list('id', flat=True)),
            timeout=300
        )

        return active_roles

    def has_role(self, role_name, organization=None):
        """
        Check if the user has a specific role, optionally in an organization.
        Args:
            role_name: The name or code of the role to check
            organization: Optional organization instance
        Returns:
            bool: True if the user has the role, False otherwise
        """
        roles = self.get_active_roles(organization=organization)
        return roles.filter(Q(name=role_name) | Q(code=role_name)).exists()

    def has_permission(self, permission_codename, organization=None):
        """
        Check if the user has a specific permission through any of their roles.
        Uses the resource-based permission system.

        Args:
            permission_codename: The codename of the permission to check (e.g., 'view_files')
            organization: Organization instance (required for resource permissions)
        Returns:
            bool: True if the user has the permission, False otherwise
        Raises:
            ValueError: If organization is not provided (required for multi-tenant permissions)
        """
        # Superusers have all permissions
        if self.is_superuser:
            return True

        # For resource-based permissions, organization is required
        if not organization:
            raise ValueError(
                "Organization is required for permission checks in multi-tenant system. "
                "Please provide an organization parameter."
            )

        # Import here to avoid circular imports
        from app_users.utils.permissions import check_user_permission
        from app_users.models.permission import ResourcePermission

        # Parse permission codename (format: permission_type_resource_plural)
        # e.g., 'view_files' -> permission_type='view', resource='files'
        parts = permission_codename.split('_', 1)
        if len(parts) != 2:
            return False

        permission_type, resource_plural = parts

        # Find the ResourcePermission
        try:
            resource_permission = ResourcePermission.objects.get(
                codename=permission_codename,
                permission_type=permission_type
            )
        except ResourcePermission.DoesNotExist:
            return False
        except ResourcePermission.MultipleObjectsReturned:
            # If multiple found, use the first one (shouldn't happen due to unique constraint)
            resource_permission = ResourcePermission.objects.filter(
                codename=permission_codename,
                permission_type=permission_type
            ).first()

        if not resource_permission:
            return False

        # Check permission using the utility function
        return check_user_permission(
            user=self,
            organization=organization,
            permission_type=permission_type,
            resource_type=resource_permission.content_type.model_class(),
            resource_id=None
        )

    def assign_role(self, role, organization, assigned_by=None, start_date=None, end_date=None):
        """
        Assign a role to the user in an organization.

        Args:
            role: The Role object or role name/code to assign
            organization: The organization instance (required)
            assigned_by: The user who created this assignment
            start_date: When the role assignment starts (defaults to now)
            end_date: When the role assignment ends (optional)
        Returns:
            UserRoleAssignment: The created UserRoleAssignment object
        Raises:
            ValueError: If organization is not provided or role doesn't exist
        """
        # Validate organization is provided
        if not organization:
            raise ValueError(
                "Organization is required for role assignment in multi-tenant system.")

        # Import here to avoid circular imports
        from app_users.models.role import Role
        from app_users.models.role_assignment import UserRoleAssignment

        # Get the role object if a string was provided
        if isinstance(role, str):
            try:
                role = Role.objects.get(Q(name=role) | Q(code=role))
            except Role.DoesNotExist:
                raise ValueError(f"Role '{role}' does not exist")

        # Validate role is active
        if not role.is_active:
            raise ValueError(f"Cannot assign inactive role '{role.name}'")

        # Set default start date
        if start_date is None:
            start_date = timezone.now()

        # Validate dates
        if end_date and end_date <= start_date:
            raise ValueError("End date must be after start date")

        # Create the user role assignment
        user_role_assignment, created = UserRoleAssignment.objects.get_or_create(
            user=self,
            role=role,
            organization=organization,
            defaults={
                'assigned_by': assigned_by,
                'start_date': start_date,
                'end_date': end_date,
                'is_active': True,
            }
        )

        if not created:
            # Update existing assignment
            user_role_assignment.is_active = True
            user_role_assignment.assigned_by = assigned_by
            user_role_assignment.start_date = start_date
            user_role_assignment.end_date = end_date
            user_role_assignment.save()

        # Clear the cache
        cache.delete(f'user_roles_{self.id}')
        cache.delete(f'user_roles_{self.id}_{organization.id}')
        cache.delete(f'organization_access:{self.id}:{organization.id}')

        return user_role_assignment

    def remove_role(self, role, organization=None):
        """
        Remove a role from the user, optionally in an organization.

        WARNING: If organization is None, this will remove the role from ALL organizations.
        It's recommended to always provide an organization parameter.

        Args:
            role: The Role object or role name/code to remove
            organization: Optional organization instance (recommended to always provide)
        """
        # Import here to avoid circular imports
        from app_users.models.role import Role
        from app_users.models.role_assignment import UserRoleAssignment

        # Get the role object if a string was provided
        if isinstance(role, str):
            try:
                role = Role.objects.get(Q(name=role) | Q(code=role))
            except Role.DoesNotExist:
                raise ValueError(f"Role '{role}' does not exist")

        # Deactivate role assignments
        assignments = UserRoleAssignment.objects.filter(
            user=self,
            role=role,
            is_active=True
        )

        if organization:
            assignments = assignments.filter(organization=organization)
        else:
            # Warn if organization is not provided (but allow for backward compatibility)
            warnings.warn(
                "remove_role called without organization parameter. "
                "This will remove the role from ALL organizations. "
                "Consider providing an organization parameter.",
                UserWarning
            )

        # Get organization IDs before updating for cache clearing
        organization_ids = list(assignments.values_list(
            'organization_id', flat=True).distinct())

        assignments.update(
            is_active=False,
            end_date=timezone.now()
        )

        # Clear the cache for all affected organizations
        cache.delete(f'user_roles_{self.id}')
        for org_id in organization_ids:
            cache.delete(f'user_roles_{self.id}_{org_id}')
            cache.delete(f'organization_access:{self.id}:{org_id}')

    def get_organizations(self):
        """
        Get all organizations the user has active role assignments in.
        Returns:
            QuerySet: Organizations the user has roles in
        """
        from organizations.models import Organization

        now = timezone.now()
        return Organization.objects.filter(
            user_role_assignments__user=self,
            user_role_assignments__is_active=True,
            user_role_assignments__start_date__lte=now,
            is_active=True
        ).exclude(
            user_role_assignments__end_date__isnull=False,
            user_role_assignments__end_date__lte=now
        ).distinct()


@auditlog.register()
class Profile(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        AppUser, on_delete=models.CASCADE, related_name='profile')

    # Personal Information
    first_name = models.CharField(max_length=50, blank=True, null=True)
    last_name = models.CharField(max_length=50, blank=True, null=True)
    title = models.CharField(max_length=100, blank=True, null=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'

    def __str__(self):
        return f'{self.first_name} {self.last_name}' if self.first_name and self.last_name else self.user.email

    def get_full_name(self):
        """Return the full name of the user."""
        if self.first_name and self.last_name:
            return f'{self.first_name} {self.last_name}'
        return self.user.email

    def get_display_name(self):
        """Return the display name for the user."""
        if self.title and self.last_name:
            return f'{self.title} {self.last_name}'
        return self.get_full_name()

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
