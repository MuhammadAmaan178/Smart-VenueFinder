import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app
from flask import json

def run_tests():
    print("🚀 Starting Comprehensive Backend Verification...")
    client = app.test_client()
    
    # Storage for dynamic IDs
    ctx = {
        'admin_token': None,
        'owner_token': None,
        'owner_user_id': None,
        'owner_id': None,
        'venue_id': None,
        'booking_id': None,
        'payment_id': None
    }

    # ========================================================================
    # 1. AUTHENTICATION
    # ========================================================================
    print("\n🔹 1. Authentication")
    
    # Login Admin
    resp = client.post('/api/auth/login', json={
        'email': 'admin@venuebook.com',
        'password': 'adminpassword'
    })
    if resp.status_code == 200:
        ctx['admin_token'] = resp.json['token']
        print(f"✅ Admin Login: OK")
    else:
        print(f"❌ Admin Login: FAILED ({resp.status_code}) - {resp.json}")
        return

    # Login Owner
    resp = client.post('/api/auth/login', json={
        'email': 'sana.sheikh@royalhallsPK.com',
        'password': 'owner@123'
    })
    if resp.status_code == 200:
        ctx['owner_token'] = resp.json['token']
        ctx['owner_user_id'] = resp.json['user']['user_id']
        ctx['owner_id'] = resp.json['user']['owner_id']
        print(f"✅ Owner Login: OK (Owner ID: {ctx['owner_id']})")
    else:
        print(f"❌ Owner Login: FAILED ({resp.status_code}) - {resp.json}")
        return

    # Headers
    admin_headers = {'Authorization': f"Bearer {ctx['admin_token']}"}
    owner_headers = {'Authorization': f"Bearer {ctx['owner_token']}"}

    # ========================================================================
    # 2. ADMIN PANEL ROUTES
    # ========================================================================
    print("\n🔹 2. Admin Panel Routes")
    admin_routes = [
        ('/api/admin/dashboard', 'GET'),
        ('/api/admin/users', 'GET'),
        (f'/api/admin/users/{ctx["owner_user_id"]}', 'GET'),
        ('/api/admin/owners', 'GET'),
        (f'/api/admin/owners/{ctx["owner_id"]}', 'GET'),
        ('/api/admin/venues', 'GET'),
        ('/api/admin/bookings', 'GET'),
        ('/api/admin/payments', 'GET'),
        ('/api/admin/logs', 'GET'),
        ('/api/admin/reviews', 'GET'),
        ('/api/admin/analytics', 'GET'),
    ]

    for route, method in admin_routes:
        try:
            r = client.open(route, method=method, headers=admin_headers)
            if r.status_code == 200:
                print(f"✅ {method} {route.split('/')[-1]}: OK")
                
                # Capture IDs for later use
                if 'venues' in route and not ctx['venue_id']:
                     data = r.json
                     if 'venues' in data and data['venues']:
                         ctx['venue_id'] = data['venues'][0]['venue_id']
                         print(f"   PLEASE NOTE: Captured Venue ID {ctx['venue_id']}")
                
                if 'bookings' in route and not ctx['booking_id']:
                     data = r.json
                     if 'bookings' in data and data['bookings']:
                         ctx['booking_id'] = data['bookings'][0]['booking_id']
                         print(f"   PLEASE NOTE: Captured Booking ID {ctx['booking_id']}")

            else:
                print(f"❌ {method} {route}: FAILED ({r.status_code})")
                try: print(f"   Error: {r.json}")
                except: print(f"   Body: {r.text}")
        except Exception as e:
            print(f"❌ {method} {route}: CRASHED {e}")

    # Admin PUT routes (Expect 400 or 200)
    print("   Testing Admin PUT/Actions (Expect 400 if body missing)...")
    if ctx['owner_id']:
         r = client.put(f'/api/admin/owners/{ctx["owner_id"]}/verify', headers=admin_headers) 
         # Might succeed or fail depending on logic, but shouldn't 500
         print(f"   PUT Owner Verify: Code {r.status_code} (OK if not 500)")
         
    if ctx['venue_id']:
         r = client.put(f'/api/admin/venues/{ctx["venue_id"]}/approve', headers=admin_headers)
         print(f"   PUT Venue Approve: Code {r.status_code} (OK if not 500)")

    # ========================================================================
    # 3. OWNER PANEL ROUTES
    # ========================================================================
    print("\n🔹 3. Owner Panel Routes")
    owner_routes = [
        (f'/api/owner/{ctx["owner_id"]}/dashboard', 'GET'),
        (f'/api/owner/{ctx["owner_id"]}/analytics', 'GET'),
        (f'/api/owner/{ctx["owner_id"]}/venues', 'GET'),
        (f'/api/owner/{ctx["owner_id"]}/bookings', 'GET'),
        (f'/api/owner/{ctx["owner_id"]}/payments', 'GET'),
        (f'/api/owner/{ctx["owner_id"]}/reviews', 'GET'),
        (f'/api/owner/{ctx["owner_id"]}/profile', 'GET'),
    ]

    for route, method in owner_routes:
        try:
            r = client.open(route, method=method, headers=owner_headers)
            if r.status_code == 200:
                print(f"✅ {method} {route.split('/')[-1]}: OK")
            else:
                print(f"❌ {method} {route}: FAILED ({r.status_code})")
                try: print(f"   Error: {r.json}")
                except: print(f"   Body: {r.text}")
        except Exception as e:
            print(f"❌ {method} {route}: CRASHED {e}")
            
    # Owner Specific Objects
    if ctx['venue_id']:
        r = client.get(f'/api/owner/{ctx["owner_id"]}/venues/{ctx["venue_id"]}', headers=owner_headers)
        print(f"✅ GET Venue Details: {r.status_code}")
    
    if ctx['booking_id']:
        r = client.get(f'/api/owner/{ctx["owner_id"]}/bookings/{ctx["booking_id"]}', headers=owner_headers)
        print(f"✅ GET Booking Details: {r.status_code}")

    # ========================================================================
    # 4. USER ROUTES (Using Owner as User)
    # ========================================================================
    print("\n🔹 4. User Routes")
    user_id = ctx['owner_user_id']
    user_routes = [
        (f'/api/users/{user_id}/profile', 'GET'),
        (f'/api/users/{user_id}/bookings', 'GET'),
        (f'/api/users/{user_id}/conversations', 'GET'),
        (f'/api/users/{user_id}/notifications', 'GET'),
    ]
    
    for route, method in user_routes:
        r = client.open(route, method=method, headers=owner_headers)
        if r.status_code == 200:
             print(f"✅ {method} {route.split('/')[-1]}: OK")
             if 'profile' in route:
                 print(f"   PROFILE RESPONSE: {json.dumps(r.json, indent=2)}")
        else:
             print(f"❌ {method} {route}: FAILED ({r.status_code})")
             try: print(f"   Error: {r.json}")
             except: print(f"   Body: {r.text}")

    # ========================================================================
    # 5. PUBLIC VENUES ROUTES
    # ========================================================================
    print("\n🔹 5. Public Routes")
    public_routes = [
        ('/api/venues', 'GET'),
        ('/api/venues/stats/public', 'GET'),
        ('/api/venues/filters', 'GET'),
        ('/api/venues/reviews/recent', 'GET')
    ]
    if ctx['venue_id']:
        public_routes.append((f'/api/venues/{ctx["venue_id"]}', 'GET'))
        public_routes.append((f'/api/venues/{ctx["venue_id"]}/booking-data', 'GET'))

    for route, method in public_routes:
        r = client.open(route, method=method) # No headers
        if r.status_code == 200:
             print(f"✅ {method} {route.split('/')[-1]}: OK")
        else:
             print(f"❌ {method} {route}: FAILED ({r.status_code})")
             try: print(f"   Error: {r.json}")
             except: print(f"   Body: {r.text}")

    # ========================================================================
    # 6. POST/PUT VALIDATION (Expect 400, NOT 500)
    # ========================================================================
    print("\n🔹 6. Validation Checks (Expect 400 Bad Request)")
    
    # Test Signup with bad data
    r = client.post('/api/auth/signup', json={})
    print(f"   POST /signup (Empty): {r.status_code} (Expect 400)")
    
    # Test Create Venue (Missing Data)
    if ctx['owner_id']:
        r = client.post(f'/api/owner/{ctx["owner_id"]}/venues', headers=owner_headers, data={})
        print(f"   POST /venues (Empty): {r.status_code} (Expect 400/500? Ideally 400)")
        if r.status_code == 500:
            print("   ⚠️ WARNING: 500 Error on Empty Venue Create - Should handle gracefully")

    # Test AI Ask
    r = client.post('/api/ai/ask', json={}) # Missing prompt
    print(f"   POST /ai/ask (Empty): {r.status_code} (Expect 400 or 500)")

    print("\n🚀 Verification Complete!")

if __name__ == "__main__":
    run_tests()
