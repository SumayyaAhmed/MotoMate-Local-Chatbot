import reflex as rx
from app.states.auth_state import AuthState
from app.states.chat_state import ChatState
from app.pages.chat_components import chat_area, chat_input


def chat_page() -> rx.Component:
    return rx.el.div(
        rx.cond(
            ~AuthState.is_authenticated,
            rx.el.div(
                rx.el.p("Redirecting to login..."), on_mount=rx.redirect("/login")
            ),
            rx.el.div(
                rx.el.header(
                    rx.el.div(
                        rx.el.div(
                            rx.el.h1(
                                "MotoMate Chatbot",
                                class_name="text-xl font-bold text-gray-800",
                            ),
                            rx.el.div(
                                rx.el.span(
                                    rx.cond(
                                        AuthState.user.contains("email"),
                                        f"Logged in as: {AuthState.user['email']}",
                                        "Not logged in",
                                    ),
                                    class_name="text-sm text-gray-600",
                                ),
                                rx.el.button(
                                    "Logout",
                                    rx.icon("log-out", class_name="ml-2 h-4 w-4"),
                                    on_click=AuthState.logout,
                                    class_name="ml-4 px-4 py-2 bg-gray-200 text-gray-700 font-semibold rounded-lg hover:bg-gray-300 transition-colors text-sm flex items-center",
                                ),
                                class_name="flex items-center",
                            ),
                            class_name="container mx-auto px-6 py-4 flex justify-between items-center",
                        ),
                        class_name="bg-white border-b border-gray-200 sticky top-0 z-10",
                    ),
                    class_name="flex flex-col h-screen",
                ),
                rx.el.div(
                    chat_area(),
                    chat_input(),
                    class_name="container mx-auto px-6 py-8 flex flex-col flex-grow h-[calc(100vh-65px)]",
                ),
            ),
        ),
        class_name="font-['Roboto'] bg-gray-50",
    )