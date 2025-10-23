from supabase import Client
import logging


def get_or_create_chat(supabase: Client, user_id: str) -> dict | None:
    try:
        res = (
            supabase.table("chats")
            .select("id")
            .eq("user_id", user_id)
            .order("created_at", desc=True)
            .limit(1)
            .single()
            .execute()
        )
        if res.data:
            return res.data
    except Exception as e:
        if "PGRST116" not in str(e):
            logging.exception(f"Error fetching chat session: {e}")
    try:
        res = (
            supabase.table("chats")
            .insert({"user_id": user_id, "title": "New Chat"})
            .select("id")
            .single()
            .execute()
        )
        return res.data if res.data else None
    except Exception as e:
        logging.exception(f"Error creating chat session: {e}")
        return None


def log_message(supabase: Client, **kwargs):
    metadata_keys = ["source", "intent", "language", "model_name"]
    metadata = {
        key: kwargs.get(key) for key in metadata_keys if kwargs.get(key) is not None
    }
    insert_data = {
        "chat_id": kwargs.get("chat_id"),
        "sender": kwargs.get("role"),
        "content": kwargs.get("text"),
        "metadata": metadata if metadata else None,
    }
    insert_data = {k: v for k, v in insert_data.items() if v is not None}
    try:
        return supabase.table("messages").insert(insert_data).execute()
    except Exception as e:
        logging.exception(f"Error logging message: {e}")
        return None


def log_intent(supabase: Client, chat_id: str, user_id: str, intent: str, query: str):
    pass


def get_faqs(supabase: Client, query: str, model_name: str | None) -> list:
    try:
        rpc_params = {"query": query}
        if model_name:
            rpc_params["model_filter"] = model_name
        res = supabase.rpc("search_faqs", rpc_params).execute()
        return res.data if res.data else []
    except Exception as e:
        if "does not exist" in str(e):
            logging.warning("search_faqs RPC function not found. Skipping FAQ search.")
        else:
            logging.exception(f"Error searching FAQs: {e}")
        return []


def get_specs(supabase: Client, model_name: str) -> dict | None:
    try:
        res = (
            supabase.table("specs")
            .select("specs_json")
            .ilike("model_name", f"%{model_name}%")
            .limit(1)
            .single()
            .execute()
        )
        return res.data.get("specs_json") if res.data else None
    except Exception as e:
        if "does not exist" in str(e) or "PGRST205" in str(e):
            logging.warning("'specs' table not found. Skipping specs search.")
        else:
            logging.exception(f"Error getting specs: {e}")
        return None