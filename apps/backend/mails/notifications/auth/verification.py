from ..common import TARGET_COMPANY, SENDER_COMPANY, get_email_layout
from ..translations import format_translation, DEFAULT_LANGUAGE
import logging

logger = logging.getLogger(__name__)


def get_verification_email_content(user_name, user_email, verification_url, language=DEFAULT_LANGUAGE):
    """
    Generate the content for an email verification email.

    Args:
        user_name: Name of the user
        user_email: Email of the user
        verification_url: URL for verifying the email
        language: Language code ('EN' or 'FR')

    Returns:
        dict: A dictionary containing the email subject, HTML content, and plain text content
    """

    # Log the verification URL for debugging
    logger.info(
        f"Generating verification email for {user_email} with URL: {verification_url} in language {language}")

    subject = format_translation(
        language, 'verification', 'subject', company_name=TARGET_COMPANY)
    title = format_translation(language, 'verification', 'title')
    greeting_text = format_translation(
        language, 'verification', 'greeting', user_name=' ' + user_name if user_name else '')
    body = format_translation(language, 'verification',
                              'body', company_name=TARGET_COMPANY)
    button_text = format_translation(language, 'verification', 'button')
    link_text = format_translation(language, 'verification', 'link_text')
    expiry = format_translation(language, 'verification', 'expiry')
    footer = format_translation(
        language, 'verification', 'footer', company_name=TARGET_COMPANY)

    # Define the button style for the HTML email
    button_style = """
        display: inline-block;
        background-color: #007bff;
        color: white;
        font-weight: bold;
        text-decoration: none;
        padding: 10px 20px;
        border-radius: 5px;
        margin: 20px 0;
    """

    # HTML content
    html_content = f"""
    <h2>{title}</h2>
    
    <p>{greeting_text}</p>
    
    <p>{body}</p>
    
    <p>
        <a href="{verification_url}" style="{button_style}">
            {button_text}
        </a>
    </p>
    
    <p>{link_text}</p>
    <p style="word-break: break-all">{verification_url}</p>
    
    <p>{expiry}</p>
    
    <p>{footer}</p>
    """

    # Plain text content
    text_content = f"""{greeting_text}

{body}

{verification_url}

{expiry}

{footer}
    """

    # Log the generated content for debugging
    logger.info(
        f"Generated verification email HTML content (first 100 chars): {html_content[:100]}")
    logger.info(
        f"Verification URL in HTML content: {'Yes' if verification_url in html_content else 'No'}")

    # Get the complete email layout with content and footer
    email_content = get_email_layout({
        'html': html_content,
        'text': text_content
    }, language)

    # Log the final content for debugging
    logger.info(
        f"Final verification email HTML content (first 100 chars): {email_content['html'][:100]}")
    logger.info(
        f"Verification URL in final HTML content: {'Yes' if verification_url in email_content['html'] else 'No'}")

    return {
        'subject': subject,
        'html_content': email_content['html'],
        'text_content': email_content['text']
    }
