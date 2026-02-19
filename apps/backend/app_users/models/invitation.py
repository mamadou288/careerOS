from django.db import models
from django.core.exceptions import ValidationError
from django.core.cache import cache
from django.utils import timezone
import uuid
from app_users.models.role import Role
from core.models import OrganizationScopedMixin, AuditedModel


class Invitation(OrganizationScopedMixin, AuditedModel):
    INVITATION_STATUS = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('expired', 'Expired'),
        ('revoked', 'Revoked')
    ]

    email = models.EmailField()
    status = models.CharField(
        max_length=10, choices=INVITATION_STATUS, default='pending')
    expires_at = models.DateTimeField()
    accepted_at = models.DateTimeField(null=True, blank=True)
    token = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    role = models.ForeignKey(
        Role, on_delete=models.CASCADE, related_name='invitations')
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name = 'Invitation'
        verbose_name_plural = 'Invitations'
        unique_together = [('email', 'organization', 'status')]
        indexes = [
            models.Index(fields=['email', 'status']),
            models.Index(fields=['email', 'organization', 'status']),
            models.Index(fields=['token']),
            models.Index(fields=['expires_at']),
            models.Index(fields=['organization', 'status']),
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.pk and not self.expires_at:
            # Set default expiration to 7 days from creation
            self.expires_at = timezone.now() + timezone.timedelta(days=7)

    def clean(self):
        # Organization is required for invitations
        if not self.organization:
            raise ValidationError("Organization is required for invitations.")

        if self.status == 'pending':
            # Check for existing pending invitations in the same organization
            existing_invitation = Invitation.objects.filter(
                email=self.email,
                organization=self.organization,
                status='pending'
            ).exclude(id=self.id).exists()

            if existing_invitation:
                raise ValidationError(
                    "A pending invitation already exists for this email in this organization.")

            # Check rate limiting for invitations
            cache_key = f'invitation_count:{self.email}:{timezone.now().date()}'
            invitation_count = cache.get(cache_key, 0)

            if invitation_count >= 10:  # Maximum 5 invitations per day per email
                raise ValidationError(
                    "Daily invitation limit reached for this email.")

            cache.set(cache_key, invitation_count + 1, 86400)  # 24 hours

            # Validate expiration
            if self.expires_at and self.expires_at <= timezone.now():
                raise ValidationError(
                    "Invitation expiration date must be in the future.")

            # Validate role assignment
            if not self.role.is_active:
                raise ValidationError(
                    "Cannot assign inactive role to invitation.")

        super().clean()

    def save(self, *args, **kwargs):
        self.full_clean()

        # Check if status changed to accepted
        if self.status == 'accepted' and not self.accepted_at:
            self.accepted_at = timezone.now()

        super().save(*args, **kwargs)

    def is_expired(self):
        """Check if the invitation has expired."""
        return self.expires_at <= timezone.now()

    def is_valid(self):
        """Check if the invitation is still valid."""
        return (
            self.status == 'pending' and
            not self.is_expired() and
            self.role.is_active
        )

    def revoke(self, revoked_by=None):
        """Revoke the invitation."""
        if self.status == 'pending':
            self.status = 'revoked'
            self.metadata['revoked_by'] = str(
                revoked_by.id) if revoked_by else None
            self.metadata['revoked_at'] = timezone.now().isoformat()
            self.save()

    def accept(self, user):
        """Accept the invitation and create necessary role assignments."""
        if not self.is_valid():
            raise ValidationError("Cannot accept invalid invitation.")

        from app_users.models.role_assignment import UserRoleAssignment

        # Assign the role to the user in the organization
        UserRoleAssignment.objects.get_or_create(
            user=user,
            role=self.role,
            organization=self.organization,
            defaults={
                'assigned_by': self.created_by,
                'is_active': True,
            }
        )

        self.status = 'accepted'
        self.accepted_at = timezone.now()
        self.save()

    def reject(self):
        """Reject the invitation."""
        if self.status == 'pending':
            self.status = 'rejected'
            self.save()

    def __str__(self):
        org_name = self.organization.name if self.organization else "Unknown"
        return f"Invitation for {self.email} as {self.role.name} in {org_name}"
