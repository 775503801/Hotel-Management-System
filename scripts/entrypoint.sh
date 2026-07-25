#!/bin/bash

# Exit immediately if a command exits with a non-zero status
set -e

echo "🚀 Starting Hotel Management System Entrypoint..."

# Function to wait for database
wait_for_db() {
  echo "⏳ Waiting for PostgreSQL at $DATABASE_URL..."
  
  # Extract host and port from DATABASE_URL: postgresql://user:pass@host:port/dbname
  # This is a simple way to parse it, handles both localhost and Docker service names
  DB_HOST=$(echo $DATABASE_URL | sed -e 's|.*@||' -e 's|:.*||' -e 's|/.*||')
  DB_PORT=$(echo $DATABASE_URL | sed -e 's|.*:||' -e 's|/.*||' | grep -E '^[0-9]+$' || echo 5432)

  until python -c "import socket; s = socket.socket(socket.getaddrinfo('$DB_HOST', $DB_PORT)[0][0], socket.SOCK_STREAM); s.settimeout(1); s.connect(('$DB_HOST', $DB_PORT))" 2>/dev/null; do
    echo "😴 Postgres is unavailable - sleeping"
    sleep 1
  done

  echo "✅ PostgreSQL is up and running!"
}

# Wait for DB if DATABASE_URL is set
if [ -n "$DATABASE_URL" ]; then
  wait_for_db
fi

# Initialize database tables if they don't exist
echo "🛠️ Initializing database..."
flask init-db

# Seed data if requested (can be controlled via env var)
if [ "$SEED_DATA" = "true" ]; then
  echo "🌱 Seeding initial data..."
  flask seed-data
fi

echo "🎬 Starting Gunicorn..."
# Execute the passed command (usually gunicorn)
exec "$@"
