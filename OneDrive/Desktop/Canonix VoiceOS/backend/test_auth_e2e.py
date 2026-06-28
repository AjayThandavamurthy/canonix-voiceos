import sys
import httpx
import time

# Credentials
SUPABASE_URL = "https://ulnrlznmjrelmabsgvik.supabase.co"
ANON_KEY = "sb_publishable_irMNJojpYtU3KKAr2yZHvQ_5kUgIC3q"
BACKEND_URL = "http://localhost:8000"

def test_signup(email, password):
    print(f"[*] Testing Signup for {email}...")
    url = f"{SUPABASE_URL}/auth/v1/signup"
    headers = {
        "apikey": ANON_KEY,
        "Content-Type": "application/json"
    }
    data = {
        "email": email,
        "password": password
    }
    response = httpx.post(url, headers=headers, json=data)
    if response.status_code in (200, 201):
        print("[+] Signup Successful! Response:")
        print(response.json())
        return True
    else:
        print(f"[-] Signup Failed ({response.status_code}): {response.text}")
        return False

def test_login(email, password):
    print(f"[*] Testing Login for {email}...")
    url = f"{SUPABASE_URL}/auth/v1/token?grant_type=password"
    headers = {
        "apikey": ANON_KEY,
        "Content-Type": "application/json"
    }
    data = {
        "email": email,
        "password": password
    }
    response = httpx.post(url, headers=headers, json=data)
    if response.status_code == 200:
        print("[+] Login Successful!")
        token_data = response.json()
        access_token = token_data.get("access_token")
        return access_token
    elif response.status_code == 400 and "Email not confirmed" in response.text:
        print("[-] Login failed because email is not confirmed.")
        print("[!] ACTION REQUIRED: Please log in to your Supabase Console at https://supabase.com")
        print(f"[!] Navigate to Authentication -> Users, find '{email}', click the '...' menu, and click 'Confirm User'.")
        return "unconfirmed"
    else:
        print(f"[-] Login Failed ({response.status_code}): {response.text}")
        return None

def test_backend_auth(access_token):
    print("[*] Testing Backend JWT Verification on /api/v1/me...")
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    response = httpx.get(f"{BACKEND_URL}/api/v1/me", headers=headers)
    if response.status_code == 200:
        print("[+] Backend Auth Verification Successful! Response:")
        print(response.json())
        return True
    else:
        print(f"[-] Backend Auth Failed ({response.status_code}): {response.text}")
        return False

if __name__ == "__main__":
    email = f"testuser_{int(time.time())}@example.com"
    password = "TestPassword123!"

    print("=========================================")
    print("      Canonix VoiceOS Auth Test          ")
    print("=========================================")
    
    # 1. Sign Up
    if not test_signup(email, password):
        sys.exit(1)

    print("\n-----------------------------------------")
    print("Please confirm the user in your Supabase Console.")
    print("-----------------------------------------")
    
    # 2. Wait and Retry Login
    retries = 10
    access_token = None
    for i in range(retries):
        status = test_login(email, password)
        if isinstance(status, str) and status == "unconfirmed":
            print(f"[*] Retry {i+1}/{retries}: Waiting 15 seconds for user confirmation...")
            time.sleep(15)
        elif status:
            access_token = status
            break
        else:
            print("[-] Login failed unexpectedly.")
            sys.exit(1)

    if not access_token:
        print("[-] Verification timed out or failed. Please run the script again after confirming the user.")
        sys.exit(1)

    # 3. Test Backend JWT verification
    print("\n-----------------------------------------")
    if test_backend_auth(access_token):
        print("\n[SUCCESS] Authentication vertical slice is fully working and verified!")
    else:
        print("\n[FAILURE] Backend verification failed.")
        sys.exit(1)
