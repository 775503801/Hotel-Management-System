FROM python:3.13-slim

WORKDIR /app

# Install system dependencies for Postgres and other libs
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Create a non-privileged user to run the app
RUN groupadd -r hotelgroup && useradd -r -g hotelgroup hoteluser

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Create app directory and set ownership
WORKDIR /app
COPY . .

# Setup entrypoint script
RUN chmod +x scripts/entrypoint.sh && chown hoteluser:hotelgroup scripts/entrypoint.sh
RUN chown -R hoteluser:hotelgroup /app

# Switch to non-root user
USER hoteluser

EXPOSE 5000

# Use entrypoint script to handle startup logic
ENTRYPOINT ["scripts/entrypoint.sh"]

# Default command
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "run:app"]
