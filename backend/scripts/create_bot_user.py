from app import app
from utils.db import get_db_connection
import bcrypt

def create_bot_user():
    print("Connecting to database...")
    try:
        with app.app_context():
            conn = get_db_connection()
            cursor = conn.cursor()

            # Check if bot already exists
            cursor.execute("SELECT * FROM users WHERE email = 'bot@venuefinder.com'")
            bot = cursor.fetchone()

            if bot:
                print("VenueBot already exists.")
                print(f"Bot ID: {bot['user_id']}")
                if bot['user_id'] != 4:
                    print("WARNING: Bot ID is not 4 as expected!")
            else:
                print("Creating VenueBot user...")
                # Create bot user
                password = 'bot_secret_password'
                hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
                
                query = """
                    INSERT INTO users (user_id, name, email, password, role, phone, created_at)
                    VALUES (4, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
                """
                
                cursor.execute(query, ('VenueBot 🤖', 'bot@venuefinder.com', hashed_password, 'admin', '0000000000'))
                conn.commit()
                print("VenueBot created successfully!")
                
                # Get the new ID
                cursor.execute("SELECT user_id FROM users WHERE email = 'bot@venuefinder.com'")
                new_bot = cursor.fetchone()
                print(f"New Bot ID: {new_bot['user_id']}")

            cursor.close()
            conn.close()

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    create_bot_user()
