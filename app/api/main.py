from fastapi import FastAPI, Depends, HTTPException, status, Body
from fastapi.middleware.cors import CORSMiddleware
from supabase import Client
from app.utils.supabase import get_supabase_client
from app.utils import chat_utils, db_utils
import logging
from typing import Optional

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/auth/signup")
async def signup(
    payload: dict = Body(...), supabase: Client = Depends(get_supabase_client)
):
    if not supabase:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Supabase client not available",
        )
    email = payload.get("email")
    password = payload.get("password")
    name = payload.get("name")
    if not email or not password or (not name):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email, password, and name are required.",
        )
    try:
        auth_response = supabase.auth.sign_up({"email": email, "password": password})
        if not auth_response.user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Could not create user."
            )
        user = auth_response.user
        user_data = {
            "id": str(user.id),
            "email": user.email,
            "display_name": name,
            "role": "user",
        }
        insert_response = supabase.table("users").insert(user_data).execute()
        if insert_response.data:
            return {
                "message": "Signup successful!",
                "user": insert_response.data[0],
                "session": auth_response.session.dict()
                if auth_response.session
                else None,
            }
        else:
            admin_auth_client = get_supabase_client()
            if admin_auth_client:
                admin_auth_client.auth.admin.delete_user(user.id)
            raise HTTPException(
                status_code=500, detail="Failed to save user data after signup."
            )
    except Exception as e:
        logging.exception(f"Error during signup: {e}")
        if "User already registered" in str(e):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="User already exists."
            )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@app.post("/auth/login")
async def login(
    payload: dict = Body(...), supabase: Client = Depends(get_supabase_client)
):
    if not supabase:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Supabase client not available",
        )
    email = payload.get("email")
    password = payload.get("password")
    if not email or not password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email and password are required.",
        )
    try:
        auth_response = supabase.auth.sign_in_with_password(
            {"email": email, "password": password}
        )
        if auth_response.user and auth_response.session:
            user_id = str(auth_response.user.id)
            user_profile_res = (
                supabase.table("users").select("*").eq("id", user_id).single().execute()
            )
            return {
                "message": "Login successful!",
                "user": user_profile_res.data,
                "session": auth_response.session.dict(),
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid login credentials.",
            )
    except Exception as e:
        logging.exception(f"Error during login: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@app.post("/chat")
async def chat(
    payload: dict = Body(...), supabase: Client = Depends(get_supabase_client)
):
    user_id = payload.get("user_id")
    chat_id = payload.get("chat_id")
    text = payload.get("text")
    if not user_id or not text or (not supabase):
        raise HTTPException(status_code=400, detail="user_id and text are required.")
    if not chat_id:
        chat_session = db_utils.get_or_create_chat(supabase, user_id)
        if not chat_session:
            raise HTTPException(
                status_code=500, detail="Could not manage chat session."
            )
        chat_id = chat_session["id"]
    db_utils.log_message(
        supabase, chat_id=chat_id, user_id=user_id, text=text, role="user"
    )
    lang = chat_utils.get_language(text)
    query_en = text
    if lang == "ur" or lang == "sw":
        translated_text = chat_utils.translate_text(text, "Helsinki-NLP/opus-mt-ur-en")
        if not translated_text:
            raise HTTPException(
                status_code=503, detail="Translation service is currently unavailable."
            )
        query_en = translated_text
    intent = chat_utils.detect_intent(query_en)
    model_name = chat_utils.extract_model_name(query_en)
    reply, source = ("", "")
    if model_name:
        faqs = db_utils.get_faqs(supabase, query_en, model_name)
        if faqs:
            reply = faqs[0]["answer"]
            source = "FAQs"
    if not reply and model_name:
        specs = db_utils.get_specs(supabase, model_name)
        if specs:
            reply = f"Here are the specifications for {model_name}: {specs}"
            source = "Specs"
    if not reply:
        gemini_prompt = f"Answer this question about a motorbike: {query_en}"
        reply = chat_utils.call_gemini(gemini_prompt)
        source = "Gemini"
    reply_final = reply
    if lang == "ur" or lang == "sw":
        translated_reply = chat_utils.translate_text(
            reply, "Helsinki-NLP/opus-mt-en-ur"
        )
        if translated_reply:
            reply_final = translated_reply
    reply_final_with_source = f"({source}) {reply_final}"
    msg_log = db_utils.log_message(
        supabase,
        chat_id=chat_id,
        user_id=user_id,
        text=reply_final_with_source,
        role="bot",
        source=source,
        intent=intent,
        language=lang,
        model_name=model_name,
    )
    return {
        "reply": reply_final_with_source,
        "intent": intent,
        "source": source,
        "chat_id": chat_id,
        "message_id": msg_log.data[0]["id"] if msg_log and msg_log.data else None,
    }


@app.post("/feedback")
async def feedback(
    payload: dict = Body(...), supabase: Client = Depends(get_supabase_client)
):
    message_id = payload.get("message_id")
    user_id = payload.get("user_id")
    value = payload.get("value")
    if not all([message_id, user_id, supabase]):
        raise HTTPException(status_code=400, detail="Missing required fields.")
    try:
        supabase.table("feedback").insert(
            {"message_id": message_id, "user_id": user_id, "value": value}
        ).execute()
        return {"message": "Feedback submitted successfully."}
    except Exception as e:
        logging.exception(f"Error submitting feedback: {e}")
        raise HTTPException(status_code=500, detail="Could not save feedback.")


@app.get("/history/{user_id}")
async def get_history(
    user_id: str,
    session_id: Optional[str] = None,
    supabase: Client = Depends(get_supabase_client),
):
    if not supabase:
        raise HTTPException(
            status_code=503, detail="Database connection not available."
        )
    try:
        query = supabase.table("messages").select("*").eq("user_id", user_id)
        if session_id:
            query = query.eq("session_id", session_id)
        res = query.order("created_at", desc=False).execute()
        return res.data
    except Exception as e:
        logging.exception(f"Error fetching history: {e}")
        raise HTTPException(status_code=500, detail="Could not fetch chat history.")