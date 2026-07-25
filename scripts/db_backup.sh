#!/bin/bash
# Secure Database Backup Script - سكربت نسخ احتياطي آمن لقاعدة البيانات
# Developed for: Secure Hotel Management System

# Configuration
BACKUP_DIR="/app/backups"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
DB_NAME=${POSTGRES_DB:-"hotel_db"}
DB_USER=${POSTGRES_USER:-"user"}
BACKUP_FILE="$BACKUP_DIR/${DB_NAME}_backup_$TIMESTAMP.sql"

# Create backup directory if it doesn't exist
mkdir -p $BACKUP_DIR

echo "[$(date)] Starting secure database backup..."

# Perform backup using pg_dump
# Note: Password should be provided via .pgpass or PGPASSWORD env var in a secure environment
pg_dump -h db -U $DB_USER $DB_NAME > $BACKUP_FILE

if [ $? -eq 0 ]; then
    echo "[$(date)] Backup successful: $BACKUP_FILE"
    
    # Compress the backup
    gzip $BACKUP_FILE
    echo "[$(date)] Backup compressed: ${BACKUP_FILE}.gz"
    
    # Set restrictive permissions (Read/Write for owner only)
    chmod 600 "${BACKUP_FILE}.gz"
    
    # Retain only last 7 days of backups
    find $BACKUP_DIR -type f -name "*.gz" -mtime +7 -delete
    echo "[$(date)] Old backups (older than 7 days) cleaned up."
else
    echo "[$(date)] ERROR: Backup failed!"
    exit 1
fi
