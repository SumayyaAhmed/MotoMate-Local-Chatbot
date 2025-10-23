import os
from supabase import create_client, Client
from dotenv import load_dotenv
import logging

load_dotenv()


def get_supabase_client() -> Client | None:
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_KEY")
    if not url or not key:
        print("Error: Supabase URL or Key not found in environment variables.")
        return None
    try:
        supabase = create_client(url, key)
        return supabase
    except Exception as e:
        logging.exception(f"Error creating Supabase client: {e}")
        return None