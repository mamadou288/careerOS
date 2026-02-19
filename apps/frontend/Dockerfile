# Use Node.js LTS slim image as base
FROM node:22-slim AS base

# Set environment variables
ENV HOST=0.0.0.0
ENV PORT=3000

# Set work directory
WORKDIR /app

# Copy package files
COPY package.json ./

# Install all dependencies
RUN npm install

# Copy source code
COPY . .

# Create a non-root user for security
RUN addgroup --system --gid 1001 nodejs && \
    adduser --system --uid 1001 nuxtuser

# Change ownership of /app to nuxtuser
RUN chown -R nuxtuser:nodejs /app

# Switch to non-root user
USER nuxtuser

# Expose port
EXPOSE 3000

# Default command (can be overridden in docker-compose)
CMD ["npm", "run", "dev"]
