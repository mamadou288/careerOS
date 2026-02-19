"""
Organizations app test fixtures.

This module provides fixtures specific to the organizations app, including:
- Organization fixtures with various configurations
- Factory functions for creating test organizations
"""

import pytest
from organizations.models import Organization


# =============================================================================
# Organization Factory Fixtures
# =============================================================================

@pytest.fixture
def organization_factory(db):
    """
    Factory fixture for creating organizations with custom attributes.

    Use this when you need multiple organizations with different configurations
    in the same test.

    Example:
        def test_multiple_orgs(organization_factory):
            org1 = organization_factory(name='Org 1', code='ORG1')
            org2 = organization_factory(name='Org 2', code='ORG2')
            assert org1.id != org2.id
    """
    def create_organization(**kwargs):
        defaults = {
            'name': 'Test Organization',
            'code': 'TESTORG',
            'is_active': True,
            'language': 'FR',
        }
        defaults.update(kwargs)
        return Organization.objects.create(**defaults)
    return create_organization


@pytest.fixture
def organization_with_language_en(db):
    """
    Creates an organization with English as the preferred language.

    Use this when testing language-specific functionality.
    """
    return Organization.objects.create(
        name='English Organization',
        code='ENGORG',
        is_active=True,
        language='EN',
    )


@pytest.fixture
def organization_with_language_fr(db):
    """
    Creates an organization with French as the preferred language.

    Use this when testing language-specific functionality.
    """
    return Organization.objects.create(
        name='French Organization',
        code='FRORG',
        is_active=True,
        language='FR',
    )


@pytest.fixture
def multiple_organizations(db):
    """
    Creates a set of organizations for testing bulk operations and filtering.

    Returns:
        list: List of 5 organizations with varying properties.
    """
    organizations = []
    for i in range(5):
        org = Organization.objects.create(
            name=f'Organization {i}',
            code=f'ORG{i}',
            is_active=(i % 2 == 0),  # Alternating active/inactive
            language='EN' if i < 3 else 'FR',
        )
        organizations.append(org)
    return organizations


# =============================================================================
# Unique Code/Name Generation
# =============================================================================

@pytest.fixture
def unique_org_code():
    """
    Returns a function that generates unique organization codes.

    Use this to ensure unique codes when creating multiple organizations.

    Example:
        def test_unique_codes(unique_org_code):
            code1 = unique_org_code()
            code2 = unique_org_code()
            assert code1 != code2
    """
    counter = 0

    def generate():
        nonlocal counter
        counter += 1
        return f'UNIQUEORG{counter}'
    return generate


@pytest.fixture
def unique_org_name():
    """
    Returns a function that generates unique organization names.

    Example:
        def test_unique_names(unique_org_name):
            name1 = unique_org_name()
            name2 = unique_org_name()
            assert name1 != name2
    """
    counter = 0

    def generate():
        nonlocal counter
        counter += 1
        return f'Unique Organization {counter}'
    return generate
