import os
import secrets

def add_secret_key():
    env_path = '.env'
    key = secrets.token_hex(32)
    line = f"\nFLASK_SECRET_KEY={key}\n"
    
    # Check if exists
    exists = False
    with open(env_path, 'r') as f:
        content = f.read()
        if 'FLASK_SECRET_KEY=' in content:
            exists = True
            
    if not exists:
        with open(env_path, 'a') as f:
            f.write(line)
        print("✅ Added FLASK_SECRET_KEY to .env")
    else:
        print("⚠️ FLASK_SECRET_KEY already exists (but maybe not loaded?)")

if __name__ == "__main__":
    add_secret_key()
