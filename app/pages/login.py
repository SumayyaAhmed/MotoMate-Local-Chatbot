import reflex as rx
from app.states.auth_state import AuthState
from app.pages.auth_components import (
    auth_layout,
    form_field,
    submit_button,
    error_display,
)


def login_page() -> rx.Component:
    return auth_layout(
        rx.el.form(
            form_field("Email", "Enter your email address", "email", "email"),
            form_field("Password", "Enter your password", "password", "password"),
            submit_button("Log In", AuthState.is_loading),
            error_display(AuthState.error_message),
            rx.el.p(
                "Don't have an account? ",
                rx.el.a(
                    "Sign up here.",
                    href="/signup",
                    class_name="font-semibold text-purple-600 hover:underline",
                ),
                class_name="text-sm text-center text-gray-600 mt-6",
            ),
            on_submit=AuthState.handle_login,
            on_mount=AuthState.clear_error,
            class_name="w-full",
        ),
        title="Log in to MotoMate",
    )