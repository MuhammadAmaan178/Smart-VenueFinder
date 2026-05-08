from app import app
from utils.db import get_db_connection
import os
import sys

def deploy_schema():
    print("🚀 Deploying schema to Supabase...")
    
    # Check if DATABASE_URL is loaded
    db_url = app.config.get('DATABASE_URL')
    print(f"DEBUG: DATABASE_URL loaded: {'Yes' if db_url else 'No'}")
    
    if db_url:
        # Mask password for printing
        try:
            from urllib.parse import urlparse
            parsed = urlparse(db_url)
            print(f"DEBUG: Scheme: {parsed.scheme}")
            print(f"DEBUG: Host: {parsed.hostname}")
            print(f"DEBUG: Port: {parsed.port}")
            print(f"DEBUG: Path: {parsed.path}")
        except Exception as e:
            print(f"DEBUG: Could not parse URL: {e}")

    schema_path = os.path.join(os.path.dirname(__file__), 'schema_postgres.sql')
    
    try:
        with open(schema_path, 'r', encoding='utf-8') as f:
            schema_sql = f.read()
            
        with app.app_context():
            conn = get_db_connection()
            # Set autocommit to True to handle multiple statements if needed, 
            # though execute() usually handles blocks. 
            # Psycopg3 is stricter about transactions.
            conn.autocommit = True
            
            cursor = conn.cursor()
            
            print("📦 Executing SQL schema...")
            # Execute the entire script
            cursor.execute(schema_sql)
            
            # Commit is implied by autocommit or we can do it explicitly if autocommit is False
            # but we set it to True.
            
            cursor.close()
            conn.close()
            
        print("✅ Schema deployed successfully! Tables created.")
        
    except Exception as e:
        print(f"❌ Error deploying schema: {e}")
        # Print more details if it's a psycopg error
        if hasattr(e, 'diag'):
            print(f"Diagnostics: {e.diag.message_primary}")

if __name__ == "__main__":
    deploy_schema()
