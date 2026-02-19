# Contributing to Django + Nuxt Monorepo Starter

Thank you for your interest in contributing to this project! This document provides guidelines and instructions for contributing.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Code Style Guidelines](#code-style-guidelines)
- [Commit Conventions](#commit-conventions)
- [Pull Request Process](#pull-request-process)
- [Testing Requirements](#testing-requirements)
- [Reporting Issues](#reporting-issues)

## Code of Conduct

By participating in this project, you agree to maintain a respectful and inclusive environment. We expect all contributors to:

- Be respectful and considerate in all communications
- Accept constructive criticism gracefully
- Focus on what is best for the community and the project
- Show empathy towards other community members

## Getting Started

### Prerequisites

Before contributing, ensure you have:

- **Node.js** >= 18.0.0 (we recommend using [nvm](https://github.com/nvm-sh/nvm) with the included `.nvmrc`)
- **Python** >= 3.11
- **Docker** and **Docker Compose** (for containerized development)
- **Git** configured with your name and email
- **Pre-commit** installed (`pip install pre-commit`)

### First-Time Setup

1. **Fork the repository** on GitHub

2. **Clone your fork:**
   ```bash
   git clone https://github.com/YOUR_USERNAME/monorepo-django-nuxt-starter.git
   cd monorepo-django-nuxt-starter
   ```

3. **Add upstream remote:**
   ```bash
   git remote add upstream https://github.com/ORIGINAL_OWNER/monorepo-django-nuxt-starter.git
   ```

4. **Run setup:**
   ```bash
   make setup
   ```

5. **Install pre-commit hooks:**
   ```bash
   make pre-commit-install
   ```

## Development Setup

### Using Docker (Recommended)

```bash
# Start all services
make docker-up

# View logs
make docker-logs

# Stop services
make docker-down
```

### Local Development

```bash
# Start both frontend and backend
make dev

# Or start individually
make dev-backend   # Django on http://localhost:8000
make dev-frontend  # Nuxt on http://localhost:3000
```

### Project Structure

```
monorepo-django-nuxt-starter/
├── apps/
│   ├── backend/          # Django application
│   │   ├── app/          # Django project settings
│   │   ├── app_users/    # User management
│   │   ├── core/         # Base utilities
│   │   └── ...           # Other Django apps
│   │
│   └── frontend/         # Nuxt application
│       ├── layers/       # Modular layers
│       ├── pages/        # Page components
│       └── ...
│
├── docker-compose.yml    # Docker orchestration
├── Makefile              # Development commands
└── ...
```

## Code Style Guidelines

### Python / Django

We use [Ruff](https://docs.astral.sh/ruff/) for linting and formatting Python code.

**Key Rules:**

- Follow [PEP 8](https://peps.python.org/pep-0008/) style guide
- Use 4 spaces for indentation
- Maximum line length: 88 characters (Black default)
- Use type hints where appropriate
- Document functions and classes with docstrings

**Example:**

```python
from django.db import models


class Organization(models.Model):
    """
    Represents an organization in the multi-tenant system.

    Attributes:
        name: The display name of the organization.
        slug: URL-safe identifier for the organization.
        created_at: Timestamp when the organization was created.
    """

    name: str = models.CharField(max_length=255)
    slug: str = models.SlugField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.name
```

**Running Linters:**

```bash
make lint-backend
```

### JavaScript / TypeScript / Vue

We use [ESLint](https://eslint.org/) for linting JavaScript/TypeScript code.

**Key Rules:**

- Use 2 spaces for indentation
- Use semicolons
- Prefer `const` over `let`; avoid `var`
- Use TypeScript for type safety
- Follow Vue 3 Composition API patterns

**Example:**

```typescript
// composables/useAuth.ts
import { ref, computed } from 'vue';
import type { User } from '~/types';

export function useAuth() {
  const user = ref<User | null>(null);
  const isAuthenticated = computed(() => !!user.value);

  async function login(email: string, password: string): Promise<void> {
    // Implementation
  }

  async function logout(): Promise<void> {
    user.value = null;
  }

  return {
    user,
    isAuthenticated,
    login,
    logout,
  };
}
```

**Running Linters:**

```bash
make lint-frontend
```

### Vue Components

- Use `<script setup lang="ts">` for components
- Use PascalCase for component names
- Props should be typed with TypeScript interfaces

**Example:**

```vue
<script setup lang="ts">
interface Props {
  title: string;
  count?: number;
}

const props = withDefaults(defineProps<Props>(), {
  count: 0,
});

const emit = defineEmits<{
  (e: 'update', value: number): void;
}>();
</script>

<template>
  <div class="card">
    <h2>{{ title }}</h2>
    <span>{{ count }}</span>
  </div>
</template>
```

## Commit Conventions

We follow [Conventional Commits](https://www.conventionalcommits.org/) specification.

### Commit Message Format

```
<type>(<scope>): <subject>

[optional body]

[optional footer]
```

### Types

| Type | Description |
|------|-------------|
| `feat` | A new feature |
| `fix` | A bug fix |
| `docs` | Documentation only changes |
| `style` | Code style changes (formatting, missing semicolons, etc.) |
| `refactor` | Code change that neither fixes a bug nor adds a feature |
| `perf` | Performance improvement |
| `test` | Adding missing tests or correcting existing tests |
| `build` | Changes to build process or dependencies |
| `ci` | Changes to CI configuration files and scripts |
| `chore` | Other changes that don't modify src or test files |

### Scopes

| Scope | Description |
|-------|-------------|
| `frontend` | Changes to the Nuxt application |
| `backend` | Changes to the Django application |
| `docker` | Changes to Docker configuration |
| `deps` | Dependency updates |
| `config` | Configuration changes |

### Examples

```bash
# Feature
git commit -m "feat(frontend): add dark mode toggle component"

# Bug fix
git commit -m "fix(backend): resolve user authentication timeout issue"

# Documentation
git commit -m "docs: update API endpoint documentation"

# Build/dependency
git commit -m "build(deps): upgrade Django to 5.1.7"

# Multiple line commit
git commit -m "feat(frontend): implement user profile page

- Add profile component with avatar upload
- Implement form validation
- Connect to user API endpoints

Closes #123"
```

## Pull Request Process

### Before Submitting

1. **Sync with upstream:**
   ```bash
   git fetch upstream
   git rebase upstream/main
   ```

2. **Create a feature branch:**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes** following the code style guidelines

4. **Run tests:**
   ```bash
   make test
   ```

5. **Run linters:**
   ```bash
   make lint
   ```

6. **Commit your changes** following commit conventions

### Submitting

1. **Push to your fork:**
   ```bash
   git push origin feature/your-feature-name
   ```

2. **Open a Pull Request** on GitHub

3. **Fill out the PR template** with:
   - Description of changes
   - Related issue (if any)
   - Screenshots (for UI changes)
   - Testing performed

### PR Requirements

- [ ] All tests pass
- [ ] Linting passes with no errors
- [ ] Code follows style guidelines
- [ ] Commit messages follow conventions
- [ ] Documentation is updated (if needed)
- [ ] PR description is complete

### Review Process

1. A maintainer will review your PR
2. Address any requested changes
3. Once approved, the PR will be merged
4. Delete your feature branch after merge

## Testing Requirements

### Backend Testing

```bash
# Run all Django tests
make test-backend

# Run specific test file
cd apps/backend && python manage.py test app_users.tests

# Run with coverage
cd apps/backend && coverage run manage.py test && coverage report
```

**Test Guidelines:**

- Write tests for all new functionality
- Aim for >80% code coverage for new code
- Use Django's TestCase for database tests
- Mock external services and APIs
- Test both success and error cases

**Example:**

```python
from django.test import TestCase
from django.contrib.auth import get_user_model

User = get_user_model()


class UserModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="test@example.com",
            password="testpass123"
        )

    def test_user_creation(self):
        """Test that users can be created with valid data."""
        self.assertEqual(self.user.email, "test@example.com")
        self.assertTrue(self.user.check_password("testpass123"))

    def test_user_str_representation(self):
        """Test user string representation."""
        self.assertEqual(str(self.user), "test@example.com")
```

### Frontend Testing

```bash
# Run build check (verifies compilation)
make test-frontend

# Or directly
cd apps/frontend && npm run build
```

**Guidelines:**

- Ensure components compile without errors
- Test critical user flows
- Verify TypeScript types are correct

## Reporting Issues

### Before Creating an Issue

1. Search existing issues to avoid duplicates
2. Check if the issue exists in the latest version
3. Gather relevant information (error messages, logs, environment)

### Issue Template

When creating an issue, please include:

**For Bugs:**
- Clear description of the bug
- Steps to reproduce
- Expected behavior
- Actual behavior
- Environment (OS, Node version, Python version, etc.)
- Error messages or logs
- Screenshots (if applicable)

**For Feature Requests:**
- Clear description of the feature
- Use case / motivation
- Proposed solution (if any)
- Alternatives considered

### Labels

Issues are categorized with labels:

| Label | Description |
|-------|-------------|
| `bug` | Something isn't working |
| `enhancement` | New feature or request |
| `documentation` | Documentation improvements |
| `good first issue` | Good for newcomers |
| `help wanted` | Extra attention is needed |
| `frontend` | Related to Nuxt application |
| `backend` | Related to Django application |
| `docker` | Related to Docker configuration |

---

## Questions?

If you have questions about contributing, feel free to:

- Open a [GitHub Discussion](https://github.com/OWNER/monorepo-django-nuxt-starter/discussions)
- Review existing documentation in the `docs/` directories

Thank you for contributing!
