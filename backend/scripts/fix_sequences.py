from app import app
from utils.db import get_db_connection

def fix_sequences():
    print("🔧 Fixing Database Sequences (Robust Mode)...")
    
    tables_pk = {
        'users': 'user_id',
        'venues': 'venue_id',
        'bookings': 'booking_id',
        'owners': 'owner_id',
        'notifications': 'notification_id',
        'logs': 'log_id',
        'venue_images': 'image_id',
        'venue_facilities': 'facility_id',
        'venue_reviews': 'review_id',
        'conversations': 'conversation_id',
        'messages': 'message_id'
        # Add others if needed
    }
    
    with app.app_context():
        try:
            conn = get_db_connection()
            conn.autocommit = True
            cursor = conn.cursor()
            
            for table, pk in tables_pk.items():
                try:
                    # Use Postgres built-in function to find sequence and set it
                    query = f"""
                        SELECT setval(
                            pg_get_serial_sequence('{table}', '{pk}'),
                            COALESCE((SELECT MAX({pk}) FROM {table}), 0) + 1,
                            false
                        )
                    """
                    cursor.execute(query)
                    print(f"✅ Fixed sequence for {table}")
                    
                except Exception as e:
                    print(f"⚠️ Error {table}: {e}")
            
            conn.close()
            print("🚀 Sequences Fixed!")
            
        except Exception as e:
            print(f"❌ Global Error: {e}")

if __name__ == "__main__":
    fix_sequences()
