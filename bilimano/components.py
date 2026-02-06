"""
Bilimano UI Components
Reusable components for the app
"""

import reflex as rx
from typing import Dict

from .i18n import I18nState, SUPPORTED_LANGUAGES


def language_selector() -> rx.Component:
    """Language selector dropdown - triggers UI and service translation"""
    from .state import ServiceState, ServiceDetailState, MessagesState, SmartMatchState

    def on_language_change(lang: str):
        """Handle language change - update UI, services, and service detail"""
        return [
            I18nState.set_language(lang),
            ServiceState.set_language_and_translate(lang),
            ServiceDetailState.set_language(lang),
            MessagesState.set_language(lang),
            SmartMatchState.set_language(lang),
        ]

    return rx.select.root(
        rx.select.trigger(
            placeholder="🌍",
            variant="ghost",
            color="white",
        ),
        rx.select.content(
            rx.foreach(
                I18nState.languages_list,
                lambda lang: rx.select.item(
                    lang["name"],
                    value=lang["code"],
                ),
            ),
        ),
        value=I18nState.current_language,
        on_change=on_language_change,
    )


def navbar() -> rx.Component:
    """Navigation bar with responsive design and language selector"""
    from .state import AuthState

    return rx.box(
        rx.hstack(
            # Logo
            rx.link(
                rx.hstack(
                    rx.text("🛠️", font_size="1.5em"),
                    rx.heading("Bilimano", size="5", color="white"),
                    spacing="2",
                ),
                href="/",
                _hover={"text_decoration": "none"},
            ),
            # Spacer
            rx.spacer(),
            # Nav links (hidden on mobile, shown on desktop) - translated
            rx.hstack(
                rx.link(I18nState.txt_browse, href="/browse", color="white", _hover={"opacity": 0.8}),
                rx.link(I18nState.txt_smart_match, href="/smart-match", color="white", _hover={"opacity": 0.8}),
                rx.link(I18nState.txt_add_service, href="/add-service", color="white", _hover={"opacity": 0.8}),
                rx.link(I18nState.txt_messages, href="/messages", color="white", _hover={"opacity": 0.8}),
                spacing="6",
                display=["none", "none", "flex"],  # Hidden on mobile
            ),
            # Language selector
            language_selector(),
            # Auth buttons - translated
            rx.cond(
                AuthState.is_authenticated,
                rx.hstack(
                    rx.link(I18nState.txt_profile, href="/profile", color="white"),
                    rx.button(
                        I18nState.txt_sign_out,
                        on_click=AuthState.sign_out,
                        variant="outline",
                        color_scheme="gray",
                        size="2",
                    ),
                    spacing="4",
                ),
                rx.link(
                    rx.button(I18nState.txt_sign_in, variant="solid", color_scheme="blue", size="2"),
                    href="/login",
                ),
            ),
            width="100%",
            padding="4",
            align="center",
        ),
        background="linear-gradient(135deg, #4F7DF3 0%, #6B8FF7 100%)",
        position="sticky",
        top="0",
        z_index="1000",
        width="100%",
    )


def service_card(service: Dict) -> rx.Component:
    """Service card with responsive design - links to detail page"""

    return rx.card(
        rx.link(
            rx.vstack(
                # Header with icon and title
                rx.hstack(
                    rx.text("🔧", font_size="2em"),
                    rx.vstack(
                        rx.heading(service["title"], size="4"),
                        # Use translated_category if available, otherwise original category
                        rx.text(
                            service.get("translated_category", service.get("category", "")),
                            color="gray",
                            font_size="0.85em",
                        ),
                        align_items="start",
                        spacing="1",
                    ),
                    width="100%",
                    spacing="3",
                ),
                # Description
                rx.text(
                    service["description"],
                    color="gray",
                    font_size="0.9em",
                    no_of_lines=3,
                ),
                # Location and rating
                rx.hstack(
                    rx.hstack(
                        rx.text("📍 ", font_size="0.85em"),
                        rx.text(service["location"], font_size="0.85em"),
                        spacing="1",
                    ),
                    rx.spacer(),
                    rx.hstack(
                        rx.text("⭐ ", font_size="0.85em"),
                        rx.text(service["average_rating"], font_size="0.85em"),
                        spacing="1",
                    ),
                    width="100%",
                ),
                # View details text
                rx.hstack(
                    rx.text(I18nState.txt_view_details),
                    rx.text("→"),
                    spacing="1",
                    color="#4F7DF3",
                    font_weight="500",
                    width="100%",
                    justify="center",
                ),
                spacing="3",
                align_items="stretch",
                width="100%",
            ),
            href=f"/service/{service['id']}",
            _hover={"text_decoration": "none"},
            width="100%",
        ),
        width="100%",
        padding="4",
        _hover={"box_shadow": "lg"},
        cursor="pointer",
    )


