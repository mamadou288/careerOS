"""
Tests for API documentation endpoints.

Verifies that drf-spectacular is properly configured and all
documentation endpoints are accessible.

Uses SimpleTestCase as these tests don't require database access.
"""
import json

from django.test import SimpleTestCase
from django.urls import reverse


class APISchemaTestCase(SimpleTestCase):
    """Tests for the OpenAPI schema endpoint."""

    def test_schema_endpoint_returns_200(self):
        """Verify /api/schema/ returns 200 status code."""
        response = self.client.get('/api/schema/')
        self.assertEqual(response.status_code, 200)

    def test_schema_returns_valid_json(self):
        """Verify /api/schema/?format=json returns valid JSON."""
        response = self.client.get('/api/schema/?format=json')
        try:
            data = json.loads(response.content)
        except json.JSONDecodeError:
            self.fail('Schema endpoint did not return valid JSON')
        self.assertIsInstance(data, dict)

    def test_schema_is_openapi_3(self):
        """Verify schema is OpenAPI 3.0.x format."""
        response = self.client.get('/api/schema/?format=json')
        data = json.loads(response.content)
        self.assertIn('openapi', data)
        self.assertTrue(
            data['openapi'].startswith('3.0'),
            f"Expected OpenAPI 3.0.x, got {data['openapi']}"
        )

    def test_schema_contains_info(self):
        """Verify schema contains API info section."""
        response = self.client.get('/api/schema/?format=json')
        data = json.loads(response.content)
        self.assertIn('info', data)
        self.assertIn('title', data['info'])
        self.assertIn('version', data['info'])

    def test_schema_contains_paths(self):
        """Verify schema contains paths object."""
        response = self.client.get('/api/schema/?format=json')
        data = json.loads(response.content)
        self.assertIn('paths', data)
        self.assertIsInstance(data['paths'], dict)
        self.assertGreater(len(data['paths']), 0, 'Schema should contain API paths')


class SwaggerUITestCase(SimpleTestCase):
    """Tests for the Swagger UI endpoint."""

    def test_swagger_ui_returns_200(self):
        """Verify /api/docs/ returns 200 status code."""
        response = self.client.get('/api/docs/')
        self.assertEqual(response.status_code, 200)

    def test_swagger_ui_returns_html(self):
        """Verify /api/docs/ returns HTML content."""
        response = self.client.get('/api/docs/')
        content_type = response.get('Content-Type', '')
        self.assertTrue(
            'text/html' in content_type,
            f"Expected HTML content type, got {content_type}"
        )

    def test_swagger_ui_contains_swagger_bundle(self):
        """Verify Swagger UI HTML contains SwaggerUIBundle."""
        response = self.client.get('/api/docs/')
        content = response.content.decode('utf-8')
        self.assertIn('swagger', content.lower())


class ReDocTestCase(SimpleTestCase):
    """Tests for the ReDoc endpoint."""

    def test_redoc_returns_200(self):
        """Verify /api/redoc/ returns 200 status code."""
        response = self.client.get('/api/redoc/')
        self.assertEqual(response.status_code, 200)

    def test_redoc_returns_html(self):
        """Verify /api/redoc/ returns HTML content."""
        response = self.client.get('/api/redoc/')
        content_type = response.get('Content-Type', '')
        self.assertTrue(
            'text/html' in content_type,
            f"Expected HTML content type, got {content_type}"
        )


class JWTAuthSchemaTestCase(SimpleTestCase):
    """Tests for JWT authentication in the schema."""

    def test_schema_contains_security_schemes(self):
        """Verify schema contains securitySchemes for authentication."""
        response = self.client.get('/api/schema/?format=json')
        data = json.loads(response.content)
        self.assertIn('components', data)
        self.assertIn('securitySchemes', data['components'])

    def test_schema_has_jwt_auth(self):
        """Verify JWT authentication is defined in schema."""
        response = self.client.get('/api/schema/?format=json')
        data = json.loads(response.content)
        security_schemes = data.get('components', {}).get('securitySchemes', {})
        # drf-spectacular names the JWT auth scheme 'jwtAuth'
        self.assertIn('jwtAuth', security_schemes)
        jwt_scheme = security_schemes['jwtAuth']
        self.assertEqual(jwt_scheme.get('type'), 'http')
        self.assertEqual(jwt_scheme.get('scheme'), 'bearer')


class EndpointCoverageTestCase(SimpleTestCase):
    """Tests to verify all expected endpoints are documented."""

    def test_login_endpoint_documented(self):
        """Verify login endpoint is in schema."""
        response = self.client.get('/api/schema/?format=json')
        data = json.loads(response.content)
        paths = data.get('paths', {})
        self.assertIn('/api/login/', paths)

    def test_token_refresh_endpoint_documented(self):
        """Verify token refresh endpoint is in schema."""
        response = self.client.get('/api/schema/?format=json')
        data = json.loads(response.content)
        paths = data.get('paths', {})
        self.assertIn('/api/token/refresh/', paths)

    def test_token_verify_endpoint_documented(self):
        """Verify token verify endpoint is in schema."""
        response = self.client.get('/api/schema/?format=json')
        data = json.loads(response.content)
        paths = data.get('paths', {})
        self.assertIn('/api/token/verify/', paths)

    def test_schema_has_multiple_endpoints(self):
        """Verify schema has a reasonable number of endpoints documented."""
        response = self.client.get('/api/schema/?format=json')
        data = json.loads(response.content)
        paths = data.get('paths', {})
        # Should have at least 10 endpoints documented
        self.assertGreaterEqual(
            len(paths),
            10,
            f"Expected at least 10 endpoints, found {len(paths)}"
        )


class URLReverseTestCase(SimpleTestCase):
    """Tests to verify URL names are correctly configured."""

    def test_schema_url_name(self):
        """Verify 'schema' URL name resolves correctly."""
        url = reverse('schema')
        self.assertEqual(url, '/api/schema/')

    def test_swagger_ui_url_name(self):
        """Verify 'swagger-ui' URL name resolves correctly."""
        url = reverse('swagger-ui')
        self.assertEqual(url, '/api/docs/')

    def test_redoc_url_name(self):
        """Verify 'redoc' URL name resolves correctly."""
        url = reverse('redoc')
        self.assertEqual(url, '/api/redoc/')
