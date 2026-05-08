"""
Database connection utilities.

Provides helper functions for establishing and managing database connections.
"""
import psycopg
from psycopg.rows import dict_row
from flask import current_app
from urllib.parse import urlparse
import os
import socket


def get_db_connection():
    """
    Create and return a PostgreSQL database connection using Supabase configuration.
    
    Returns:
        psycopg.Connection: A database connection object with dict_row cursor.
    """
    # 1. Preferred: Use full connection string from env (handles poolers/regions automatically)
    if current_app.config.get('DATABASE_URL'):
        try:
            return psycopg.connect(
                current_app.config['DATABASE_URL'],
                row_factory=dict_row,
                autocommit=True, # Recommended for some poolers
                prepare_threshold=None 
            )
        except Exception as e:
            print(f"DEBUG: Connection failed using DATABASE_URL: {e}")
            # Fall through to manual construction if this fails
    
    # ... existing logic ...
    # ... existing logic ...
    # Parse Supabase URL to extract connection details
    supabase_url = current_app.config.get('SUPABASE_URL')
    
    if not supabase_url:
        print("[ERROR] SUPABASE_URL is missing from environment variables.")
        raise ValueError("Missing Configuration: SUPABASE_URL not set.")

    # Extract project reference from Supabase URL
    parsed = urlparse(supabase_url)
    host = parsed.hostname
    project_ref = host.split('.')[0] if host else ''
    
    if not project_ref:
         print(f"[ERROR] Could not parse project ref from SUPABASE_URL: {supabase_url}")
         raise ValueError(f"Invalid SUPABASE_URL: {supabase_url}")
    
    # Standard direct connection
    db_host = f"db.{project_ref}.supabase.co"
    
    # Get database password
    db_password = os.environ.get('SUPABASE_DB_PASSWORD', current_app.config['SUPABASE_KEY'])
    
    connection = psycopg.connect(
        host=db_host,
        port=5432,
        dbname="postgres",
        user="postgres",
        password=db_password,
        row_factory=dict_row
    )
    
    return connection
