import reflex as rx
from app.states.chat_state import ChatState, Message


def feedback_buttons(message: Message) -> rx.Component:
    return rx.el.div(
        rx.el.button(
            rx.icon(tag="thumbs-up", class_name="h-4 w-4"),
            on_click=lambda: ChatState.give_feedback(message["message_id"], 1),
            class_name="p-1 rounded-md hover:bg-gray-200 transition-colors",
        ),
        rx.el.button(
            rx.icon(tag="thumbs-down", class_name="h-4 w-4"),
            on_click=lambda: ChatState.give_feedback(message["message_id"], -1),
            class_name="p-1 rounded-md hover:bg-gray-200 transition-colors",
        ),
        class_name="flex items-center gap-2 mt-2 text-gray-500",
    )


def message_bubble(message: Message) -> rx.Component:
    is_user = message["role"] == "user"
    return rx.el.div(
        rx.el.div(
            rx.el.p(message["text"], class_name="text-sm"),
            rx.cond(
                (message["role"] == "bot") & (message["message_id"] != None),
                feedback_buttons(message),
                None,
            ),
            class_name=rx.cond(
                is_user,
                "bg-purple-600 text-white p-3 rounded-2xl rounded-br-none",
                "bg-white p-3 rounded-2xl rounded-bl-none border border-gray-200",
            ),
        ),
        class_name=rx.cond(is_user, "flex justify-end", "flex justify-start"),
        width="100%",
    )


def chat_area() -> rx.Component:
    return rx.el.div(
        rx.foreach(ChatState.messages, message_bubble),
        rx.cond(
            ChatState.is_loading,
            rx.el.div(
                rx.spinner(class_name="h-6 w-6 text-purple-600"),
                rx.el.p("MotoMate is thinking...", class_name="text-gray-500"),
                class_name="flex items-center gap-3 p-4",
            ),
            None,
        ),
        class_name="flex-grow overflow-y-auto p-4 space-y-4",
        id="chat-box",
    )


def chat_input() -> rx.Component:
    return rx.el.form(
        rx.el.div(
            rx.el.input(
                name="user_input",
                placeholder="Ask about our motorbikes...",
                class_name="w-full pl-4 pr-12 py-3 bg-white border border-gray-300 rounded-full focus:ring-2 focus:ring-purple-500 focus:border-transparent transition-colors duration-200",
            ),
            rx.el.button(
                rx.icon(tag="send", class_name="h-5 w-5"),
                type="submit",
                disabled=ChatState.is_loading,
                class_name="absolute right-2 top-1/2 -translate-y-1/2 p-2 bg-purple-600 text-white rounded-full hover:bg-purple-700 disabled:bg-purple-400 transition-colors",
            ),
            class_name="relative w-full",
        ),
        on_submit=ChatState.handle_submit,
        reset_on_submit=True,
        width="100%",
        class_name="p-4 bg-gray-100 border-t border-gray-200",
    )