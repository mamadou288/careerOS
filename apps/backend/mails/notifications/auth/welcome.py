from ..common import get_email_layout, TARGET_COMPANY
from ..translations import format_translation, DEFAULT_LANGUAGE
import logging

logger = logging.getLogger(__name__)


def get_welcome_email_content(user_name, user_email, language=DEFAULT_LANGUAGE):
    """Get welcome email content."""

    # Log the welcome email generation
    logger.info(
        f"Generating welcome email content for {user_email} in language {language}")

    subject = format_translation(
        language, 'welcome', 'subject', company_name=TARGET_COMPANY)
    title = format_translation(
        language, 'welcome', 'title', company_name=TARGET_COMPANY)
    greeting = format_translation(
        language, 'welcome', 'greeting', user_name=user_name)
    body = format_translation(
        language, 'welcome', 'body', user_email=user_email)
    body_2 = format_translation(language, 'welcome', 'body_2')
    body_3 = format_translation(language, 'welcome', 'body_3')

    content = {
        'html': f'''
            <h1>{title}</h1>
            <p>{greeting}</p>
            <p>{body}</p>
            <p>{body_2}</p>
            <p>{body_3}</p>
        ''',
        'text': f'''{title}

{greeting}

{body}

{body_2}

{body_3}'''
    }

    # Get complete layout with footer
    layout = get_email_layout(content, language)

    # Log the generated content
    logger.info(
        f"Generated welcome email HTML content (first 100 chars): {content['html'][:100]}")

    return {
        'subject': subject,
        'html_content': layout['html'],
        'text_content': layout['text']
    }
