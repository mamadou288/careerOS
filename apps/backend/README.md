# Django Multi-Tenant Enterprise Backend Template

A production-ready Django backend template with comprehensive user management, role-based access control, multi-tenant support, and security features built-in.

## Features

- **Advanced User Management**

  - Email-based authentication
  - Profile management
  - Password policies and security
  - Account lockout protection
  - Email verification

- **Role-Based Access Control (RBAC)**

  - Granular permission system
  - Role management
  - Time-based role assignments
  - Permission checking decorators and middleware

- **Security Features**

  - JWT Authentication
  - Password complexity validation
  - Account lockout after failed attempts
  - Password expiration policies
  - Audit logging

- **API-First Design**

  - RESTful API using Django REST Framework
  - Comprehensive serializers
  - Proper status codes and error handling
  - API documentation

- **Multi-Tenant Support**

  - Organization-based tenant isolation
  - Middleware for automatic tenant resolution
  - Secure tenant data separation

- **Developer Experience**
  - Docker setup for development and production
  - Environment variable configuration
  - Organized project structure
  - App-specific documentation

## Getting Started

### Prerequisites

- Python 3.8+
- Docker and Docker Compose (optional)
- PostgreSQL (if not using Docker)

### Installation

1. Clone the repository:

   ```bash
   git clone <your-repo-url>
   cd template-backend
   ```

2. Set up environment variables:

   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. Run with Docker:

   ```bash
   docker-compose up
   ```

   Or set up locally:

   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py createsuperuser
   python manage.py runserver
   ```

4. Access the API at http://localhost:8000/api/

## Documentation

For detailed documentation, see the [docs](./docs/) directory:

- [Getting Started Guide](./docs/getting-started.md) - Comprehensive guide to using and customizing the template
- [API Documentation](./docs/api/README.md) - Overview of API endpoints and conventions

### App-Specific Documentation

API documentation for specific apps is located in each app's `docs/` directory:

- **app_users** - User management, authentication, roles, and permissions
  - [Authentication API](./app_users/docs/authentication.md)
  - [Users API](./app_users/docs/users.md)
  - [Profiles API](./app_users/docs/profiles.md)
  - [Roles API](./app_users/docs/roles.md)
  - [Permissions API](./app_users/docs/permissions.md)

## Configuration Options

### Authentication Settings

The following environment variables can be set to configure authentication behavior:

- `APP_REQUIRE_EMAIL_VERIFICATION`: Whether to require email verification for new accounts (default: `True`)
- `APP_REQUIRE_INVITATION_TO_REGISTER`: Whether to require an invitation to register (default: `True`)
- `APP_SEND_EMAILS_IN_DEV`: Whether to send actual emails in development mode (default: `False`)
- `PASSWORD_EXPIRY_DAYS`: Number of days before passwords expire (default: `90`)
- `MAX_LOGIN_ATTEMPTS`: Maximum number of failed login attempts before account lockout (default: `5`)
- `ACCOUNT_LOCKOUT_MINUTES`: Minutes to lock account after too many failed attempts (default: `30`)
- `PASSWORD_MIN_LENGTH`: Minimum password length (default: `8`)
- `TOKEN_EXPIRY_HOURS`: Hours before authentication tokens expire (default: `24`)

## License

This template is licensed under the [MIT License](LICENSE).
