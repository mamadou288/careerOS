from ..common import get_email_layout, TARGET_COMPANY
from ..translations import format_translation, DEFAULT_LANGUAGE


def get_password_reset_email_content(user_name, reset_url, language=DEFAULT_LANGUAGE):
    """Get password reset email content."""

    subject = format_translation(
        language, 'password_reset', 'subject', company_name=TARGET_COMPANY)
    title = format_translation(language, 'password_reset', 'title')
    greeting = format_translation(
        language, 'password_reset', 'greeting', user_name=user_name)
    body = format_translation(language, 'password_reset', 'body')
    button_text = format_translation(language, 'password_reset', 'button')
    link_text = format_translation(language, 'password_reset', 'link_text')
    expiry = format_translation(language, 'password_reset', 'expiry')
    footer = format_translation(language, 'password_reset', 'footer')

    button_style = (
        'display: inline-block; '
        'padding: 10px 20px; '
        'background-color: #007bff; '
        'color: white !important; '
        'text-decoration: none; '
        'border-radius: 5px'
    )

    content = {
        'html': f"""
            <h1>{title}</h1>
            <p>{greeting}</p>
            <p>{body}</p>
            <p>
                <a href="{reset_url}" style="{button_style}">
                    {button_text}
                </a>
            </p>
            <p>{link_text}</p>
            <p style="word-break: break-all;">{reset_url}</p>
            <p><strong>{expiry}</strong></p>
            <p>{footer}</p>
        """,
        'text': f"""{title} - {TARGET_COMPANY}

{greeting}

{body}

{reset_url}

{expiry}

{footer}"""
    }

    # Get complete layout with footer
    layout = get_email_layout(content, language)

    return {
        'subject': subject,
        'html_content': layout['html'],
        'text_content': layout['text']
    }
