from app import app
from utils.db import get_db_connection
import bcrypt
import time

def patch_admin():
    print("🛠️ Patching Database for Admin Panel...")
    
    with app.app_context():
        try:
            conn = get_db_connection()
            conn.autocommit = True
            cursor = conn.cursor()
            
            # 1. Add 'status' column to users if not exists
            try:
                print("Checking 'status' column in users...")
                cursor.execute("ALTER TABLE users ADD COLUMN status VARCHAR(20) DEFAULT 'active'")
                print("✅ Added 'status' column to users table.")
            except Exception as e:
                if "DuplicateColumn" in str(e) or "already exists" in str(e):
                     print("✅ 'status' column already exists.")
                else:
                     print(f"⚠️ Note on column add: {e}")

            # 2. Create Admin User
            email = "admin@venuebook.com"
            password = "adminpassword"
            name = "Super Admin"
            hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            
            # Check exist
            cursor.execute("SELECT user_id FROM users WHERE email = %s", (email,))
            if cursor.fetchone():
                print("✅ Admin user already exists.")
            else:
                print("Creating Admin User...")
                cursor.execute("""
                    INSERT INTO users (name, email, password, role, phone, created_at, status)
                    VALUES (%s, %s, %s, 'admin', '0000000000', CURRENT_TIMESTAMP, 'active')
                """, (name, email, hashed))
                print("✅ Admin user created! (Email: admin@venuebook.com / Pass: adminpassword)")
                
            conn.close()
            print("🚀 Patch Complete!")
            
        except Exception as e:
            print(f"❌ Error patching: {e}")

if __name__ == "__main__":
    patch_admin()
