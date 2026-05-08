from app import app
from utils.db import get_db_connection
import bcrypt
from datetime import date, timedelta

def seed_verification_data():
    print("🌱 Seeding Verification Data...")
    
    with app.app_context():
        try:
            conn = get_db_connection()
            conn.autocommit = True
            cursor = conn.cursor()
            
            # 1. Create Owner User (sana.sheikh@royalhallsPK.com)
            email = "sana.sheikh@royalhallsPK.com"
            password = "owner@123"
            name = "Sana Sheikh"
            hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            
            cursor.execute("SELECT user_id FROM users WHERE email = %s", (email,))
            existing = cursor.fetchone()
            
            user_id = None
            if existing:
                print(f"User {email} already exists.")
                user_id = existing['user_id']
                # Ensure role is owner
                cursor.execute("UPDATE users SET role = 'owner' WHERE user_id = %s", (user_id,))
            else:
                cursor.execute("""
                    INSERT INTO users (name, email, password, role, phone, created_at, status)
                    VALUES (%s, %s, %s, 'owner', '03001234567', CURRENT_TIMESTAMP, 'active')
                    RETURNING user_id
                """, (name, email, hashed, ))
                user_id = cursor.fetchone()['user_id']
                print(f"Created User: {email} (ID: {user_id})")

            # 2. Create Owner Profile
            cursor.execute("SELECT owner_id FROM owners WHERE user_id = %s", (user_id,))
            existing_owner = cursor.fetchone()
            
            owner_id = None
            if existing_owner:
                owner_id = existing_owner['owner_id']
                print("Owner profile already exists.")
            else:
                cursor.execute("""
                    INSERT INTO owners (user_id, business_name, cnic, verification_status, joined_at)
                    VALUES (%s, 'Royal Halls PK', '42101-1234567-1', 'verified', CURRENT_TIMESTAMP)
                    RETURNING owner_id
                """, (user_id,))
                owner_id = cursor.fetchone()['owner_id']
                print(f"Created Owner Profile (ID: {owner_id})")
                
            # 3. Create a Venue
            cursor.execute("SELECT venue_id FROM venues WHERE owner_id = %s", (owner_id,))
            existing_venue = cursor.fetchone()
            
            venue_id = None
            if existing_venue:
                venue_id = existing_venue['venue_id']
                print("Venue already exists.")
            else:
                cursor.execute("""
                    INSERT INTO venues (owner_id, name, type, address, city, capacity, base_price, rating, status, created_at)
                    VALUES (%s, 'Grand Royal Hall', 'Wedding Hall', '123 Main St', 'Karachi', 500, 150000.00, 4.8, 'active', CURRENT_TIMESTAMP)
                    RETURNING venue_id
                """, (owner_id,))
                venue_id = cursor.fetchone()['venue_id']
                print(f"Created Venue (ID: {venue_id})")
                
            # 4. Create a Booking (so Admin/Owner dashboard has data)
            cursor.execute("SELECT booking_id FROM bookings WHERE venue_id = %s LIMIT 1", (venue_id,))
            if not cursor.fetchone():
                event_date = date.today() + timedelta(days=10)
                cursor.execute("""
                    INSERT INTO bookings (user_id, venue_id, event_date, slot, event_type, total_price, status, created_at)
                    VALUES (%s, %s, %s, 'evening', 'Wedding', 150000.00, 'confirmed', CURRENT_TIMESTAMP)
                    RETURNING booking_id
                """, (user_id, venue_id, event_date)) # Owner booking their own venue for test? Ideally different user but this works for count.
                bid = cursor.fetchone()['booking_id']
                
                # Add payment so revenue shows up
                cursor.execute("""
                    INSERT INTO booking_payments (booking_id, amount, method, payment_status, payment_date)
                    VALUES (%s, 150000.00, 'cash', 'completed', CURRENT_TIMESTAMP)
                """, (bid,))
                print(f"Created Booking (ID: {bid}) with Payment")
                
            conn.close()
            print("✅ Seeding Complete!")
            
        except Exception as e:
            print(f"❌ Error seeding: {e}")

if __name__ == "__main__":
    seed_verification_data()
