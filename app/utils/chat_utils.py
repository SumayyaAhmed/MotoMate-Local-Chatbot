import os
import requests
import logging
import google.generativeai as genai
from langdetect import detect, LangDetectException

HUGGINGFACE_API_KEY = os.getenv("HUGGINGFACE_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
http_session = requests.Session()


def translate_text(text: str, model: str) -> str | None:
    if not HUGGINGFACE_API_KEY:
        logging.error("Hugging Face API key not found.")
        return text
    API_URL = f"https://api-inference.huggingface.co/models/{model}"
    headers = {"Authorization": f"Bearer {HUGGINGFACE_API_KEY}"}
    try:
        response = http_session.post(
            API_URL, headers=headers, json={"inputs": text}, timeout=10
        )
        response.raise_for_status()
        return response.json()[0].get("translation_text", text)
    except requests.exceptions.RequestException as e:
        logging.exception(f"Hugging Face translation error: {e}")
        return text


def get_language(text: str) -> str:
    try:
        return detect(text)
    except LangDetectException as e:
        logging.exception(f"Language detection failed: {e}")
        return "en"


def detect_intent(query: str) -> str:
    query_lower = query.lower()
    if any((word in query_lower for word in ["price", "cost", "qeemat", "قیمت"])):
        return "pricing"
    elif any((word in query_lower for word in ["spec", "feature", "خصوصیات"])):
        return "specs"
    elif any((word in query_lower for word in ["test", "ride", "ٹیسٹ"])):
        return "test_ride"
    return "general"


def extract_model_name(query: str) -> str | None:
    models = ["HLi", "SLi", "ELi"]
    for model in models:
        if model.lower() in query.lower():
            return model
    return None


def call_gemini(prompt: str) -> str:
    if not GEMINI_API_KEY:
        return "I am unable to connect to the generative AI service right now."
    try:
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        logging.exception(f"Gemini API error: {e}")
        if "quota" in str(e).lower():
            return "The generative AI service is currently experiencing high demand. Please try again later."
        return "There was an error with the generative AI service. I cannot answer at this moment."