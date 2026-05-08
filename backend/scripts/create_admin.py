from app import app
from utils.db import get_db_connection
import bcrypt

def create_admin():
    email = "admin@venuebook.com"
    password = "adminpassword"
    name = "Super Admin"
    
    # Hash password (using same logic as auth.py)
    # Using bcrypt
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    print(f"Creating Admin User: {email} / {password}")
    
    with app.app_context():
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Check if exists
            cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
            if cursor.fetchone():
                print("Admin user already exists!")
                return

            # Insert
            # Role 'admin' must exist in roles check or just string?
            # Looking at schema, role is likely a string or enum.
            # Assuming 'admin' is valid role.
            
            cursor.execute("""
                INSERT INTO users (name, email, password, role, phone, created_at)
                VALUES (%s, %s, %s, 'admin', '0000000000', CURRENT_TIMESTAMP)
                RETURNING id
            """, (name, email, hashed))
            
            user_id = cursor.fetchone()['id']
            conn.commit()
            
            print(f"✅ Admin created! ID: {user_id}")
            conn.close()
            
        except Exception as e:
            print(f"❌ Error creating admin: {e}")

if __name__ == "__main__":
    create_admin()
