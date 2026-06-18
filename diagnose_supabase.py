import os
import sys
from dotenv import load_dotenv

def check_supabase():
    print("--- Supabase Connection Diagnostic ---")
    
    # 1. Check .env file
    if os.path.exists(".env"):
        print("[✓] .env file found.")
    else:
        print("[✗] .env file NOT found. Create a .env file with your SUPABASE_URL and SUPABASE_KEY.")
        return

    # 2. Load environment variables
    load_dotenv()
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_KEY")

    if url:
        print(f"[✓] SUPABASE_URL found: {url[:20]}...")
    else:
        print("[✗] SUPABASE_URL missing from .env")
        
    if key:
        print(f"[✓] SUPABASE_KEY found: {key[:10]}...")
    else:
        print("[✗] SUPABASE_KEY missing from .env")

    if not url or not key:
        return

    # 3. Try to initialize client
    try:
        from supabase import create_client
        supabase = create_client(url, key)
        print("[✓] Supabase client initialized.")
    except Exception as e:
        print(f"[✗] Failed to initialize Supabase client: {e}")
        return

    # 4. Try to query the table
    try:
        # Just check if the table exists by doing a limit 0 select
        supabase.table("assessments").select("*").limit(0).execute()
        print("[✓] Successfully connected to 'assessments' table.")
    except Exception as e:
        print(f"[✗] Failed to connect to 'assessments' table: {e}")
        print("    Ensure you have run the SQL in schema.sql in your Supabase SQL Editor.")

if __name__ == "__main__":
    check_supabase()
