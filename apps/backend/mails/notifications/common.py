from datetime import datetime
from django.conf import settings
from .translations import format_translation

# Get company names from settings with defaults
SENDER_COMPANY = getattr(settings, 'SENDER_COMPANY', 'Codoris')
TARGET_COMPANY = getattr(settings, 'TARGET_COMPANY', 'Your Company')
COMPANY_DOMAIN = getattr(settings, 'COMPANY_DOMAIN', 'codoris.com')
COMPANY_LOGO_URL = getattr(
    settings, 'COMPANY_LOGO_URL', f'https://{COMPANY_DOMAIN}/logo.png')
DEFAULT_LANGUAGE = getattr(settings, 'DEFAULT_ORGANIZATION_LANGUAGE', 'FR')

# Default theme values for email templates
# These values are used when theme data is not available
# Available theme variables for templates:
#   - brand_logo_url: URL to the organization's logo
#   - brand_primary_color: Primary brand color (hex, e.g., '#3b82f6')
#   - brand_secondary_color: Secondary brand color (hex, e.g., '#10b981')
#   - brand_accent_color: Accent color (hex)
#   - brand_font_family: Font family string (e.g., 'Inter, Arial, sans-serif')
#   - brand_background_color: Background color (hex, e.g., '#ffffff')
#   - brand_text_color: Text color (hex, e.g., '#333333')
DEFAULT_THEME = {
    'brand_primary_color': '#3b82f6',
    'brand_secondary_color': '#10b981',
    'brand_accent_color': '#3b82f6',
    'brand_font_family': 'Inter, Arial, sans-serif',
    'brand_background_color': '#ffffff',
    'brand_text_color': '#333333',
    'brand_logo_url': None,
}


def get_email_footer(language=DEFAULT_LANGUAGE, theme=None):
    """
    Get standardized email footer with optional theme branding.

    Args:
        language: Language code for translations
        theme: Optional dict with theme variables (brand_primary_color, brand_logo_url, etc.)
    """
    theme = theme or DEFAULT_THEME
    primary_color = theme.get('brand_primary_color', DEFAULT_THEME['brand_primary_color'])

    current_year = datetime.now().year

    best_regards = format_translation(language, 'common', 'best_regards')
    team = format_translation(
        language, 'common', 'team', company_name=TARGET_COMPANY)
    powered_by = format_translation(
        language, 'common', 'powered_by', sender_company=SENDER_COMPANY)
    automated = format_translation(language, 'common', 'automated')
    copyright_text = format_translation(
        language, 'common', 'copyright', sender_company=SENDER_COMPANY, year=current_year)

    html_footer = f"""
        <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #eee;">
            <p style="font-size: 14px; color: #666;">
                {best_regards}<br>
                {team}
            </p>
            <table style="width: 100%; margin-top: 20px; border-top: 1px solid #eee; padding-top: 20px;">
                <tr>
                    <td style="vertical-align: middle;">
                        <p style="font-size: 12px; color: #888; margin: 0;">
                            {TARGET_COMPANY}
                        </p>
                        <p style="font-size: 12px; color: #888; margin: 5px 0;">
                            <em><a href="https://{COMPANY_DOMAIN}" style="color: {primary_color}; text-decoration: none;">{powered_by}</a></em>
                        </p>
                    </td>
                    <td style="text-align: right; vertical-align: middle;">
                        <img src="{COMPANY_LOGO_URL}" alt="{SENDER_COMPANY}" style="height: 40px; width: auto;">
                    </td>
                </tr>
                <tr>
                    <td colspan="2" style="padding-top: 15px;">
                        <p style="font-size: 11px; color: #999; margin: 0; line-height: 1.4;">
                            {automated}
                        </p>
                        <p style="font-size: 11px; color: #999; margin: 5px 0 0 0;">
                            {copyright_text}
                        </p>
                    </td>
                </tr>
            </table>
        </div>
    """

    text_footer = f"""

{best_regards}
{team}

--
{TARGET_COMPANY}
{powered_by}

{automated}

{copyright_text}
"""

    return {
        'html': html_footer,
        'text': text_footer
    }


def get_email_layout(content, language=DEFAULT_LANGUAGE, theme=None):
    """
    Get standardized email layout with content and footer.

    Args:
        content: Dict with 'html' and 'text' keys containing the email body content
        language: Language code for translations
        theme: Optional dict with theme variables (brand_primary_color, brand_logo_url, etc.)

    Theme variables available:
        - brand_logo_url: URL to the organization's logo
        - brand_primary_color: Primary brand color (hex, e.g., '#3b82f6')
        - brand_secondary_color: Secondary brand color (hex, e.g., '#10b981')
        - brand_accent_color: Accent color (hex)
        - brand_font_family: Font family string (e.g., 'Inter, Arial, sans-serif')
        - brand_background_color: Background color (hex, e.g., '#ffffff')
        - brand_text_color: Text color (hex, e.g., '#333333')
    """
    theme = theme or DEFAULT_THEME
    font_family = theme.get('brand_font_family', DEFAULT_THEME['brand_font_family'])
    background_color = theme.get('brand_background_color', DEFAULT_THEME['brand_background_color'])
    text_color = theme.get('brand_text_color', DEFAULT_THEME['brand_text_color'])
    primary_color = theme.get('brand_primary_color', DEFAULT_THEME['brand_primary_color'])
    logo_url = theme.get('brand_logo_url')

    footer = get_email_footer(language, theme)

    # Build logo header section if logo URL is provided
    logo_header = ""
    if logo_url:
        logo_header = f"""
            <div style="text-align: center; margin-bottom: 30px; padding-bottom: 20px; border-bottom: 2px solid {primary_color};">
                <img src="{logo_url}" alt="Logo" style="max-height: 60px; max-width: 200px;">
            </div>
        """

    html_content = f"""
    <html>
    <body style="font-family: {font_family}; margin: 20px; background-color: {background_color}; color: {text_color}; line-height: 1.6;">
        <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
            {logo_header}
            {content['html']}
            {footer['html']}
        </div>
    </body>
    </html>
    """

    text_content = f"""{content['text']}{footer['text']}"""

    return {
        'html': html_content,
        'text': text_content
    }
