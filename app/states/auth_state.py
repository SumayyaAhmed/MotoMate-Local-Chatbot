import reflex as rx
import httpx
from typing import Optional, Any
import logging


class AuthState(rx.State):
    is_authenticated: bool = False
    user: dict[str, str] = {}
    token: str = ""
    error_message: str = ""
    is_loading: bool = False

    async def _api_post(self, url: str, data: dict) -> Optional[dict]:
        self.is_loading = True
        self.error_message = ""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(f"http://127.0.0.1:8000{url}", json=data)
                response.raise_for_status()
                return response.json()
        except httpx.HTTPStatusError as e:
            logging.exception(f"HTTP Status Error: {e}")
            self.error_message = e.response.json().get("detail", "An error occurred.")
            return None
        except httpx.RequestError as e:
            logging.exception(f"Request Error: {e}")
            self.error_message = f"Connection error: {e}"
            return None
        finally:
            self.is_loading = False

    @rx.event
    async def handle_signup(self, form_data: dict):
        self.is_loading = True
        name = form_data.get("name")
        email = form_data.get("email")
        password = form_data.get("password")
        if not name or not email or (not password):
            self.error_message = "All fields are required."
            self.is_loading = False
            return
        response_data = await self._api_post(
            "/auth/signup", {"name": name, "email": email, "password": password}
        )
        if response_data and response_data.get("user"):
            self.user = response_data["user"]
            self.token = response_data.get("session", {}).get("access_token", "")
            self.is_authenticated = True
            return rx.redirect("/chat")
        self.is_loading = False

    @rx.event
    async def handle_login(self, form_data: dict):
        self.is_loading = True
        email = form_data.get("email")
        password = form_data.get("password")
        if not email or not password:
            self.error_message = "Email and password are required."
            self.is_loading = False
            return
        response_data = await self._api_post(
            "/auth/login", {"email": email, "password": password}
        )
        if response_data and response_data.get("user"):
            self.user = response_data["user"]
            self.token = response_data.get("session", {}).get("access_token", "")
            self.is_authenticated = True
            return rx.redirect("/chat")
        self.is_loading = False

    @rx.event
    def logout(self):
        self.is_authenticated = False
        self.user = {}
        self.token = ""
        self.error_message = ""
        return rx.redirect("/login")

    @rx.event
    def clear_error(self):
        self.error_message = ""