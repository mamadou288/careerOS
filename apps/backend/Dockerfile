# Use Python 3.13 slim image as base
FROM python:3.13-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV DEBIAN_FRONTEND=noninteractive

# Set work directory
WORKDIR /app

# Use a more reliable Debian mirror and configure apt for better reliability
RUN echo "deb http://deb.debian.org/debian bookworm main" > /etc/apt/sources.list && \
    echo "deb http://deb.debian.org/debian bookworm-updates main" >> /etc/apt/sources.list && \
    echo "deb http://deb.debian.org/debian-security bookworm-security main" >> /etc/apt/sources.list && \
    echo 'Acquire::Retries "3";' > /etc/apt/apt.conf.d/80-retries && \
    echo 'Acquire::http::Timeout "30";' > /etc/apt/apt.conf.d/80-timeout && \
    echo 'Acquire::ftp::Timeout "30";' >> /etc/apt/apt.conf.d/80-timeout

# Install system dependencies for WeasyPrint, Node.js and other requirements
RUN apt-get update && apt-get install -y \
    # WeasyPrint dependencies
    libcairo2-dev \
    libpango-1.0-0 \
    libpangocairo-1.0-0 \
    libgdk-pixbuf2.0-0 \
    libffi-dev \
    libgirepository1.0-dev \
    # General dependencies
    gcc \
    g++ \
    pkg-config \
    # For PostgreSQL (if needed)
    libpq-dev \
    # For image processing
    libjpeg-dev \
    libpng-dev \
    # Node.js and npm for postman collection generation
    curl \
    gnupg \
    # Cleanup
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Install Node.js (LTS version)
RUN curl -fsSL https://deb.nodesource.com/setup_lts.x | bash - \
    && apt-get install -y nodejs

# Copy requirements first for better caching
COPY requirements.txt /app/

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy project
COPY . /app/

# Create directories for static files and media
RUN mkdir -p /app/staticfiles /app/media

# Set build-time environment variables for collectstatic
# These are only used during build to allow settings to load
ENV POSTGRESQL_DBNAME=build_db \
    POSTGRESQL_USER=build_user \
    POSTGRESQL_PASSWORD=build_pass \
    POSTGRESQL_HOST=localhost \
    POSTGRESQL_PORT=5432 \
    REDIS_HOST=localhost \
    REDIS_PORT=6379 \
    REDIS_PASSWORD= \
    ENVIRONMENT=local

# Collect static files for admin theme (django-unfold)
RUN python manage.py collectstatic --noinput

# Expose port
EXPOSE 8000

# Create a non-root user
RUN adduser --disabled-password --gecos '' appuser && \
    chown -R appuser:appuser /app
USER appuser

# Command to run the application
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"] 