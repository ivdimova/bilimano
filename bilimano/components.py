"""
Bilimano UI Components
Reusable components for the app - New Mobile-First Design
"""

import reflex as rx
from typing import Dict
from datetime import datetime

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

# Category placeholder images from Unsplash
CATEGORY_IMAGES = {
    "Home Cleaning": "https://images.unsplash.com/photo-1581578731548-c64695cc6952?w=400&h=250&fit=crop",
    "Tutoring": "https://images.unsplash.com/photo-1522202176988-66273c2fd55f?w=400&h=250&fit=crop",
    "Pet Sitting": "https://images.unsplash.com/photo-1587300003388-59208cc962cb?w=400&h=250&fit=crop",
    "Handyman": "https://images.unsplash.com/photo-1581092921461-eab62e97a780?w=400&h=250&fit=crop",
    "Babysitting": "https://images.unsplash.com/photo-1587616211892-f743fcca64f9?w=400&h=250&fit=crop",
    "Gardening": "https://images.unsplash.com/photo-1416879595882-3373a0480b5b?w=400&h=250&fit=crop",
    "Other": "https://images.unsplash.com/photo-1521791136064-7986c2920216?w=400&h=250&fit=crop",
}


def language_selector(compact: bool = False) -> rx.Component:
    """Language selector dropdown - triggers UI and service translation"""
    from .state import ServiceState, ServiceDetailState, MessagesState, SmartMatchState

    def make_lang_item(lang_code: str, lang_name: str) -> rx.Component:
        """Create a language menu item"""
        return rx.menu.item(
            rx.hstack(
                rx.text(lang_name),
                rx.spacer(),
                rx.cond(
                    I18nState.current_language == lang_code,
                    rx.icon("check", size=16, color=COLORS["primary"]),
                    rx.fragment(),
                ),
                width="100%",
            ),
            on_click=[
                I18nState.set_language(lang_code),
                ServiceState.set_language_and_translate(lang_code),
                ServiceDetailState.set_language(lang_code),
                MessagesState.set_language(lang_code),
                SmartMatchState.set_language(lang_code),
            ],
        )

    return rx.menu.root(
        rx.menu.trigger(
            rx.button(
                rx.hstack(
                    rx.icon("globe", size=18),
                    rx.cond(
                        compact,
                        rx.fragment(),
                        rx.text(
                            I18nState.current_language.upper(),
                            font_size="0.85em",
                            font_weight="500",
                        ),
                    ),
                    spacing="2",
                    align="center",
                ),
                variant="ghost",
                color_scheme="gray",
                size="2",
                cursor="pointer",
            ),
        ),
        rx.menu.content(
            make_lang_item("en", "English"),
            make_lang_item("es", "Español"),
            make_lang_item("ru", "Русский"),
            make_lang_item("ar", "العربية"),
        ),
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
    """Simple mobile header matching the design mockup"""
    from .state import AuthState

    return rx.box(
        rx.hstack(
            # Logo and welcome
            rx.link(
                rx.hstack(
                    # Logo icon
                    rx.box(
                        rx.icon("layers", size=22, color="white"),
                        background=COLORS["primary"],
                        padding="0.6em",
                        border_radius="10px",
                    ),
                    rx.vstack(
                        rx.text("Bilimano", font_weight="600", font_size="1.1em", color="#1F2937"),
                        rx.cond(
                            AuthState.is_authenticated,
                            # Show "Welcome back" when logged in
                            rx.hstack(
                                rx.text("Welcome back", font_size="0.8em", color=COLORS["gray"]),
                                spacing="1",
                            ),
                            rx.text("Find local services", font_size="0.8em", color=COLORS["gray"]),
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
            # Language selector (compact for mobile)
            language_selector(compact=True),
            # Notification bell - links to messages
            rx.link(
                rx.box(
                    rx.icon("bell", size=22, color=COLORS["gray"]),
                    padding="0.5em",
                    border_radius="50%",
                    _hover={"background": "#F3F4F6"},
                ),
                href="/messages",
            ),
            width="100%",
            padding="0.75em 1em",
            align="center",
        ),
        background="white",
        border_bottom="1px solid #E5E7EB",
        position="sticky",
        top="0",
        z_index="999",
        display=["flex", "flex", "none"],  # Only show on mobile/tablet
    )


def sidebar_nav() -> rx.Component:
    """Left sidebar navigation for desktop"""
    from .state import AuthState, MessagesState

    def nav_item(icon: str, label: rx.Var, href: str, badge: int = 0) -> rx.Component:
        """Single navigation item"""
        return rx.link(
            rx.hstack(
                rx.icon(icon, size=20, color=COLORS["gray"]),
                rx.text(label, color="#1F2937", font_size="0.95em"),
                rx.spacer(),
                rx.cond(
                    badge > 0,
                    rx.badge(str(badge), color_scheme="red", size="1"),
                    rx.fragment(),
                ),
                width="100%",
                padding="0.75em 1em",
                align="center",
                _hover={"background": "#F3F4F6", "border_radius": "8px"},
            ),
            href=href,
            width="100%",
            _hover={"text_decoration": "none"},
        )

    return rx.box(
        rx.vstack(
            # Logo
            rx.link(
                rx.hstack(
                    rx.box(
                        rx.icon("layers", size=22, color="white"),
                        background=COLORS["primary"],
                        padding="0.6em",
                        border_radius="10px",
                    ),
                    rx.heading("Bilimano", size="5", color="#1F2937"),
                    spacing="3",
                    align="center",
                ),
                href="/",
                _hover={"text_decoration": "none"},
                padding="1em",
            ),
            rx.divider(width="100%"),
            # Navigation items
            rx.vstack(
                nav_item("home", I18nState.txt_home, "/"),
                nav_item("sparkles", I18nState.txt_smart_match, "/smart-match"),
                nav_item("search", I18nState.txt_browse, "/browse"),
                nav_item("message-square", I18nState.txt_messages, "/messages"),
                nav_item("user", I18nState.txt_profile, "/profile"),
                spacing="1",
                width="100%",
                padding="0.5em",
            ),
            rx.spacer(),
            # Bottom section - Add service button
            rx.box(
                rx.link(
                    rx.button(
                        rx.hstack(
                            rx.icon("plus", size=18),
                            rx.text(I18nState.txt_add_service),
                            spacing="2",
                        ),
                        width="100%",
                        color_scheme="blue",
                    ),
                    href="/add-service",
                    width="100%",
                ),
                padding="1em",
                width="100%",
            ),
            spacing="0",
            height="100%",
            width="100%",
        ),
        width="250px",
        min_width="250px",
        height="100vh",
        background="white",
        border_right="1px solid #E5E7EB",
        position="fixed",
        left="0",
        top="0",
        z_index="100",
        display=["none", "none", "flex"],
    )


def desktop_header() -> rx.Component:
    """Desktop header with search bar, notifications, and user profile"""
    from .state import AuthState, ServiceState, ProfileState

    return rx.box(
        rx.hstack(
            # Search bar in center
            rx.box(
                rx.hstack(
                    rx.icon("search", size=18, color=COLORS["gray"]),
                    rx.input(
                        placeholder=I18nState.txt_search_placeholder,
                        value=ServiceState.search_query,
                        on_change=ServiceState.set_search_query,
                        width="100%",
                        size="2",
                        variant="soft",
                        style={"border": "none", "background": "transparent"},
                    ),
                    padding="0.4em 1em",
                    align="center",
                ),
                background="#F3F4F6",
                border_radius="10px",
                width="400px",
                max_width="50%",
            ),
            rx.spacer(),
            # Right side - notifications and user
            rx.hstack(
                # Language selector
                language_selector(),
                # Notification bell
                rx.link(
                    rx.box(
                        rx.icon("bell", size=20, color=COLORS["gray"]),
                        padding="0.5em",
                        border_radius="50%",
                        _hover={"background": "#F3F4F6"},
                    ),
                    href="/messages",
                ),
                # User profile
                rx.cond(
                    AuthState.is_authenticated,
                    rx.link(
                        rx.hstack(
                            rx.vstack(
                                rx.text(
                                    ProfileState.display_name,
                                    font_weight="500",
                                    font_size="0.9em",
                                    color="#1F2937",
                                ),
                                rx.text(
                                    I18nState.txt_customer,
                                    font_size="0.75em",
                                    color=COLORS["gray"],
                                ),
                                spacing="0",
                                align_items="end",
                            ),
                            rx.cond(
                                ProfileState.avatar_url != "",
                                rx.image(
                                    src=ProfileState.avatar_url,
                                    width="36px",
                                    height="36px",
                                    border_radius="50%",
                                    object_fit="cover",
                                ),
                                rx.avatar(fallback="U", size="3"),
                            ),
                            spacing="2",
                            align="center",
                        ),
                        href="/profile",
                        _hover={"text_decoration": "none"},
                    ),
                    rx.link(
                        rx.button(I18nState.txt_sign_in, color_scheme="blue", size="2"),
                        href="/login",
                    ),
                ),
                spacing="4",
                align="center",
            ),
            width="100%",
            padding="0.75em 1.5em",
            align="center",
        ),
        background="white",
        border_bottom="1px solid #E5E7EB",
        position="fixed",
        top="0",
        left="250px",  # Offset by sidebar width
        right="0",
        z_index="99",
        display=["none", "none", "flex"],
    )


def desktop_welcome_hero() -> rx.Component:
    """Welcome hero card for desktop with user name"""
    from .state import AuthState, ProfileState

    return rx.box(
        rx.hstack(
            rx.vstack(
                rx.heading(
                    rx.cond(
                        AuthState.is_authenticated,
                        rx.fragment("Welcome back, ", ProfileState.welcome_name, "!"),
                        I18nState.txt_hero_title,
                    ),
                    size="6",
                    color="white",
                ),
                rx.text(
                    I18nState.txt_search_any_language,
                    color="rgba(255,255,255,0.9)",
                    font_size="0.95em",
                ),
                rx.link(
                    rx.button(
                        rx.hstack(
                            rx.text("✨"),
                            rx.text(I18nState.txt_try_smart_match),
                            spacing="2",
                        ),
                        variant="solid",
                        size="3",
                        style={
                            "background": "white",
                            "color": COLORS["primary"],
                            "border_radius": "10px",
                        },
                    ),
                    href="/smart-match",
                ),
                align_items="start",
                spacing="3",
            ),
            rx.spacer(),
            # Optional: Add illustration or icon here
            padding="2em",
            width="100%",
            align="center",
        ),
        background=f"linear-gradient(135deg, {COLORS['primary']} 0%, {COLORS['primary_light']} 100%)",
        border_radius="16px",
        width="100%",
        margin_bottom="1.5em",
        display=["none", "none", "flex"],
    )


def navbar() -> rx.Component:
    """Navigation bar - combines mobile header and desktop sidebar/header"""
    return rx.fragment(
        # Mobile header
        mobile_header(),
        # Desktop sidebar
        sidebar_nav(),
        # Desktop header
        desktop_header(),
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


def get_category_image(category: str) -> str:
    """Get placeholder image URL for a category"""
    return CATEGORY_IMAGES.get(category, CATEGORY_IMAGES["Other"])


def service_card_new(service: Dict) -> rx.Component:
    """Modern service card with image"""
    return rx.card(
        rx.link(
            rx.vstack(
                # Service image
                rx.box(
                    rx.image(
                        src=service.get(
                            "image_url",
                            rx.match(
                                service.get("category", "Other"),
                                ("Home Cleaning", CATEGORY_IMAGES["Home Cleaning"]),
                                ("Tutoring", CATEGORY_IMAGES["Tutoring"]),
                                ("Pet Sitting", CATEGORY_IMAGES["Pet Sitting"]),
                                ("Handyman", CATEGORY_IMAGES["Handyman"]),
                                ("Babysitting", CATEGORY_IMAGES["Babysitting"]),
                                ("Gardening", CATEGORY_IMAGES["Gardening"]),
                                CATEGORY_IMAGES["Other"],
                            ),
                        ),
                        width="100%",
                        height="140px",
                        object_fit="cover",
                        border_radius="12px 12px 0 0",
                        alt=service["title"],
                    ),
                    # Category badge overlay
                    rx.box(
                        rx.badge(
                            service.get("category", "Other"),
                            color_scheme="blue",
                            size="1",
                            variant="solid",
                        ),
                        position="absolute",
                        top="8px",
                        left="8px",
                    ),
                    position="relative",
                    width="100%",
                    margin="-16px",
                    margin_bottom="12px",
                ),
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
                    # Price display
                    rx.text(
                        "€",
                        service["price"],
                        "/hr",
                        color=COLORS["green"],
                        font_weight="bold",
                        font_size="1.1em",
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
            "overflow": "hidden",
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
    current_year = datetime.now().year
    return rx.box(
        rx.text(
            f"© {current_year} Bilimano. All rights reserved.",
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


def desktop_layout(*children, on_mount=None) -> rx.Component:
    """
    Full page layout with sidebar navigation for desktop.
    Handles mobile bottom nav and desktop sidebar offset automatically.
    """
    return rx.box(
        # Navigation (mobile header + desktop sidebar + desktop header)
        navbar(),
        # Main content wrapper with desktop offset
        rx.box(
            *children,
            # Mobile: no offset, Desktop: offset by sidebar width
            margin_left=["0", "0", "250px"],
            # Desktop: offset for fixed header
            padding_top=["0", "0", "60px"],
            # Mobile: extra padding for bottom nav
            padding_bottom=["80px", "80px", "0"],
            min_height="100vh",
            # Width accounts for sidebar on desktop
            width=["100%", "100%", "calc(100% - 250px)"],
        ),
        # Footer
        footer(),
        # Bottom navigation (mobile only)
        bottom_nav(),
        min_height="100vh",
        display="flex",
        flex_direction="column",
        background="#FAFAFA",
        overflow_x="hidden",
        on_mount=on_mount,
    )
