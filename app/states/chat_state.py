import reflex as rx
from typing import TypedDict, Optional
import httpx
import logging
from app.states.auth_state import AuthState


class Message(TypedDict):
    role: str
    text: str
    source: Optional[str]
    message_id: Optional[int]


class ChatState(rx.State):
    messages: list[Message] = []
    chat_id: Optional[str] = None
    is_loading: bool = False
    current_input: str = ""

    async def _api_post(self, url: str, data: dict) -> Optional[dict]:
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(f"http://127.0.0.1:8000{url}", json=data)
                response.raise_for_status()
                return response.json()
        except (httpx.RequestError, httpx.HTTPStatusError) as e:
            logging.exception(f"API POST error to {url}: {e}")
            return None

    @rx.event
    async def handle_submit(self, form_data: dict):
        user_input = form_data.get("user_input", "").strip()
        if not user_input:
            return
        user_message = Message(
            role="user", text=user_input, source=None, message_id=None
        )
        self.messages.append(user_message)
        text_to_send = user_input
        self.is_loading = True
        yield
        auth = await self.get_state(AuthState)
        if not auth.user or not auth.user.get("id"):
            self.is_loading = False
            error_message = Message(
                role="bot",
                text="Authentication error. Please log in again.",
                source=None,
                message_id=None,
            )
            self.messages.append(error_message)
            return
        chat_data = {
            "user_id": auth.user.get("id"),
            "chat_id": self.chat_id,
            "text": text_to_send,
        }
        response_data = await self._api_post("/chat", chat_data)
        self.is_loading = False
        if response_data:
            bot_message = Message(
                role="bot",
                text=response_data.get("reply", "Sorry, something went wrong."),
                source=response_data.get("source"),
                message_id=response_data.get("message_id"),
            )
            self.messages.append(bot_message)
            if not self.chat_id:
                self.chat_id = response_data.get("chat_id")
        else:
            error_message = Message(
                role="bot",
                text="Failed to get a response from the server.",
                source=None,
                message_id=None,
            )
            self.messages.append(error_message)
        yield rx.script(
            "document.getElementById('chat-box').scrollTop = document.getElementById('chat-box').scrollHeight"
        )

    @rx.event
    async def give_feedback(self, message_id: int, value: int):
        auth = await self.get_state(AuthState)
        if not message_id or not auth.user or (not auth.user.get("id")):
            return
        feedback_data = {
            "message_id": message_id,
            "user_id": auth.user.get("id"),
            "value": value,
        }
        await self._api_post("/feedback", feedback_data)
        yield rx.toast(f"Feedback {('submitted' if value == 1 else 'noted')}. Thanks!")