import reflex as rx
from app.pages.signup import signup_page
from app.pages.login import login_page
from app.pages.chat import chat_page
from app.states.auth_state import AuthState


def index() -> rx.Component:
    return rx.el.div(
        on_mount=rx.cond(
            AuthState.is_authenticated, rx.redirect("/chat"), rx.redirect("/login")
        )
    )


app = rx.App(
    theme=rx.theme(appearance="light"),
    head_components=[
        rx.el.link(rel="preconnect", href="https://fonts.googleapis.com"),
        rx.el.link(rel="preconnect", href="https://fonts.gstatic.com", cross_origin=""),
        rx.el.link(
            href="https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700&display=swap",
            rel="stylesheet",
        ),
    ],
)
app.add_page(index, route="/")
app.add_page(signup_page, route="/signup")
app.add_page(login_page, route="/login")
app.add_page(chat_page, route="/chat")