def hero_section() -> rx.Component:
    """Hero section for home page - with translations"""
    return rx.box(
        rx.vstack(
            rx.heading(
                I18nState.txt_hero_title,
                size="8",
                color="white",
                text_align="center",
            ),
            rx.text(
                I18nState.txt_hero_subtitle,
                color="rgba(255,255,255,0.9)",
                font_size="1.2em",
                text_align="center",
            ),
            rx.hstack(
                rx.link(
                    rx.button(
                        I18nState.txt_browse_services,
                        size="3",
                        color_scheme="blue",
                        variant="solid",
                    ),
                    href="/browse",
                ),
                rx.link(
                    rx.button(
                        I18nState.txt_offer_service,
                        size="3",
                        variant="outline",
                        color="white",
                    ),
                    href="/add-service",
                ),
                spacing="4",
                margin_top="2em",
            ),
            spacing="4",
            padding=["4em 1em", "4em 1em", "6em 2em"],  # Responsive padding
            align="center",
        ),
        background="linear-gradient(135deg, #4F7DF3 0%, #6B8FF7 100%)",
        width="100%",
        border_radius="0 0 20px 20px",
    )


def auth_form() -> rx.Component:
    """Login/Signup form component - with translations"""
    from .state import AuthState

    return rx.card(
        rx.vstack(
            rx.heading(
                rx.cond(AuthState.show_signup, I18nState.txt_create_account, I18nState.txt_welcome_back),
                size="6",
            ),
            rx.text(
                rx.cond(
                    AuthState.show_signup,
                    I18nState.txt_sign_up,
                    I18nState.txt_sign_in,
                ),
                color="gray",
            ),
            # Error message
            rx.cond(
                AuthState.error_message != "",
                rx.callout(
                    AuthState.error_message,
                    icon="circle_alert",
                    color="red",
                    width="100%",
                ),
            ),
            # Form fields
            rx.vstack(
                # Display name (signup only)
                rx.cond(
                    AuthState.show_signup,
                    rx.input(
                        placeholder=I18nState.txt_display_name,
                        value=AuthState.display_name,
                        on_change=AuthState.set_display_name,
                        width="100%",
                        size="3",
                    ),
                ),
                rx.input(
                    placeholder=I18nState.txt_email,
                    type="email",
                    value=AuthState.email,
                    on_change=AuthState.set_email,
                    width="100%",
                    size="3",
                ),
                rx.input(
                    placeholder=I18nState.txt_password,
                    type="password",
                    value=AuthState.password,
                    on_change=AuthState.set_password,
                    width="100%",
                    size="3",
                ),
                rx.button(
                    rx.cond(AuthState.show_signup, I18nState.txt_sign_up, I18nState.txt_sign_in),
                    on_click=rx.cond(AuthState.show_signup, AuthState.sign_up, AuthState.sign_in),
                    width="100%",
                    size="3",
                    color_scheme="blue",
                    loading=AuthState.is_loading,
                ),
                spacing="3",
                width="100%",
            ),
            rx.divider(width="100%"),
            # Toggle signup/login
            rx.hstack(
                rx.text(
                    rx.cond(
                        AuthState.show_signup,
                        "Already have an account?",
                        "Don't have an account?",
                    ),
                    color="gray",
                ),
                rx.link(
                    rx.cond(AuthState.show_signup, I18nState.txt_sign_in, I18nState.txt_sign_up),
                    on_click=AuthState.toggle_form,
                    color="#4F7DF3",
                    cursor="pointer",
                ),
                spacing="2",
            ),
            spacing="4",
            padding="6",
            width="100%",
            align="center",
        ),
        width=["100%", "100%", "400px"],  # Full width on mobile
        max_width="400px",
    )


def footer() -> rx.Component:
    """Simple footer"""
    return rx.box(
        rx.text(
            "© 2024 Bilimano. All rights reserved.",
            color="gray",
            font_size="0.9em",
            text_align="center",
        ),
        padding="4",
        margin_top="auto",
    )
