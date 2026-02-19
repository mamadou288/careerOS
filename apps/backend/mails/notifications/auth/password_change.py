from ..common import get_email_layout, TARGET_COMPANY
from ..translations import format_translation, DEFAULT_LANGUAGE


def get_password_change_email_content(user_name, language=DEFAULT_LANGUAGE):
    """Get password change notification email content."""

    subject = format_translation(
        language, 'password_change', 'subject', company_name=TARGET_COMPANY)
    title = format_translation(language, 'password_change', 'title')
    greeting = format_translation(
        language, 'password_change', 'greeting', user_name=user_name)
    body = format_translation(language, 'password_change', 'body')
    body_2 = format_translation(language, 'password_change', 'body_2')
    body_3 = format_translation(language, 'password_change', 'body_3')
    security_1 = format_translation(language, 'password_change', 'security_1')
    security_2 = format_translation(language, 'password_change', 'security_2')
    security_3 = format_translation(language, 'password_change', 'security_3')

    content = {
        'html': f"""
            <h1>{title}</h1>
            <p>{greeting}</p>
            <p>{body}</p>
            <p>{body_2}</p>
            <p>{body_3}</p>
            <ul>
                <li>{security_1}</li>
                <li>{security_2}</li>
                <li>{security_3}</li>
            </ul>
        """,
        'text': f"""{title}

{greeting}

{body}

{body_2}

{body_3}
- {security_1}
- {security_2}
- {security_3}"""
    }

    # Get complete layout with footer
    layout = get_email_layout(content, language)

    return {
        'subject': subject,
        'html_content': layout['html'],
        'text_content': layout['text']
    }
