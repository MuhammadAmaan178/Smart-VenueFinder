from app import app
import json

def verify_panels():
    print("🕵️‍♂️ Verifying Admin and Owner Panels...")
    client = app.test_client()
    
    # 1. Login Admin
    print("\n[Admin Login] admin@venuebook.com")
    resp = client.post('/api/auth/login', json={
        'email': 'admin@venuebook.com',
        'password': 'adminpassword'
    })
    
    if resp.status_code != 200:
        print(f"❌ Admin Login Failed: {resp.status_code} - {resp.data}")
        return
        
    admin_token = resp.json['token']
    admin_headers = {'Authorization': f'Bearer {admin_token}'}
    print("✅ Admin Logged In!")
    
    # 2. Login Owner
    print("\n[Owner Login] sana.sheikh@royalhallsPK.com")
    resp = client.post('/api/auth/login', json={
        'email': 'sana.sheikh@royalhallsPK.com',
        'password': 'owner@123'
    })
    
    if resp.status_code != 200:
        print(f"❌ Owner Login Failed: {resp.status_code} - {resp.data}")
        # Proceed with Admin specific checks anyway?
        owner_token = None
    else:
        owner_token = resp.json['token']
        print("✅ Owner Logged In!")

    # 3. Check Admin Routes
    admin_routes = [
        ('/api/admin/dashboard', 'Dashboard'),
        ('/api/admin/users', 'Users List'),
        ('/api/admin/owners', 'Owners List'),
        ('/api/admin/venues', 'Venues List'),
        ('/api/admin/bookings', 'Bookings List')
    ]
    
    print("\n--- Testing Admin Panel ---")
    for route, label in admin_routes:
        try:
            r = client.get(route, headers=admin_headers)
            status = r.status_code
            if status == 200:
                print(f"✅ {label}: OK (200)")
                # print(f"   Data: {str(r.json)[:100]}...")
            else:
                print(f"❌ {label}: FAILED ({status})")
                print(f"   Error: {r.json}")
        except Exception as e:
             print(f"❌ {label}: Exception {e}")

    # 4. Check Owner Routes
    if owner_token:
        # Extract IDs from login response
        user_data = resp.json['user']
        owner_id = user_data['owner_id']
        user_id = user_data['user_id']
        print(f"   [Debug] Owner ID: {owner_id}, User ID: {user_id}")

        owner_headers = {'Authorization': f'Bearer {owner_token}'}
        
        # Note: Profile is likely under /api/users
        owner_routes = [
            (f'/api/owner/{owner_id}/dashboard', 'Dashboard'),
            (f'/api/owner/{owner_id}/venues', 'My Venues'), 
            (f'/api/owner/{owner_id}/bookings', 'My Bookings'),
            (f'/api/users/{user_id}/profile', 'Profile'),
        ]
        
        print("\n--- Testing Owner Panel ---")
        for route, label in owner_routes:
            try:
                r = client.get(route, headers=owner_headers)
                status = r.status_code
                if status == 200:
                    print(f"✅ {label}: OK (200)")
                else:
                    print(f"❌ {label}: FAILED ({status})")
                    print(f"   Error: {r.json}")
            except Exception as e:
                 print(f"❌ {label}: Exception {e}")

if __name__ == "__main__":
    verify_panels()
