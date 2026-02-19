# API Documentation

This document covers the API documentation system powered by drf-spectacular, including OpenAPI schema generation, interactive documentation UIs, and customization options.

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Documentation Endpoints](#documentation-endpoints)
- [OpenAPI Schema](#openapi-schema)
- [Swagger UI](#swagger-ui)
- [ReDoc](#redoc)
- [Configuration](#configuration)
- [Schema Customization](#schema-customization)
- [Backend Usage](#backend-usage)
- [Testing API Documentation](#testing-api-documentation)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)
- [Related Documentation](#related-documentation)

---

## Overview

The API documentation system provides comprehensive, auto-generated documentation for all API endpoints using drf-spectacular. Key features include:

- **OpenAPI 3.0 Schema** - Industry-standard API specification format
- **Auto-generated Documentation** - Automatically documents all DRF viewsets and serializers
- **Interactive UIs** - Swagger UI and ReDoc for exploring and testing APIs
- **JWT Authentication** - Security schemes documented for authenticated endpoints
- **Schema Validation** - Ensures API contracts are properly defined

The system is built on [drf-spectacular](https://drf-spectacular.readthedocs.io/), a powerful OpenAPI 3 schema generation library for Django REST Framework.

---

## Architecture

### Component Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         API Layer                                │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐  │
│  │  ViewSets       │  │  Serializers    │  │  Permissions    │  │
│  └────────┬────────┘  └────────┬────────┘  └────────┬────────┘  │
└───────────┼─────────────────────┼─────────────────────┼─────────┘
            │                     │                     │
            ▼                     ▼                     ▼
┌─────────────────────────────────────────────────────────────────┐
│                      drf-spectacular                             │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │  AutoSchema      │  Schema Generator  │  Type Introspection ││
│  └─────────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────────┐
│                      OpenAPI 3.0 Schema                          │
│  ┌────────────────────────┐  ┌────────────────────────────────┐ │
│  │  JSON Schema           │  │  YAML Schema                   │ │
│  │  /api/schema/?format=  │  │  /api/schema/                  │ │
│  │  json                  │  │                                │ │
│  └────────────────────────┘  └────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Documentation UIs                           │
│  ┌────────────────────────┐  ┌────────────────────────────────┐ │
│  │  Swagger UI            │  │  ReDoc                         │ │
│  │  /api/docs/            │  │  /api/redoc/                   │ │
│  │  Interactive testing   │  │  Clean documentation           │ │
│  └────────────────────────┘  └────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

### Design Principles

1. **Auto-Generation** - Documentation is derived directly from code, staying in sync automatically
2. **OpenAPI Standard** - Uses industry-standard OpenAPI 3.0 specification
3. **Multiple UIs** - Provides both Swagger UI (testing) and ReDoc (reading)
4. **Security Integration** - JWT authentication is fully documented in the schema

---

## Documentation Endpoints

### Available URLs

| Endpoint | Description | Use Case |
|----------|-------------|----------|
| `/api/schema/` | Raw OpenAPI schema | Machine-readable API specification |
| `/api/docs/` | Swagger UI | Interactive API exploration and testing |
| `/api/redoc/` | ReDoc | Clean, readable API documentation |

### URL Configuration

```python
# apps/backend/app/urls.py

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

urlpatterns = [
    # ... other URLs ...

    # API Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
]
```

### URL Names

| URL Name | Endpoint | Description |
|----------|----------|-------------|
| `schema` | `/api/schema/` | OpenAPI schema download |
| `swagger-ui` | `/api/docs/` | Swagger UI interface |
| `redoc` | `/api/redoc/` | ReDoc interface |

---

## OpenAPI Schema

### Schema Format

The schema endpoint supports multiple formats:

| Format | URL | Content-Type |
|--------|-----|--------------|
| YAML | `/api/schema/` | `application/vnd.oai.openapi` |
| JSON | `/api/schema/?format=json` | `application/json` |

### Schema Structure

```json
{
  "openapi": "3.0.3",
  "info": {
    "title": "Monorepo Django Nuxt API",
    "description": "API documentation for the Django backend service",
    "version": "1.0.0"
  },
  "paths": {
    "/api/login/": {
      "post": {
        "operationId": "login_create",
        "description": "Takes a set of user credentials...",
        "requestBody": { ... },
        "responses": { ... }
      }
    },
    // ... more endpoints
  },
  "components": {
    "schemas": { ... },
    "securitySchemes": {
      "jwtAuth": {
        "type": "http",
        "scheme": "bearer"
      }
    }
  }
}
```

### Schema Components

| Component | Description |
|-----------|-------------|
| `info` | API metadata (title, version, description) |
| `paths` | All API endpoints with methods, parameters, and responses |
| `components.schemas` | Reusable schema definitions for request/response bodies |
| `components.securitySchemes` | Authentication methods (JWT) |

### JWT Security Scheme

The schema includes JWT authentication:

```json
{
  "components": {
    "securitySchemes": {
      "jwtAuth": {
        "type": "http",
        "scheme": "bearer"
      }
    }
  }
}
```

Protected endpoints are marked with the security requirement:

```json
{
  "paths": {
    "/api/users/": {
      "get": {
        "security": [{ "jwtAuth": [] }],
        // ...
      }
    }
  }
}
```

---

## Swagger UI

### Features

Swagger UI (`/api/docs/`) provides:

- **Interactive Documentation** - Browse all endpoints in a structured interface
- **Try It Out** - Execute API requests directly from the browser
- **Authentication** - Authorize with JWT tokens to test protected endpoints
- **Request/Response Examples** - View expected formats and examples
- **Schema Exploration** - Inspect request/response schemas

### Using Swagger UI

1. **Navigate to** `/api/docs/`
2. **Browse endpoints** grouped by tags (app modules)
3. **Click an endpoint** to expand details
4. **Click "Try it out"** to enable editing
5. **Fill in parameters** and request body
6. **Click "Execute"** to make the request
7. **View the response** including status code and body

### Authentication in Swagger UI

To test authenticated endpoints:

1. **Obtain a JWT token** by calling `/api/login/` with credentials
2. **Click "Authorize"** button (lock icon at top)
3. **Enter token** in format: `Bearer <your_access_token>`
4. **Click "Authorize"** to save
5. **All subsequent requests** will include the Authorization header

```
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
```

### Swagger UI Screenshot

```
┌─────────────────────────────────────────────────────────────────┐
│  Monorepo Django Nuxt API                     [Authorize] 🔓    │
├─────────────────────────────────────────────────────────────────┤
│  ▼ Authentication                                                │
│    POST /api/login/          Obtain JWT token pair               │
│    POST /api/token/refresh/  Refresh access token                │
│    POST /api/token/verify/   Verify token validity               │
│                                                                  │
│  ▼ Users                                                         │
│    GET  /api/users/          List users                          │
│    POST /api/users/          Create user                         │
│    GET  /api/users/{id}/     Retrieve user                       │
│    ...                                                           │
│                                                                  │
│  ▼ Organizations                                                 │
│    GET  /api/organizations/  List organizations                  │
│    ...                                                           │
└─────────────────────────────────────────────────────────────────┘
```

---

## ReDoc

### Features

ReDoc (`/api/redoc/`) provides:

- **Clean Documentation** - Modern, responsive three-panel design
- **Search** - Full-text search across all endpoints
- **Deep Linking** - Shareable links to specific endpoints
- **Code Samples** - Request examples in multiple languages
- **Schema Definitions** - Easy-to-read schema documentation

### Using ReDoc

ReDoc is optimized for reading documentation:

1. **Left Panel** - Navigation menu with all endpoints
2. **Center Panel** - Endpoint details, parameters, and responses
3. **Right Panel** - Request/response examples

### When to Use Each UI

| UI | Best For |
|----|----------|
| **Swagger UI** | Testing and debugging API calls |
| **ReDoc** | Reading documentation, sharing with stakeholders |

---

## Configuration

### Settings

```python
# apps/backend/app/settings.py

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ],
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
}

# drf-spectacular settings for OpenAPI schema generation
SPECTACULAR_SETTINGS = {
    'TITLE': 'Monorepo Django Nuxt API',
    'DESCRIPTION': 'API documentation for the Django backend service',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
}
```

### Configuration Options

| Setting | Description | Default |
|---------|-------------|---------|
| `TITLE` | API title shown in documentation | Required |
| `DESCRIPTION` | API description in documentation | Optional |
| `VERSION` | API version string | Required |
| `SERVE_INCLUDE_SCHEMA` | Include schema endpoint in schema | `False` |

### Additional Settings

Common drf-spectacular settings you may want to configure:

```python
SPECTACULAR_SETTINGS = {
    'TITLE': 'Monorepo Django Nuxt API',
    'DESCRIPTION': 'API documentation for the Django backend service',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,

    # Authentication
    'SECURITY': [{'jwtAuth': []}],

    # Schema organization
    'TAGS': [
        {'name': 'Authentication', 'description': 'JWT token operations'},
        {'name': 'Users', 'description': 'User management endpoints'},
        {'name': 'Organizations', 'description': 'Multi-tenant organization management'},
    ],

    # Filtering
    'SCHEMA_PATH_PREFIX': r'/api/',

    # Component settings
    'COMPONENT_SPLIT_REQUEST': True,
    'COMPONENT_NO_READ_ONLY_REQUIRED': True,
}
```

---

## Schema Customization

### Using extend_schema Decorator

Customize endpoint documentation with the `@extend_schema` decorator:

```python
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample
from rest_framework import viewsets

class UserViewSet(viewsets.ModelViewSet):
    queryset = AppUser.objects.all()
    serializer_class = UserSerializer

    @extend_schema(
        summary="List all users",
        description="Returns a paginated list of users in the organization.",
        parameters=[
            OpenApiParameter(
                name='is_active',
                type=bool,
                description='Filter by active status',
            ),
        ],
        responses={200: UserSerializer(many=True)},
        tags=['Users'],
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
```

### Common Decorators

| Decorator | Purpose |
|-----------|---------|
| `@extend_schema` | Customize operation details |
| `@extend_schema_view` | Apply to multiple operations on a viewset |
| `@extend_schema_serializer` | Customize serializer schema |
| `@OpenApiExample` | Add request/response examples |

### Adding Examples

```python
from drf_spectacular.utils import extend_schema, OpenApiExample

@extend_schema(
    request=UserCreateSerializer,
    responses={201: UserSerializer},
    examples=[
        OpenApiExample(
            'Create User Example',
            summary='Standard user creation',
            description='Create a new user with email and password',
            value={
                'email': 'user@example.com',
                'password': 'SecurePassword123!',
                'profile': {
                    'first_name': 'John',
                    'last_name': 'Doe'
                }
            },
            request_only=True,
        ),
        OpenApiExample(
            'User Response',
            value={
                'id': '550e8400-e29b-41d4-a716-446655440000',
                'email': 'user@example.com',
                'profile': {
                    'first_name': 'John',
                    'last_name': 'Doe'
                }
            },
            response_only=True,
        ),
    ],
)
def create(self, request, *args, **kwargs):
    return super().create(request, *args, **kwargs)
```

### Excluding Endpoints

Exclude an endpoint from documentation:

```python
from drf_spectacular.utils import extend_schema

@extend_schema(exclude=True)
def internal_action(self, request):
    """This action won't appear in documentation."""
    pass
```

### Custom Schema Class

For complex customizations, create a custom schema class:

```python
from drf_spectacular.openapi import AutoSchema

class CustomAutoSchema(AutoSchema):
    def get_operation_id(self):
        # Custom operation ID logic
        return f"{self.view.__class__.__name__}_{self.method}"
```

---

## Backend Usage

### Generating Schema Programmatically

```python
from drf_spectacular.generators import SchemaGenerator

# Generate schema
generator = SchemaGenerator(patterns=urlpatterns)
schema = generator.get_schema(request=None, public=True)

# Export to file
import json
with open('openapi.json', 'w') as f:
    json.dump(schema, f, indent=2)
```

### Management Command

Generate schema from command line:

```bash
# Generate YAML schema
python manage.py spectacular --file schema.yaml

# Generate JSON schema
python manage.py spectacular --file schema.json --format openapi-json

# Validate schema
python manage.py spectacular --validate
```

### Serializer Documentation

Document serializers for better schema generation:

```python
from rest_framework import serializers

class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for user data.

    Returns user information including profile details
    and organization membership.
    """

    class Meta:
        model = AppUser
        fields = ['id', 'email', 'profile', 'is_active']
        extra_kwargs = {
            'email': {'help_text': 'User email address (used for login)'},
            'is_active': {'help_text': 'Whether the user account is active'},
        }
```

### Documenting Parameters

```python
from drf_spectacular.utils import OpenApiParameter
from drf_spectacular.types import OpenApiTypes

@extend_schema(
    parameters=[
        OpenApiParameter(
            name='search',
            type=str,
            location=OpenApiParameter.QUERY,
            description='Search users by email or name',
        ),
        OpenApiParameter(
            name='ordering',
            type=str,
            location=OpenApiParameter.QUERY,
            description='Order by field (prefix with - for descending)',
            enum=['email', '-email', 'created_at', '-created_at'],
        ),
        OpenApiParameter(
            name='X-Organization-ID',
            type=OpenApiTypes.UUID,
            location=OpenApiParameter.HEADER,
            description='Organization context for multi-tenant filtering',
        ),
    ],
)
def list(self, request):
    pass
```

---

## Testing API Documentation

### Test Cases

The project includes comprehensive tests for API documentation:

```python
# apps/backend/app/tests/test_api_docs.py

class APISchemaTestCase(SimpleTestCase):
    """Tests for the OpenAPI schema endpoint."""

    def test_schema_endpoint_returns_200(self):
        """Verify /api/schema/ returns 200 status code."""
        response = self.client.get('/api/schema/')
        self.assertEqual(response.status_code, 200)

    def test_schema_returns_valid_json(self):
        """Verify /api/schema/?format=json returns valid JSON."""
        response = self.client.get('/api/schema/?format=json')
        data = json.loads(response.content)
        self.assertIsInstance(data, dict)

    def test_schema_is_openapi_3(self):
        """Verify schema is OpenAPI 3.0.x format."""
        response = self.client.get('/api/schema/?format=json')
        data = json.loads(response.content)
        self.assertTrue(data['openapi'].startswith('3.0'))
```

### Running Tests

```bash
# Run all API documentation tests
python manage.py test app.tests.test_api_docs

# Run with pytest
pytest apps/backend/app/tests/test_api_docs.py -v
```

### Test Coverage

The test suite verifies:

| Test Category | What's Tested |
|---------------|---------------|
| Schema Endpoint | Returns 200, valid JSON, OpenAPI 3.0 format |
| Swagger UI | Returns 200, HTML content, SwaggerUIBundle present |
| ReDoc | Returns 200, HTML content |
| JWT Auth | Security schemes present, jwtAuth defined |
| Endpoint Coverage | Login, token refresh, verify endpoints documented |
| URL Names | schema, swagger-ui, redoc names resolve correctly |

---

## Best Practices

### Documentation Quality

1. **Write descriptive docstrings** - ViewSet and method docstrings become API descriptions
2. **Use help_text** - Add help_text to serializer fields for better field descriptions
3. **Add examples** - Use OpenApiExample for clear request/response examples
4. **Group endpoints** - Use tags to organize related endpoints

### Serializer Design

1. **Separate read/write serializers** - Use different serializers for input and output
2. **Document field constraints** - Specify min/max length, allowed values
3. **Use descriptive field names** - Field names become schema property names

### Security

1. **Document authentication** - Ensure security schemes are properly configured
2. **Mark public endpoints** - Explicitly document unauthenticated endpoints
3. **Don't expose internals** - Exclude internal or debug endpoints

### Maintenance

1. **Validate schema regularly** - Run `python manage.py spectacular --validate`
2. **Keep schema version updated** - Update VERSION setting with releases
3. **Test documentation** - Include API docs tests in CI/CD pipeline

---

## Troubleshooting

### Common Issues

**Schema endpoint returns 500 error:**
- Check for circular imports in serializers
- Verify all serializers have proper Meta class
- Run `python manage.py spectacular --validate` for detailed errors

**Endpoints missing from documentation:**
- Ensure endpoints are included in urlpatterns
- Check if `@extend_schema(exclude=True)` is applied
- Verify SCHEMA_PATH_PREFIX setting matches your URLs

**Authentication not showing:**
- Verify `DEFAULT_AUTHENTICATION_CLASSES` is set
- Check that jwtAuth security scheme is configured
- Ensure `SECURITY` setting in SPECTACULAR_SETTINGS

**Wrong request/response types:**
- Use explicit serializer_class on viewsets
- Apply `@extend_schema(request=..., responses=...)` decorators
- Check for conflicting method overrides

**Swagger UI not loading:**
- Check browser console for JavaScript errors
- Verify static files are properly served
- Clear browser cache and try again

### Debug Tips

```python
# Inspect generated schema for an endpoint
from drf_spectacular.generators import SchemaGenerator
from django.urls import get_resolver

generator = SchemaGenerator()
schema = generator.get_schema()

# Find specific endpoint
print(json.dumps(schema['paths']['/api/users/'], indent=2))

# List all documented endpoints
for path in schema['paths']:
    print(path)
```

```bash
# Validate schema
python manage.py spectacular --validate

# Generate and inspect full schema
python manage.py spectacular --file /tmp/schema.json --format openapi-json
cat /tmp/schema.json | jq '.paths | keys'

# Check for schema warnings
python manage.py spectacular --validate 2>&1 | grep -i warning
```

### Schema Validation Errors

Common validation issues:

| Error | Solution |
|-------|----------|
| "Unable to resolve serializer" | Import serializer or use inline_serializer |
| "No request body schema" | Add serializer_class or @extend_schema(request=...) |
| "Duplicate operationId" | Use unique action names or custom operation_id |
| "Invalid schema reference" | Fix circular imports or missing serializer fields |

---

## Related Documentation

- [Authentication](./authentication.md) - JWT token authentication
- [Role-Based Access Control](./rbac.md) - API permissions
- [Multi-Tenancy](./multi-tenancy.md) - Tenant-aware API endpoints
- [Adding API Endpoints](../cookbooks/add-new-api-endpoint.md) - Tutorial for creating new endpoints
- [Environment Variables](../configuration/environment-variables.md) - Configuration reference
- [API Reference: Overview](../../apps/backend/docs/api/README.md) - Backend API conventions
