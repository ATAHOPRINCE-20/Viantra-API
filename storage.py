import json
import os
import uuid
from datetime import datetime

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("Warning: python-dotenv not installed. Environment variables must be set manually.")

FILE_PATH = "Data/assessments.json"

# Supabase configuration
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

supabase: Client = None
try:
    from supabase import create_client, Client
    if SUPABASE_URL and SUPABASE_KEY:
        try:
            supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
        except Exception as e:
            print(f"Failed to initialize Supabase client: {e}")
except ImportError:
    print("Warning: supabase library not installed. Supabase integration disabled.")


def load_data():
    if not os.path.exists(FILE_PATH):
        return []

    with open(FILE_PATH, "r") as f:
        return json.load(f)


def save_data(data):
    # Ensure directory exists
    os.makedirs(os.path.dirname(FILE_PATH), exist_ok=True)
    with open(FILE_PATH, "w") as f:
        json.dump(data, f, indent=4)


def save_assessment(user_id, answers, result):

    data = load_data()

    record = {
        "id": str(uuid.uuid4()),
        "user_id": user_id,
        "timestamp": datetime.utcnow().isoformat(),
        "answers": answers,
        "score": result.score,
        "risk_tier": result.risk_tier,
        "q10_override": result.q10_override
    }

    # Save to local JSON as backup
    data.append(record)
    save_data(data)

    # Save to Supabase
    if supabase:
        try:
            response = supabase.table("assessments").insert(record).execute()
            if hasattr(response, 'data') and len(response.data) > 0:
                print(f"Successfully saved to Supabase. ID: {record['id']}")
            else:
                print(f"Warning: Supabase insertion returned no data. Response: {response}")
        except Exception as e:
            print(f"Error saving to Supabase: {e}")
            # Optional: Log the exact error type for better debugging
            import traceback
            traceback.print_exc()
    else:
        print("Supabase client not initialized. Record saved locally only.")
        if not SUPABASE_URL or not SUPABASE_KEY:
            print("Reason: SUPABASE_URL or SUPABASE_KEY environment variables are missing.")

    return record