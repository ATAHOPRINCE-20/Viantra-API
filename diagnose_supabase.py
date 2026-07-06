import os
from dotenv import load_dotenv
from supabase import create_client

print("--- Supabase Connection Diagnostic ---")
load_dotenv()

raw_url = os.environ.get("SUPABASE_URL", "").strip().strip('"').strip("'").rstrip("/")
supabase_key = os.environ.get("SUPABASE_KEY", "").strip().strip('"').strip("'")

# Enforce https:// prefix automatically if it's missing
if raw_url and not raw_url.startswith("http://") and not raw_url.startswith("https://"):
    supabase_url = f"https://{raw_url}"
else:
    supabase_url = raw_url

print(f"[?] Cleaned URL: {supabase_url}")
print(f"[?] Cleaned KEY: {supabase_key[:15]}...")

try:
    supabase = create_client(supabase_url, supabase_key)
    print("🚀 SUCCESS: Supabase client initialized perfectly!")

    # Test an actual ping to your table
    res = supabase.table("assessments").select("*").limit(1).execute()
    print("✅ DATABASE CONNECTED: Successfully queried 'assessments' table.")

except Exception as e:
    print(f"❌ Failed to initialize Supabase client: {e}")