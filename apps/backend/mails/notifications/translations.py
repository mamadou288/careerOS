"""
Email translations for different languages.
Supports EN (English) and FR (French).
"""
from django.conf import settings
DEFAULT_LANGUAGE = getattr(settings, 'DEFAULT_ORGANIZATION_LANGUAGE', 'FR')

EMAIL_TRANSLATIONS = {
    'EN': {
        'welcome': {
            'subject': 'Welcome to {company_name}',
            'title': 'Welcome to {company_name}',
            'greeting': 'Dear {user_name},',
            'body': 'Thank you for creating an account with us. Your account has been successfully created and verified with the email address: {user_email}',
            'body_2': 'You can now access all features of the software.',
            'body_3': 'If you have any questions or need assistance, please don\'t hesitate to contact our support team.',
        },
        'verification': {
            'subject': 'Verify Your Email Address - {company_name}',
            'title': 'Verify Your Email Address',
            'greeting': 'Hello{user_name},',
            'body': 'Thank you for registering with {company_name}. To complete your registration, please verify your email address by clicking the button below:',
            'button': 'Verify Email Address',
            'link_text': 'If the button above doesn\'t work, you can copy and paste this link into your browser:',
            'expiry': 'This verification link will expire in 24 hours.',
            'footer': 'If you did not create an account with {company_name}, please disregard this email.',
        },
        'invitation': {
            'subject': 'Invitation to Join {company_name}',
            'title': 'You\'ve Been Invited to Join {company_name}',
            'greeting': 'Hello{user_name},',
            'body': 'You have been invited to join {company_name} as a {role_name}.',
            'body_2': 'To accept this invitation and create your account, please click the button below:',
            'button': 'Accept Invitation',
            'expiry': 'This invitation will expire on {expiration_date}.',
            'footer': 'If you did not expect this invitation or believe it was sent in error, please disregard this email.',
        },
        'password_reset': {
            'subject': 'Password Reset - {company_name}',
            'title': 'Password Reset',
            'greeting': 'Dear {user_name},',
            'body': 'We received a request to reset your password. Click the button below to create a new password:',
            'button': 'Reset my password',
            'link_text': 'If the button above doesn\'t work, you can copy and paste this link into your browser:',
            'expiry': 'Note: This reset link will expire in 24 hours.',
            'footer': 'If you did not request a password reset, please ignore this email or contact our support team if you have any concerns.',
        },
        'password_change': {
            'subject': 'Password Change Confirmation - {company_name}',
            'title': 'Password Change Confirmation',
            'greeting': 'Dear {user_name},',
            'body': 'We confirm that your password has been successfully changed.',
            'body_2': 'If you did not initiate this change, please contact our support team immediately.',
            'body_3': 'For your security, we recommend:',
            'security_1': 'Never share your password',
            'security_2': 'Use a unique password for each account',
            'security_3': 'Enable two-factor authentication if available',
        },
        'common': {
            'best_regards': 'Best regards,',
            'team': 'The {company_name} Team',
            'powered_by': 'Powered by {sender_company}',
            'automated': 'This is an automated email, please do not reply.',
            'copyright': '© {sender_company} {year}. All rights reserved.',
        },
    },
    'FR': {
        'welcome': {
            'subject': 'Bienvenue chez {company_name}',
            'title': 'Bienvenue chez {company_name}',
            'greeting': 'Cher/Chère {user_name},',
            'body': 'Merci d\'avoir créé un compte avec nous. Votre compte a été créé avec succès et vérifié avec l\'adresse e-mail : {user_email}',
            'body_2': 'Vous pouvez maintenant accéder à toutes les fonctionnalités du logiciel.',
            'body_3': 'Si vous avez des questions ou besoin d\'aide, n\'hésitez pas à contacter notre équipe de support.',
        },
        'verification': {
            'subject': 'Vérifiez votre adresse e-mail - {company_name}',
            'title': 'Vérifiez votre adresse e-mail',
            'greeting': 'Bonjour{user_name},',
            'body': 'Merci de vous être inscrit(e) chez {company_name}. Pour compléter votre inscription, veuillez vérifier votre adresse e-mail en cliquant sur le bouton ci-dessous :',
            'button': 'Vérifier l\'adresse e-mail',
            'link_text': 'Si le bouton ci-dessus ne fonctionne pas, vous pouvez copier et coller ce lien dans votre navigateur :',
            'expiry': 'Ce lien de vérification expirera dans 24 heures.',
            'footer': 'Si vous n\'avez pas créé de compte chez {company_name}, veuillez ignorer cet e-mail.',
        },
        'invitation': {
            'subject': 'Invitation à rejoindre {company_name}',
            'title': 'Vous avez été invité(e) à rejoindre {company_name}',
            'greeting': 'Bonjour{user_name},',
            'body': 'Vous avez été invité(e) à rejoindre {company_name} en tant que {role_name}.',
            'body_2': 'Pour accepter cette invitation et créer votre compte, veuillez cliquer sur le bouton ci-dessous :',
            'button': 'Accepter l\'invitation',
            'expiry': 'Cette invitation expirera le {expiration_date}.',
            'footer': 'Si vous n\'attendiez pas cette invitation ou pensez qu\'elle a été envoyée par erreur, veuillez ignorer cet e-mail.',
        },
        'password_reset': {
            'subject': 'Réinitialisation du mot de passe - {company_name}',
            'title': 'Réinitialisation du mot de passe',
            'greeting': 'Cher/Chère {user_name},',
            'body': 'Nous avons reçu une demande de réinitialisation de votre mot de passe. Cliquez sur le bouton ci-dessous pour créer un nouveau mot de passe :',
            'button': 'Réinitialiser mon mot de passe',
            'link_text': 'Si le bouton ci-dessus ne fonctionne pas, vous pouvez copier et coller ce lien dans votre navigateur :',
            'expiry': 'Note : Ce lien de réinitialisation expirera dans 24 heures.',
            'footer': 'Si vous n\'avez pas demandé de réinitialisation de mot de passe, veuillez ignorer cet e-mail ou contacter notre équipe de support si vous avez des préoccupations.',
        },
        'password_change': {
            'subject': 'Confirmation de changement de mot de passe - {company_name}',
            'title': 'Confirmation de changement de mot de passe',
            'greeting': 'Cher/Chère {user_name},',
            'body': 'Nous confirmons que votre mot de passe a été modifié avec succès.',
            'body_2': 'Si vous n\'avez pas initié ce changement, veuillez contacter immédiatement notre équipe de support.',
            'body_3': 'Pour votre sécurité, nous recommandons :',
            'security_1': 'Ne jamais partager votre mot de passe',
            'security_2': 'Utiliser un mot de passe unique pour chaque compte',
            'security_3': 'Activer l\'authentification à deux facteurs si disponible',
        },
        'common': {
            'best_regards': 'Cordialement,',
            'team': 'L\'équipe {company_name}',
            'powered_by': 'Propulsé par {sender_company}',
            'automated': 'Ceci est un e-mail automatisé, veuillez ne pas répondre.',
            'copyright': '© {sender_company} {year}. Tous droits réservés.',
        },
    },
}


def get_translation(language=DEFAULT_LANGUAGE, category='common', key=''):
    """
    Get a translation string for the given language, category, and key.

    Args:
        language: Language code ('EN' or 'FR')
        category: Translation category (e.g., 'welcome', 'verification', 'common')
        key: Translation key within the category

    Returns:
        str: Translated string or empty string if not found
    """
    language = language.upper() if language else DEFAULT_LANGUAGE
    if language not in EMAIL_TRANSLATIONS:
        language = DEFAULT_LANGUAGE

    return EMAIL_TRANSLATIONS.get(language, {}).get(category, {}).get(key, '')


def format_translation(language=DEFAULT_LANGUAGE, category='common', key='', **kwargs):
    """
    Get and format a translation string with provided variables.

    Args:
        language: Language code ('EN' or 'FR')
        category: Translation category
        key: Translation key within the category
        **kwargs: Variables to format into the translation string

    Returns:
        str: Formatted translated string
    """
    translation = get_translation(language, category, key)
    try:
        return translation.format(**kwargs)
    except (KeyError, ValueError):
        return translation
