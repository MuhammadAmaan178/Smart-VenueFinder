from app import app
from utils.db import get_db_connection
import os

def deploy_schema():
    print("🚀 Deploying schema to Supabase...")
    
    schema_path = os.path.join(os.path.dirname(__file__), 'schema_postgres.sql')
    
    try:
        with open(schema_path, 'r', encoding='utf-8') as f:
            schema_sql = f.read()
            
        with app.app_context():
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Execute the schema
            # We assume the schema file contains multiple statements separated by ;
            # psycopg execute() can often handle this, or we might need to split.
            # But schema_postgres.sql is a big dump.
            
            print("📦 executing SQL...")
            cursor.execute(schema_sql)
            conn.commit()
            
            cursor.close()
            conn.close()
            
        print("✅ Schema deployed successfully!")
        
    except Exception as e:
        print(f"❌ Error deploying schema: {e}")

if __name__ == "__main__":
    deploy_schema()
