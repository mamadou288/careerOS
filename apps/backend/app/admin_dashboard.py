"""
Custom Admin Dashboard for the Admin Interface.

This module provides a custom dashboard view with key metrics for the admin
interface using django-unfold's dashboard callback system. It displays counts
and recent activity for users, organizations, files, and notifications.
"""
from django.utils import timezone
from datetime import timedelta


def get_dashboard_metrics():
    """
    Retrieve dashboard metrics from the database.

    Returns a dictionary containing:
    - total_users: Total number of users
    - active_users: Number of active users
    - inactive_users: Number of inactive users
    - verified_users: Number of email-verified users
    - total_organizations: Total number of organizations
    - active_organizations: Number of active organizations
    - total_files: Total number of file attachments
    - total_notifications: Total number of notifications
    - unread_notifications: Number of unread notifications
    - total_email_templates: Total number of email templates
    - total_emails_sent: Total number of emails sent
    - recent_users: Users created in the last 7 days
    - recent_organizations: Organizations created in the last 7 days
    """
    # Import models inside function to avoid circular imports
    from app_users.models import AppUser
    from organizations.models import Organization
    from files.models import FileAttachment
    from notifications.models import Notification
    from mails.models import EmailTemplate, EmailLog

    # Time threshold for recent activity
    now = timezone.now()
    last_7_days = now - timedelta(days=7)
    last_30_days = now - timedelta(days=30)

    # User metrics
    total_users = AppUser.objects.count()
    active_users = AppUser.objects.filter(is_active=True).count()
    inactive_users = AppUser.objects.filter(is_active=False).count()
    verified_users = AppUser.objects.filter(email_verified=True).count()
    recent_users = AppUser.objects.filter(created_at__gte=last_7_days).count()

    # Organization metrics
    total_organizations = Organization.objects.count()
    active_organizations = Organization.objects.filter(is_active=True).count()
    inactive_organizations = Organization.objects.filter(is_active=False).count()
    recent_organizations = Organization.objects.filter(
        created_at__gte=last_7_days
    ).count()

    # File metrics
    total_files = FileAttachment.objects.count()
    active_files = FileAttachment.objects.filter(is_active=True).count()
    recent_files = FileAttachment.objects.filter(
        created_at__gte=last_7_days
    ).count()

    # Notification metrics
    total_notifications = Notification.objects.count()
    unread_notifications = Notification.objects.filter(is_read=False).count()
    read_notifications = Notification.objects.filter(is_read=True).count()
    recent_notifications = Notification.objects.filter(
        created_at__gte=last_7_days
    ).count()

    # Email metrics
    total_email_templates = EmailTemplate.objects.count()
    active_email_templates = EmailTemplate.objects.filter(is_active=True).count()
    total_emails_sent = EmailLog.objects.count()
    emails_sent_last_7_days = EmailLog.objects.filter(
        created_at__gte=last_7_days
    ).count()
    emails_sent_last_30_days = EmailLog.objects.filter(
        created_at__gte=last_30_days
    ).count()

    # Get recent activity items
    recent_user_list = list(
        AppUser.objects.filter(created_at__gte=last_7_days)
        .order_by('-created_at')
        .values('id', 'email', 'created_at')[:5]
    )

    recent_org_list = list(
        Organization.objects.filter(created_at__gte=last_7_days)
        .order_by('-created_at')
        .values('id', 'name', 'code', 'created_at')[:5]
    )

    return {
        # User metrics
        'total_users': total_users,
        'active_users': active_users,
        'inactive_users': inactive_users,
        'verified_users': verified_users,
        'recent_users': recent_users,
        'recent_user_list': recent_user_list,

        # Organization metrics
        'total_organizations': total_organizations,
        'active_organizations': active_organizations,
        'inactive_organizations': inactive_organizations,
        'recent_organizations': recent_organizations,
        'recent_org_list': recent_org_list,

        # File metrics
        'total_files': total_files,
        'active_files': active_files,
        'recent_files': recent_files,

        # Notification metrics
        'total_notifications': total_notifications,
        'unread_notifications': unread_notifications,
        'read_notifications': read_notifications,
        'recent_notifications': recent_notifications,

        # Email metrics
        'total_email_templates': total_email_templates,
        'active_email_templates': active_email_templates,
        'total_emails_sent': total_emails_sent,
        'emails_sent_last_7_days': emails_sent_last_7_days,
        'emails_sent_last_30_days': emails_sent_last_30_days,

        # Timestamps
        'generated_at': now,
        'period_start': last_7_days,
    }


def get_kpi_cards():
    """
    Generate KPI card data for the dashboard.

    Returns a list of KPI card dictionaries for display on the admin dashboard.
    Each card contains title, metric value, footer info, and an icon.
    """
    metrics = get_dashboard_metrics()

    return [
        {
            'title': 'Total Users',
            'metric': metrics['total_users'],
            'footer': f"{metrics['active_users']} active, {metrics['verified_users']} verified",
            'icon': 'person',
        },
        {
            'title': 'Organizations',
            'metric': metrics['total_organizations'],
            'footer': f"{metrics['active_organizations']} active",
            'icon': 'business',
        },
        {
            'title': 'Files',
            'metric': metrics['total_files'],
            'footer': f"{metrics['active_files']} active",
            'icon': 'folder',
        },
        {
            'title': 'Notifications',
            'metric': metrics['total_notifications'],
            'footer': f"{metrics['unread_notifications']} unread",
            'icon': 'notifications',
        },
        {
            'title': 'Emails Sent',
            'metric': metrics['total_emails_sent'],
            'footer': f"{metrics['emails_sent_last_7_days']} in last 7 days",
            'icon': 'mail',
        },
        {
            'title': 'Email Templates',
            'metric': metrics['total_email_templates'],
            'footer': f"{metrics['active_email_templates']} active",
            'icon': 'description',
        },
    ]


def get_recent_activity():
    """
    Generate recent activity data for the dashboard.

    Returns a dictionary containing recent users and organizations
    for display in the activity section.
    """
    metrics = get_dashboard_metrics()

    return {
        'recent_users': metrics['recent_user_list'],
        'recent_organizations': metrics['recent_org_list'],
        'period_label': 'Last 7 days',
        'new_users_count': metrics['recent_users'],
        'new_orgs_count': metrics['recent_organizations'],
    }


def dashboard_callback(request, context):
    """
    Callback function for the Unfold admin dashboard.

    This function is called by Unfold to add custom context to the
    admin dashboard. It provides key metrics, KPI cards, and recent
    activity data for display.

    Args:
        request: The HTTP request object
        context: The template context dictionary

    Returns:
        dict: Updated context with dashboard data
    """
    # Get all dashboard data
    metrics = get_dashboard_metrics()
    kpi_cards = get_kpi_cards()
    recent_activity = get_recent_activity()

    # Update context with dashboard information
    context.update({
        'dashboard_metrics': metrics,
        'kpi_cards': kpi_cards,
        'recent_activity': recent_activity,
        'dashboard_title': 'Dashboard Overview',
        'dashboard_subtitle': 'Key metrics and recent activity',
    })

    return context
