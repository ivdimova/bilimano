"""
Bilimano UI Components
Reusable components for the app - New Mobile-First Design
"""

import reflex as rx
from typing import Dict

from .i18n import I18nState, SUPPORTED_LANGUAGES


# Design constants
COLORS = {
    "primary": "#4F7DF3",
    "primary_light": "#6B8FF7",
    "green": "#4CAF50",
    "purple": "#9C27B0",
    "orange": "#FF9800",
    "gray": "#6B7280",
    "light_gray": "#F3F4F6",
}

CATEGORY_COLORS = {
    "Home Cleaning": "#4F7DF3",
    "Tutoring": "#4CAF50",
    "Pet Sitting": "#9C27B0",
    "Handyman": "#FF9800",
    "Babysitting": "#E91E63",
    "Gardening": "#00BCD4",
    "Other": "#607D8B",
}

CATEGORY_ICONS = {
    "Home Cleaning": "🧹",
    "Tutoring": "🎓",
    "Pet Sitting": "🐕",
    "Handyman": "🔧",
    "Babysitting": "👶",
    "Gardening": "🌱",
    "Other": "⭐",
}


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


def bottom_nav() -> rx.Component:
    """Fixed bottom navigation bar for mobile-first design"""
    from .state import AuthState, MessagesState

    return rx.box(
        rx.hstack(
            # Home
            rx.link(
                rx.vstack(
                    rx.icon("home", size=24, color=COLORS["primary"]),
                    rx.text(I18nState.txt_home, font_size="0.7em", color=COLORS["primary"]),
                    spacing="1",
                    align="center",
                ),
                href="/",
                _hover={"opacity": 0.8},
            ),
            # Search/Browse
            rx.link(
                rx.vstack(
                    rx.icon("search", size=24, color=COLORS["gray"]),
                    rx.text(I18nState.txt_search, font_size="0.7em", color=COLORS["gray"]),
                    spacing="1",
                    align="center",
                ),
                href="/browse",
                _hover={"opacity": 0.8},
            ),
            # Messages with badge
            rx.link(
                rx.vstack(
                    rx.box(
                        rx.icon("message-square", size=24, color=COLORS["gray"]),
                        position="relative",
                    ),
                    rx.text(I18nState.txt_messages, font_size="0.7em", color=COLORS["gray"]),
                    spacing="1",
                    align="center",
                ),
                href="/messages",
                _hover={"opacity": 0.8},
            ),
            # Profile
            rx.link(
                rx.vstack(
                    rx.icon("user", size=24, color=COLORS["gray"]),
                    rx.text(I18nState.txt_profile, font_size="0.7em", color=COLORS["gray"]),
                    spacing="1",
                    align="center",
                ),
                href="/profile",
                _hover={"opacity": 0.8},
            ),
            justify="between",
            width="100%",
            padding="0.75em 1.5em",
        ),
        position="fixed",
        bottom="0",
        left="0",
        right="0",
        background="white",
        border_top="1px solid #E5E7EB",
        z_index="1000",
        display=["flex", "flex", "none"],  # Only show on mobile/tablet
    )


def mobile_header() -> rx.Component:
    """Simple mobile header with logo and notification"""
    from .state import AuthState

    return rx.box(
        rx.hstack(
            # Logo
            rx.link(
                rx.hstack(
                    rx.box(
                        rx.icon("layers", size=24, color="white"),
                        background=COLORS["primary"],
                        padding="0.5em",
                        border_radius="8px",
                    ),
                    rx.vstack(
                        rx.text("Bilimano", font_weight="bold", font_size="1.1em"),
                        rx.cond(
                            AuthState.is_authenticated,
                            rx.text(
                                f"Welcome back",
                                font_size="0.75em",
                                color=COLORS["gray"],
                            ),
                            rx.text("Find services", font_size="0.75em", color=COLORS["gray"]),
                        ),
                        spacing="0",
                        align_items="start",
                    ),
                    spacing="3",
                    align="center",
                ),
                href="/",
                _hover={"text_decoration": "none"},
            ),
            rx.spacer(),
            # Language selector
            language_selector(),
            # Notification icon
            rx.icon("bell", size=20, color=COLORS["gray"]),
            width="100%",
            padding="1em",
            align="center",
        ),
        background="white",
        border_bottom="1px solid #E5E7EB",
        display=["flex", "flex", "none"],  # Only show on mobile/tablet
    )


