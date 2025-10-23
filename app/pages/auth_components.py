import reflex as rx


def auth_layout(child: rx.Component, title: str) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.icon(
                    tag="message-circle-code", class_name="h-8 w-8 text-purple-600"
                ),
                rx.el.h1("MotoMate", class_name="text-2xl font-bold text-gray-800"),
                class_name="flex items-center gap-2 mb-8 justify-center",
            ),
            rx.el.h2(
                title, class_name="text-3xl font-bold text-center text-gray-900 mb-2"
            ),
            rx.el.p(
                "Welcome! Please enter your details.",
                class_name="text-center text-gray-500 mb-8",
            ),
            child,
            class_name="w-full max-w-md p-8 bg-white rounded-2xl shadow-lg border border-gray-100",
        ),
        class_name="min-h-screen w-full flex items-center justify-center bg-gray-50 font-['Roboto']",
    )


def form_field(
    label: str, placeholder: str, field_type: str, name: str
) -> rx.Component:
    return rx.el.div(
        rx.el.label(label, class_name="block text-sm font-semibold text-gray-700 mb-2"),
        rx.el.input(
            placeholder=placeholder,
            type=field_type,
            name=name,
            class_name="w-full px-4 py-3 bg-gray-50 border border-gray-200 rounded-xl focus:ring-2 focus:ring-purple-500 focus:border-transparent transition-colors duration-200 placeholder-gray-400 text-gray-800",
        ),
        class_name="mb-6",
    )


def submit_button(text: str, is_loading: rx.Var[bool]) -> rx.Component:
    return rx.el.button(
        rx.cond(
            is_loading, rx.spinner(class_name="h-5 w-5 text-white"), rx.el.span(text)
        ),
        type="submit",
        disabled=is_loading,
        class_name="w-full py-3 px-6 bg-purple-600 text-white font-semibold rounded-xl hover:bg-purple-700 transition-colors duration-200 flex items-center justify-center disabled:bg-purple-400",
    )


def error_display(message: rx.Var[str]) -> rx.Component:
    return rx.cond(
        message != "",
        rx.el.div(
            rx.icon("badge_alert", class_name="h-5 w-5 mr-2"),
            rx.el.p(message),
            class_name="mt-4 p-3 bg-red-50 text-red-700 rounded-lg flex items-center text-sm",
        ),
        None,
    )