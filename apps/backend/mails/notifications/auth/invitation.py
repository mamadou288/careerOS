from ..common import TARGET_COMPANY, SENDER_COMPANY, get_email_layout
from ..translations import format_translation, DEFAULT_LANGUAGE


def get_invitation_email_content(invitation, user_name, invitation_url, language=DEFAULT_LANGUAGE):
    """
    Generate the content for an invitation email.

    Args:
        invitation: The invitation object
        user_name: Name of the user being invited
        invitation_url: URL for accepting the invitation
        language: Language code ('EN' or 'FR')

    Returns:
        dict: A dictionary containing the email subject, HTML content, and plain text content
    """

    # Get organization language if available
    if hasattr(invitation, 'organization') and invitation.organization:
        language = invitation.organization.language or language

    subject = format_translation(
        language, 'invitation', 'subject', company_name=TARGET_COMPANY)
    title = format_translation(
        language, 'invitation', 'title', company_name=TARGET_COMPANY)
    greeting_text = format_translation(
        language, 'invitation', 'greeting', user_name=' ' + user_name if user_name else '')
    body = format_translation(language, 'invitation', 'body',
                              company_name=TARGET_COMPANY, role_name=invitation.role.name)
    body_2 = format_translation(language, 'invitation', 'body_2')
    button_text = format_translation(language, 'invitation', 'button')
    expiry = format_translation(language, 'invitation', 'expiry',
                                expiration_date=invitation.expires_at.strftime('%B %d, %Y'))
    footer = format_translation(language, 'invitation', 'footer')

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
    
    <p>{body_2}</p>
    
    <p>
        <a href="{invitation_url}" style="{button_style}">
            {button_text}
        </a>
    </p>
    
    <p>{expiry}</p>
    
    <p>{footer}</p>
    """

    # Plain text content
    text_content = f"""{greeting_text}

{body}

{body_2}

{invitation_url}

{expiry}

{footer}
    """

    # Get the complete email layout with content and footer
    email_content = get_email_layout({
        'html': html_content,
        'text': text_content
    }, language)

    return {
        'subject': subject,
        'html_content': email_content['html'],
        'text_content': email_content['text']
    }