def navbar() -> rx.Component:
    """Navigation bar - desktop version"""
    from .state import AuthState

    return rx.fragment(
        # Mobile header
        mobile_header(),
        # Desktop navbar
        rx.box(
            rx.hstack(
                # Logo
                rx.link(
                    rx.hstack(
                        rx.box(
                            rx.icon("layers", size=24, color="white"),
                            background="rgba(255,255,255,0.2)",
                            padding="0.5em",
                            border_radius="8px",
                        ),
                        rx.heading("Bilimano", size="5", color="white"),
                        spacing="2",
                    ),
                    href="/",
                    _hover={"text_decoration": "none"},
                ),
                rx.spacer(),
                # Nav links
                rx.hstack(
                    rx.link(I18nState.txt_browse, href="/browse", color="white", _hover={"opacity": 0.8}),
                    rx.link(I18nState.txt_smart_match, href="/smart-match", color="white", _hover={"opacity": 0.8}),
                    rx.link(I18nState.txt_add_service, href="/add-service", color="white", _hover={"opacity": 0.8}),
                    rx.link(I18nState.txt_messages, href="/messages", color="white", _hover={"opacity": 0.8}),
                    spacing="6",
                ),
                # Language selector
                language_selector(),
                # Auth buttons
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
            background=f"linear-gradient(135deg, {COLORS['primary']} 0%, {COLORS['primary_light']} 100%)",
            position="sticky",
            top="0",
            z_index="1000",
            width="100%",
            display=["none", "none", "flex"],  # Only show on desktop
        ),
    )


def hero_card() -> rx.Component:
    """Blue hero card with search and Smart Match button"""
    from .state import ServiceState

    return rx.box(
        rx.vstack(
            rx.heading(
                I18nState.txt_hero_title,
                size="6",
                color="white",
                text_align="center",
            ),
            rx.text(
                I18nState.txt_search_any_language,
                color="rgba(255,255,255,0.9)",
                font_size="0.9em",
                text_align="center",
            ),
            # Search input
            rx.box(
                rx.hstack(
                    rx.icon("search", size=18, color=COLORS["gray"]),
                    rx.input(
                        placeholder=I18nState.txt_search_placeholder,
                        value=ServiceState.search_query,
                        on_change=ServiceState.set_search_query,
                        variant="soft",
                        width="100%",
                        size="3",
                        style={
                            "border": "none",
                            "background": "transparent",
                            "outline": "none",
                        },
                    ),
                    padding="0.25em 1em",
                    align="center",
                ),
                background="white",
                border_radius="12px",
                width="100%",
            ),
            # Smart Match button
            rx.link(
                rx.button(
                    rx.hstack(
                        rx.text("✨"),
                        rx.text(I18nState.txt_try_smart_match),
                        spacing="2",
                    ),
                    variant="outline",
                    width="100%",
                    size="3",
                    style={
                        "background": "white",
                        "color": COLORS["primary"],
                        "border": "none",
                        "border_radius": "12px",
                    },
                ),
                href="/smart-match",
                width="100%",
            ),
            spacing="4",
            padding="1.5em",
            align="center",
            width="100%",
        ),
        background=f"linear-gradient(135deg, {COLORS['primary']} 0%, {COLORS['primary_light']} 100%)",
        border_radius="20px",
        margin="1em",
        width="calc(100% - 2em)",
        max_width="500px",
    )


def category_card(name: str, icon: str, color: str) -> rx.Component:
    """Single category card with icon"""
    from .state import ServiceState

    return rx.link(
        rx.vstack(
            rx.box(
                rx.text(icon, font_size="2em"),
                background=color,
                padding="1.25em",
                border_radius="16px",
                display="flex",
                align_items="center",
                justify_content="center",
                width="80px",
                height="80px",
            ),
            rx.text(
                name,
                font_size="0.85em",
                color=COLORS["gray"],
                text_align="center",
            ),
            spacing="2",
            align="center",
        ),
        href="/browse",
        on_click=lambda: ServiceState.set_selected_category(name),
        _hover={"text_decoration": "none", "opacity": 0.9},
    )


def categories_section() -> rx.Component:
    """Horizontal scrolling categories section"""
    return rx.box(
        rx.vstack(
            rx.heading(
                I18nState.txt_popular_categories,
                size="4",
                padding_left="1em",
            ),
            rx.scroll_area(
                rx.hstack(
                    category_card("Home Cleaning", "🧹", COLORS["primary"]),
                    category_card("Tutoring", "🎓", COLORS["green"]),
                    category_card("Pet Sitting", "🐕", COLORS["purple"]),
                    category_card("Handyman", "🔧", COLORS["orange"]),
                    category_card("Babysitting", "👶", "#E91E63"),
                    category_card("Gardening", "🌱", "#00BCD4"),
                    spacing="4",
                    padding="0 1em 1em 1em",
                ),
                type="hover",
                scrollbars="horizontal",
                style={"width": "100%"},
            ),
            spacing="3",
            align_items="start",
            width="100%",
        ),
        padding="1em 0",
    )


def service_card_new(service: Dict) -> rx.Component:
    """Modern service card matching the design mockup"""
    return rx.card(
        rx.link(
            rx.vstack(
                # Title and rating row
                rx.hstack(
                    rx.vstack(
                        rx.heading(service["title"], size="4"),
                        rx.text(
                            "by ",
                            rx.text(
                                service.get("provider_name", "Provider"),
                                as_="span",
                            ),
                            color=COLORS["gray"],
                            font_size="0.85em",
                        ),
                        align_items="start",
                        spacing="1",
                    ),
                    rx.spacer(),
                    # Rating badge
                    rx.badge(
                        rx.hstack(
                            rx.text("⭐", font_size="0.85em"),
                            rx.text(service["average_rating"], font_weight="bold"),
                            spacing="1",
                        ),
                        color_scheme="green",
                        size="2",
                        variant="soft",
                        style={"border_radius": "8px"},
                    ),
                    width="100%",
                    align="start",
                ),
                # Location and price row
                rx.hstack(
                    rx.hstack(
                        rx.icon("map-pin", size=14, color=COLORS["gray"]),
                        rx.text(service["location"], font_size="0.85em", color=COLORS["gray"]),
                        spacing="1",
                    ),
                    rx.spacer(),
                    rx.hstack(
                        rx.text("€", color=COLORS["green"], font_weight="bold", font_size="1.1em"),
                        rx.text(service["price"], color=COLORS["green"], font_weight="bold", font_size="1.1em"),
                        rx.text("/hr", color=COLORS["green"], font_weight="bold", font_size="1.1em"),
                        spacing="0",
                    ),
                    width="100%",
                ),
                spacing="3",
                align_items="stretch",
                width="100%",
            ),
            href=rx.cond(
                service["id"] != "",
                f"/service/{service['id']}",
                "/browse",
            ),
            _hover={"text_decoration": "none"},
            width="100%",
        ),
        width="100%",
        padding="4",
        style={
            "border_radius": "16px",
            "box_shadow": "0 2px 8px rgba(0,0,0,0.08)",
            "border": "1px solid #E5E7EB",
        },
        _hover={"box_shadow": "0 4px 12px rgba(0,0,0,0.12)"},
    )


def service_card(service: Dict) -> rx.Component:
    """Service card - use the new design"""
    return service_card_new(service)


def hero_section() -> rx.Component:
    """Hero section for home page - now uses hero_card for mobile"""
    return rx.fragment(
        # Mobile hero card
        rx.center(
            hero_card(),
            display=["flex", "flex", "none"],
            width="100%",
        ),
        # Desktop hero section
        rx.box(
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
                padding="6em 2em",
                align="center",
            ),
            background=f"linear-gradient(135deg, {COLORS['primary']} 0%, {COLORS['primary_light']} 100%)",
            width="100%",
            border_radius="0 0 20px 20px",
            display=["none", "none", "flex"],
        ),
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
        width=["100%", "100%", "400px"],
        max_width="400px",
        style={"border_radius": "16px"},
    )


def footer() -> rx.Component:
    """Simple footer - hidden on mobile when bottom nav is visible"""
    return rx.box(
        rx.text(
            "© 2024 Bilimano. All rights reserved.",
            color="gray",
            font_size="0.9em",
            text_align="center",
        ),
        padding="4",
        padding_bottom=["80px", "80px", "4"],  # Extra padding on mobile for bottom nav
        margin_top="auto",
    )


def page_wrapper(*children, padding_bottom: str = "80px") -> rx.Component:
    """Wrapper for pages to handle bottom nav spacing"""
    return rx.box(
        *children,
        padding_bottom=[padding_bottom, padding_bottom, "0"],  # Extra padding on mobile for bottom nav
    )
