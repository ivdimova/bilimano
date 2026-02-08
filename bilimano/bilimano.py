"""
Bilimano - Reflex App
Main application file with all pages
"""

import reflex as rx
from .state import (
    AuthState, ServiceState, AddServiceState, ProfileState,
    ServiceDetailState, MessagesState, SmartMatchState, EditServiceState, CATEGORIES
)
from .components import (
    navbar, service_card, hero_section, auth_form, footer,
    bottom_nav, hero_card, categories_section, service_card_new,
    desktop_layout, desktop_welcome_hero, COLORS
)
from .i18n import I18nState


# ============== PAGES ==============

def index() -> rx.Component:
    """Home page - New mobile-first design with desktop sidebar"""
    return desktop_layout(
        # Mobile: Hero card
        rx.box(
            hero_section(),
            display=["block", "block", "none"],
        ),
        # Desktop content with consistent padding
        rx.box(
            # Desktop: Welcome hero
            desktop_welcome_hero(),
            # Featured services section
            rx.vstack(
                rx.hstack(
                    rx.heading(I18nState.txt_featured_services, size="5"),
                    rx.spacer(),
                    rx.link(
                        rx.text(I18nState.txt_view_all, color=COLORS["primary"], font_size="0.9em"),
                        href="/browse",
                    ),
                    width="100%",
                    align="center",
                ),
                # Service list (mobile) / grid (desktop)
                rx.cond(
                    ServiceState.is_loading,
                    rx.center(rx.spinner(size="3"), padding="2em", width="100%"),
                    rx.box(
                        # Mobile: vertical list
                        rx.vstack(
                            rx.foreach(
                                ServiceState.filtered_services,
                                service_card_new,
                            ),
                            spacing="3",
                            width="100%",
                            display=["flex", "flex", "none"],
                        ),
                        # Desktop: grid
                        rx.grid(
                            rx.foreach(
                                ServiceState.filtered_services,
                                service_card,
                            ),
                            columns="3",
                            spacing="4",
                            width="100%",
                            display=["none", "none", "grid"],
                        ),
                        width="100%",
                    ),
                ),
                spacing="3",
                width="100%",
            ),
            padding=["1em", "1em", "4em"],
            display=["none", "none", "block"],
            width="100%",
        ),
        # Categories section (mobile only)
        rx.box(
            categories_section(),
            display=["block", "block", "none"],
        ),
        # Mobile services section
        rx.box(
            rx.vstack(
                rx.hstack(
                    rx.heading(I18nState.txt_featured_services, size="5"),
                    rx.spacer(),
                    rx.link(
                        rx.text(I18nState.txt_view_all, color=COLORS["primary"], font_size="0.9em"),
                        href="/browse",
                    ),
                    width="100%",
                    align="center",
                ),
                rx.cond(
                    ServiceState.is_loading,
                    rx.center(rx.spinner(size="3"), padding="2em", width="100%"),
                    rx.vstack(
                        rx.foreach(
                            ServiceState.filtered_services,
                            service_card_new,
                        ),
                        spacing="3",
                        width="100%",
                    ),
                ),
                spacing="3",
                width="100%",
            ),
            padding="1em",
            display=["block", "block", "none"],
            width="100%",
        ),
        on_mount=[ServiceState.load_services, ProfileState.load_profile],
    )


def login_page() -> rx.Component:
    """Login/Signup page"""
    return rx.box(
        navbar(),
        # Main content with desktop offset
        rx.box(
            rx.center(
                auth_form(),
                padding="4em 1em",
                padding_bottom=["100px", "100px", "4em"],
                min_height="80vh",
            ),
            # Desktop offset for sidebar and header
            margin_left=["0", "0", "250px"],
            padding_top=["0", "0", "60px"],
        ),
        footer(),
        bottom_nav(),
        min_height="100vh",
        display="flex",
        flex_direction="column",
        background="#FAFAFA",
    )


def browse_page() -> rx.Component:
    """Browse services page"""

    # Browse hero section
    def browse_hero() -> rx.Component:
        return rx.box(
            rx.hstack(
                rx.vstack(
                    rx.heading(
                        rx.fragment("🔍 ", I18nState.txt_browse_services),
                        size="6",
                        color="white",
                    ),
                    rx.text(
                        I18nState.txt_find_provider,
                        color="rgba(255,255,255,0.9)",
                        font_size="0.95em",
                    ),
                    align_items="start",
                    spacing="3",
                ),
                rx.spacer(),
                rx.box(
                    rx.text("🛒", font_size="3em"),
                    display=["none", "none", "block"],
                ),
                width="100%",
                align="center",
            ),
            background=f"linear-gradient(135deg, {COLORS['primary']} 0%, {COLORS['primary_light']} 100%)",
            padding="2em",
            border_radius="15px",
            margin_bottom="1.5em",
            width="100%",
        )

    # Filters component
    def browse_filters() -> rx.Component:
        return rx.vstack(
            # Search bar
            rx.box(
                rx.hstack(
                    rx.icon("search", size=18, color=COLORS["gray"]),
                    rx.input(
                        placeholder=I18nState.txt_search_placeholder,
                        value=ServiceState.search_query,
                        on_change=ServiceState.set_search_query,
                        width="100%",
                        size="3",
                        variant="soft",
                        style={"border": "none", "background": "transparent"},
                    ),
                    padding="0.25em 1em",
                    align="center",
                ),
                background="white",
                border_radius="12px",
                border="1px solid #E5E7EB",
                width="100%",
            ),
            # Category filter
            rx.select.root(
                rx.select.trigger(
                    width="100%",
                    style={"border_radius": "12px"},
                ),
                rx.select.content(
                    rx.foreach(
                        ServiceState.translated_categories,
                        lambda cat: rx.select.item(
                            cat["label"],
                            value=cat["value"],
                        ),
                    ),
                ),
                value=ServiceState.selected_category,
                on_change=ServiceState.set_selected_category,
                size="3",
            ),
            spacing="3",
            width="100%",
            margin_bottom="1em",
        )

    # Services list component
    def services_list() -> rx.Component:
        return rx.cond(
            ServiceState.is_loading,
            rx.center(rx.spinner(size="3"), padding="4em"),
            rx.cond(
                ServiceState.filtered_services.length() > 0,
                rx.box(
                    # Mobile: vertical list
                    rx.vstack(
                        rx.foreach(ServiceState.filtered_services, service_card_new),
                        spacing="3",
                        width="100%",
                        display=["flex", "flex", "none"],
                    ),
                    # Desktop: grid
                    rx.grid(
                        rx.foreach(ServiceState.filtered_services, service_card),
                        columns="3",
                        spacing="4",
                        width="100%",
                        display=["none", "none", "grid"],
                    ),
                    width="100%",
                ),
                rx.center(
                    rx.vstack(
                        rx.text("😕", font_size="3em"),
                        rx.text(I18nState.txt_no_services, color="gray"),
                        align="center",
                    ),
                    padding="4em",
                ),
            ),
        )

    return desktop_layout(
        rx.box(
            # Desktop content
            rx.box(
                browse_hero(),
                browse_filters(),
                services_list(),
                padding=["1em", "1em", "4em"],
                display=["none", "none", "block"],
                width="100%",
            ),
            # Mobile content
            rx.box(
                rx.vstack(
                    # Mobile hero
                    rx.box(
                        rx.vstack(
                            rx.heading(
                                rx.fragment("🔍 ", I18nState.txt_browse_services),
                                size="5",
                                color="white",
                            ),
                            rx.text(
                                I18nState.txt_find_provider,
                                color="rgba(255,255,255,0.9)",
                                font_size="0.9em",
                            ),
                            align="center",
                            spacing="2",
                        ),
                        background=f"linear-gradient(135deg, {COLORS['primary']} 0%, {COLORS['primary_light']} 100%)",
                        padding="1.5em",
                        border_radius="12px",
                        width="100%",
                    ),
                    browse_filters(),
                    services_list(),
                    spacing="3",
                    width="100%",
                ),
                padding="1em",
                display=["block", "block", "none"],
                width="100%",
            ),
        ),
        on_mount=ServiceState.load_services,
    )


def profile_page() -> rx.Component:
    """User profile page with editing"""

    # Profile hero section
    def profile_hero() -> rx.Component:
        return rx.box(
            rx.hstack(
                rx.vstack(
                    rx.heading(
                        rx.fragment("👤 ", I18nState.txt_profile),
                        size="6",
                        color="white",
                    ),
                    rx.text(
                        I18nState.txt_manage_account,
                        color="rgba(255,255,255,0.9)",
                        font_size="0.95em",
                    ),
                    align_items="start",
                    spacing="3",
                ),
                rx.spacer(),
                rx.box(
                    rx.cond(
                        ProfileState.avatar_url != "",
                        rx.image(
                            src=ProfileState.avatar_url,
                            width="60px",
                            height="60px",
                            border_radius="50%",
                            object_fit="cover",
                            border="3px solid white",
                        ),
                        rx.avatar(fallback="U", size="6"),
                    ),
                    display=["none", "none", "block"],
                ),
                width="100%",
                align="center",
            ),
            background=f"linear-gradient(135deg, {COLORS['primary']} 0%, {COLORS['primary_light']} 100%)",
            padding="2em",
            border_radius="15px",
            margin_bottom="1.5em",
            width="100%",
        )

    # Profile card component
    def profile_card() -> rx.Component:
        return rx.card(
            rx.vstack(
                # Avatar and basic info
                rx.hstack(
                    rx.vstack(
                        rx.cond(
                            ProfileState.avatar_url != "",
                            rx.image(
                                src=ProfileState.avatar_url,
                                width="80px",
                                height="80px",
                                border_radius="50%",
                                object_fit="cover",
                            ),
                            rx.avatar(
                                fallback="U",
                                size="7",
                            ),
                        ),
                        # Compact upload/remove buttons
                        rx.hstack(
                            rx.upload(
                                rx.text(
                                    "📷",
                                    cursor="pointer",
                                    _hover={"opacity": 0.7},
                                ),
                                id="avatar_upload",
                                accept={
                                    "image/png": [".png"],
                                    "image/jpeg": [".jpg", ".jpeg"],
                                    "image/gif": [".gif"],
                                },
                                max_files=1,
                                on_drop=ProfileState.handle_avatar_upload(
                                    rx.upload_files(upload_id="avatar_upload")
                                ),
                                border="none",
                                padding="0",
                            ),
                            rx.cond(
                                ProfileState.avatar_url != "",
                                rx.text(
                                    "🗑️",
                                    cursor="pointer",
                                    on_click=ProfileState.remove_avatar,
                                    _hover={"opacity": 0.7},
                                ),
                            ),
                            spacing="2",
                        ),
                        align="center",
                        spacing="2",
                    ),
                    rx.vstack(
                        rx.heading(
                            rx.cond(
                                ProfileState.display_name != "",
                                ProfileState.display_name,
                                ProfileState.user.get("email", "User"),
                            ),
                            size="5",
                        ),
                        rx.text(ProfileState.user.get("email", ""), color="gray"),
                        rx.hstack(
                            rx.cond(
                                ProfileState.first_name != "",
                                rx.text(ProfileState.first_name, font_weight="500"),
                            ),
                            rx.cond(
                                ProfileState.last_name != "",
                                rx.text(ProfileState.last_name, font_weight="500"),
                            ),
                            spacing="2",
                        ),
                        align_items="start",
                        spacing="1",
                    ),
                    spacing="4",
                    width="100%",
                ),
                rx.divider(width="100%"),
                # Messages
                rx.cond(
                    ProfileState.error_message != "",
                    rx.callout(
                        ProfileState.error_message,
                        icon="x",
                        color="red",
                        width="100%",
                    ),
                ),
                rx.cond(
                    ProfileState.success_message != "",
                    rx.callout(
                        ProfileState.success_message,
                        icon="check",
                        color="green",
                        width="100%",
                    ),
                ),
                # Edit form (conditionally shown)
                rx.cond(
                    ProfileState.show_edit_form,
                    rx.vstack(
                        rx.heading(I18nState.txt_edit_profile, size="4"),
                        rx.vstack(
                            rx.text(I18nState.txt_first_name, font_weight="bold", font_size="0.9em"),
                            rx.input(
                                value=ProfileState.first_name,
                                on_change=ProfileState.set_first_name,
                                width="100%",
                            ),
                            align_items="start",
                            width="100%",
                        ),
                        rx.vstack(
                            rx.text(I18nState.txt_last_name, font_weight="bold", font_size="0.9em"),
                            rx.input(
                                value=ProfileState.last_name,
                                on_change=ProfileState.set_last_name,
                                width="100%",
                            ),
                            align_items="start",
                            width="100%",
                        ),
                        rx.vstack(
                            rx.text(I18nState.txt_display_name, font_weight="bold", font_size="0.9em"),
                            rx.input(
                                value=ProfileState.display_name,
                                on_change=ProfileState.set_display_name,
                                width="100%",
                            ),
                            align_items="start",
                            width="100%",
                        ),
                        rx.hstack(
                            rx.button(
                                I18nState.txt_save_changes,
                                on_click=ProfileState.save_profile,
                                color_scheme="blue",
                                loading=ProfileState.is_saving,
                            ),
                            rx.button(
                                I18nState.txt_cancel,
                                on_click=ProfileState.toggle_edit_form,
                                variant="outline",
                            ),
                            spacing="3",
                        ),
                        spacing="3",
                        width="100%",
                        padding="4",
                        background="#f8f9fa",
                        border_radius="8px",
                    ),
                ),
                # Action buttons
                rx.hstack(
                    rx.cond(
                        ~ProfileState.show_edit_form,
                        rx.button(
                            I18nState.txt_edit_profile,
                            on_click=ProfileState.toggle_edit_form,
                            variant="outline",
                            color_scheme="blue",
                        ),
                    ),
                    rx.button(
                        I18nState.txt_sign_out,
                        on_click=ProfileState.sign_out,
                        variant="outline",
                        color_scheme="red",
                    ),
                    spacing="3",
                ),
                spacing="4",
                width="100%",
                padding="6",
            ),
            width="100%",
        )

    # Services card component
    def services_card() -> rx.Component:
        return rx.card(
            rx.vstack(
                rx.hstack(
                    rx.heading(I18nState.txt_my_services, size="5"),
                    rx.spacer(),
                    rx.link(
                        rx.button(I18nState.txt_add_new, size="2", color_scheme="blue"),
                        href="/add-service",
                    ),
                    width="100%",
                ),
                rx.divider(width="100%"),
                rx.cond(
                    ProfileState.my_services.length() > 0,
                    rx.vstack(
                        rx.foreach(
                            ProfileState.my_services,
                            lambda service: rx.hstack(
                                rx.vstack(
                                    rx.text(service["title"], font_weight="bold"),
                                    rx.text(service["category"], color="gray", font_size="0.85em"),
                                    align_items="start",
                                    spacing="1",
                                ),
                                rx.spacer(),
                                rx.text(service["location"], color="gray", font_size="0.85em"),
                                # Edit and Delete buttons
                                rx.hstack(
                                    rx.link(
                                        rx.button(
                                            rx.icon("pencil", size=14),
                                            size="1",
                                            variant="ghost",
                                            color_scheme="blue",
                                        ),
                                        href=f"/edit-service/{service['id']}",
                                    ),
                                    rx.button(
                                        rx.icon("trash-2", size=14),
                                        size="1",
                                        variant="ghost",
                                        color_scheme="red",
                                        on_click=lambda s=service: ProfileState.delete_service(s["id"]),
                                    ),
                                    spacing="1",
                                ),
                                width="100%",
                                padding="3",
                                border_bottom="1px solid #eee",
                                align="center",
                            ),
                        ),
                        width="100%",
                        spacing="0",
                    ),
                    rx.center(
                        rx.vstack(
                            rx.text("📭", font_size="2em"),
                            rx.text(I18nState.txt_no_services_yet, color="gray"),
                            rx.link(
                                rx.button(I18nState.txt_create_first_service, size="2"),
                                href="/add-service",
                            ),
                            align="center",
                            spacing="2",
                        ),
                        padding="4",
                    ),
                ),
                spacing="4",
                width="100%",
                padding="6",
            ),
            width="100%",
        )

    return desktop_layout(
        # Auth check - not authenticated
        rx.cond(
            ~ProfileState.is_authenticated,
            rx.center(
                rx.card(
                    rx.vstack(
                        rx.text("🔒", font_size="3em"),
                        rx.heading(I18nState.txt_sign_in_required, size="5"),
                        rx.text(I18nState.txt_sign_in_to_view, color="gray"),
                        rx.link(
                            rx.button(I18nState.txt_sign_in, color_scheme="blue", size="3"),
                            href="/login",
                        ),
                        spacing="4",
                        align="center",
                        padding="6",
                    ),
                ),
                padding="4em",
                min_height="60vh",
            ),
            # Authenticated - show profile
            rx.box(
                # Desktop content
                rx.box(
                    profile_hero(),
                    # Two column layout on desktop
                    rx.grid(
                        profile_card(),
                        services_card(),
                        columns="2",
                        spacing="4",
                        width="100%",
                    ),
                    padding=["1em", "1em", "4em"],
                    display=["none", "none", "block"],
                    width="100%",
                ),
                # Mobile content
                rx.box(
                    rx.vstack(
                        # Mobile hero
                        rx.box(
                            rx.vstack(
                                rx.heading(
                                    rx.fragment("👤 ", I18nState.txt_profile),
                                    size="5",
                                    color="white",
                                ),
                                rx.text(
                                    I18nState.txt_manage_account,
                                    color="rgba(255,255,255,0.9)",
                                    font_size="0.9em",
                                ),
                                align="center",
                                spacing="2",
                            ),
                            background=f"linear-gradient(135deg, {COLORS['primary']} 0%, {COLORS['primary_light']} 100%)",
                            padding="1.5em",
                            border_radius="12px",
                            width="100%",
                        ),
                        profile_card(),
                        services_card(),
                        spacing="3",
                        width="100%",
                    ),
                    padding="1em",
                    display=["block", "block", "none"],
                    width="100%",
                ),
            ),
        ),
        on_mount=ProfileState.load_profile,
    )


def add_service_page() -> rx.Component:
    """Add Service page - create new service listings"""

    # Add service hero section
    def add_service_hero() -> rx.Component:
        return rx.box(
            rx.hstack(
                rx.vstack(
                    rx.heading(
                        rx.fragment("➕ ", I18nState.txt_add_service),
                        size="6",
                        color="white",
                    ),
                    rx.text(
                        I18nState.txt_share_skills,
                        color="rgba(255,255,255,0.9)",
                        font_size="0.95em",
                    ),
                    align_items="start",
                    spacing="3",
                ),
                rx.spacer(),
                rx.box(
                    rx.text("🛠️", font_size="3em"),
                    display=["none", "none", "block"],
                ),
                width="100%",
                align="center",
            ),
            background=f"linear-gradient(135deg, {COLORS['primary']} 0%, {COLORS['primary_light']} 100%)",
            padding="2em",
            border_radius="15px",
            margin_bottom="1.5em",
            width="100%",
        )

    # Service form component
    def service_form() -> rx.Component:
        return rx.card(
            rx.vstack(
                rx.heading(I18nState.txt_service_details, size="5"),
                # Error message
                rx.cond(
                    AddServiceState.error_message != "",
                    rx.callout(
                        AddServiceState.error_message,
                        icon="triangle_alert",
                        color="red",
                        width="100%",
                    ),
                ),
                # Success message
                rx.cond(
                    AddServiceState.success_message != "",
                    rx.callout(
                        AddServiceState.success_message,
                        icon="check",
                        color="green",
                        width="100%",
                    ),
                ),
                # Title
                rx.vstack(
                    rx.text(I18nState.txt_service_title + " *", font_weight="bold", font_size="0.9em"),
                    rx.input(
                        value=AddServiceState.title,
                        on_change=AddServiceState.set_title,
                        width="100%",
                        size="3",
                    ),
                    align_items="start",
                    width="100%",
                ),
                # Category
                rx.vstack(
                    rx.text(I18nState.txt_category + " *", font_weight="bold", font_size="0.9em"),
                    rx.select(
                        CATEGORIES,
                        value=AddServiceState.category,
                        on_change=AddServiceState.set_category,
                        width="100%",
                        size="3",
                    ),
                    align_items="start",
                    width="100%",
                ),
                # Description
                rx.vstack(
                    rx.text(I18nState.txt_description + " *", font_weight="bold", font_size="0.9em"),
                    rx.text_area(
                        value=AddServiceState.description,
                        on_change=AddServiceState.set_description,
                        width="100%",
                        min_height="120px",
                    ),
                    align_items="start",
                    width="100%",
                ),
                # Location
                rx.vstack(
                    rx.text(I18nState.txt_location + " *", font_weight="bold", font_size="0.9em"),
                    rx.input(
                        value=AddServiceState.location,
                        on_change=AddServiceState.set_location,
                        width="100%",
                        size="3",
                    ),
                    align_items="start",
                    width="100%",
                ),
                # Price and Contact in row
                rx.hstack(
                    rx.vstack(
                        rx.text(I18nState.txt_price + " ($)", font_weight="bold", font_size="0.9em"),
                        rx.input(
                            value=AddServiceState.price,
                            on_change=AddServiceState.set_price,
                            width="100%",
                            size="3",
                            type="number",
                        ),
                        align_items="start",
                        width="100%",
                    ),
                    rx.vstack(
                        rx.text(I18nState.txt_contact_info, font_weight="bold", font_size="0.9em"),
                        rx.input(
                            value=AddServiceState.contact_info,
                            on_change=AddServiceState.set_contact_info,
                            width="100%",
                            size="3",
                        ),
                        align_items="start",
                        width="100%",
                    ),
                    spacing="4",
                    width="100%",
                ),
                rx.divider(width="100%"),
                # Submit button
                rx.button(
                    I18nState.txt_create_listing,
                    on_click=AddServiceState.submit_service,
                    width="100%",
                    size="3",
                    color_scheme="blue",
                    loading=AddServiceState.is_submitting,
                ),
                rx.text(
                    I18nState.txt_required_fields,
                    color="gray",
                    font_size="0.8em",
                ),
                spacing="4",
                width="100%",
                padding="6",
            ),
            width="100%",
        )

    return desktop_layout(
        # Auth check - not authenticated
        rx.cond(
            ~AddServiceState.is_authenticated,
            rx.center(
                rx.card(
                    rx.vstack(
                        rx.text("🔒", font_size="3em"),
                        rx.heading(I18nState.txt_sign_in_required, size="5"),
                        rx.text(
                            I18nState.txt_sign_in_to_view,
                            color="gray",
                            text_align="center",
                        ),
                        rx.link(
                            rx.button(
                                I18nState.txt_sign_in,
                                color_scheme="blue",
                                size="3",
                            ),
                            href="/login",
                        ),
                        spacing="4",
                        align="center",
                        padding="6",
                    ),
                ),
                padding="4em",
                min_height="60vh",
            ),
            # Authenticated - show form
            rx.box(
                # Desktop content
                rx.box(
                    add_service_hero(),
                    service_form(),
                    padding=["1em", "1em", "4em"],
                    display=["none", "none", "block"],
                    width="100%",
                ),
                # Mobile content
                rx.box(
                    rx.vstack(
                        # Mobile hero
                        rx.box(
                            rx.vstack(
                                rx.heading(
                                    rx.fragment("➕ ", I18nState.txt_add_service),
                                    size="5",
                                    color="white",
                                ),
                                rx.text(
                                    I18nState.txt_share_skills,
                                    color="rgba(255,255,255,0.9)",
                                    font_size="0.9em",
                                ),
                                align="center",
                                spacing="2",
                            ),
                            background=f"linear-gradient(135deg, {COLORS['primary']} 0%, {COLORS['primary_light']} 100%)",
                            padding="1.5em",
                            border_radius="12px",
                            width="100%",
                        ),
                        service_form(),
                        spacing="3",
                        width="100%",
                    ),
                    padding="1em",
                    display=["block", "block", "none"],
                    width="100%",
                ),
            ),
        ),
    )


def edit_service_page() -> rx.Component:
    """Edit Service page - modify existing service listings"""

    # Edit service hero section
    def edit_service_hero() -> rx.Component:
        return rx.box(
            rx.hstack(
                rx.vstack(
                    rx.heading(
                        rx.fragment("✏️ ", I18nState.txt_edit_service),
                        size="6",
                        color="white",
                    ),
                    rx.text(
                        I18nState.txt_update_listing,
                        color="rgba(255,255,255,0.9)",
                        font_size="0.95em",
                    ),
                    align_items="start",
                    spacing="3",
                ),
                rx.spacer(),
                rx.box(
                    rx.text("🛠️", font_size="3em"),
                    display=["none", "none", "block"],
                ),
                width="100%",
                align="center",
            ),
            background=f"linear-gradient(135deg, {COLORS['primary']} 0%, {COLORS['primary_light']} 100%)",
            padding="2em",
            border_radius="15px",
            margin_bottom="1.5em",
            width="100%",
        )

    # Edit service form component
    def edit_service_form() -> rx.Component:
        return rx.cond(
            EditServiceState.is_loading,
            rx.center(rx.spinner(size="3"), padding="4em"),
            rx.card(
                rx.vstack(
                    rx.heading(I18nState.txt_service_details, size="5"),
                    # Error message
                    rx.cond(
                        EditServiceState.error_message != "",
                        rx.callout(
                            EditServiceState.error_message,
                            icon="triangle_alert",
                            color="red",
                            width="100%",
                        ),
                    ),
                    # Success message
                    rx.cond(
                        EditServiceState.success_message != "",
                        rx.callout(
                            EditServiceState.success_message,
                            icon="check",
                            color="green",
                            width="100%",
                        ),
                    ),
                    # Title
                    rx.vstack(
                        rx.text(I18nState.txt_service_title + " *", font_weight="bold", font_size="0.9em"),
                        rx.input(
                            value=EditServiceState.title,
                            on_change=EditServiceState.set_title,
                            width="100%",
                            size="3",
                        ),
                        align_items="start",
                        width="100%",
                    ),
                    # Category
                    rx.vstack(
                        rx.text(I18nState.txt_category + " *", font_weight="bold", font_size="0.9em"),
                        rx.select(
                            CATEGORIES,
                            value=EditServiceState.category,
                            on_change=EditServiceState.set_category,
                            width="100%",
                            size="3",
                        ),
                        align_items="start",
                        width="100%",
                    ),
                    # Description
                    rx.vstack(
                        rx.text(I18nState.txt_description + " *", font_weight="bold", font_size="0.9em"),
                        rx.text_area(
                            value=EditServiceState.description,
                            on_change=EditServiceState.set_description,
                            width="100%",
                            min_height="120px",
                        ),
                        align_items="start",
                        width="100%",
                    ),
                    # Location
                    rx.vstack(
                        rx.text(I18nState.txt_location + " *", font_weight="bold", font_size="0.9em"),
                        rx.input(
                            value=EditServiceState.location,
                            on_change=EditServiceState.set_location,
                            width="100%",
                            size="3",
                        ),
                        align_items="start",
                        width="100%",
                    ),
                    # Price and Contact in row
                    rx.hstack(
                        rx.vstack(
                            rx.text(I18nState.txt_price + " ($)", font_weight="bold", font_size="0.9em"),
                            rx.input(
                                value=EditServiceState.price,
                                on_change=EditServiceState.set_price,
                                width="100%",
                                size="3",
                                type="number",
                            ),
                            align_items="start",
                            width="100%",
                        ),
                        rx.vstack(
                            rx.text(I18nState.txt_contact_info, font_weight="bold", font_size="0.9em"),
                            rx.input(
                                value=EditServiceState.contact_info,
                                on_change=EditServiceState.set_contact_info,
                                width="100%",
                                size="3",
                            ),
                            align_items="start",
                            width="100%",
                        ),
                        spacing="4",
                        width="100%",
                    ),
                    rx.divider(width="100%"),
                    # Action buttons
                    rx.hstack(
                        rx.button(
                            I18nState.txt_save_changes,
                            on_click=EditServiceState.save_service,
                            width="100%",
                            size="3",
                            color_scheme="blue",
                            loading=EditServiceState.is_submitting,
                        ),
                        rx.button(
                            I18nState.txt_delete,
                            on_click=EditServiceState.delete_service,
                            size="3",
                            color_scheme="red",
                            variant="outline",
                        ),
                        spacing="3",
                        width="100%",
                    ),
                    rx.link(
                        rx.text(I18nState.txt_cancel, color="gray"),
                        href="/profile",
                    ),
                    spacing="4",
                    width="100%",
                    padding="6",
                ),
                width="100%",
            ),
        )

    return desktop_layout(
        # Auth check - not authenticated
        rx.cond(
            ~EditServiceState.is_authenticated,
            rx.center(
                rx.card(
                    rx.vstack(
                        rx.text("🔒", font_size="3em"),
                        rx.heading(I18nState.txt_sign_in_required, size="5"),
                        rx.text(
                            I18nState.txt_sign_in_to_view,
                            color="gray",
                            text_align="center",
                        ),
                        rx.link(
                            rx.button(
                                I18nState.txt_sign_in,
                                color_scheme="blue",
                                size="3",
                            ),
                            href="/login",
                        ),
                        spacing="4",
                        align="center",
                        padding="6",
                    ),
                ),
                padding="4em",
                min_height="60vh",
            ),
            # Authenticated - show form
            rx.box(
                # Desktop content
                rx.box(
                    edit_service_hero(),
                    edit_service_form(),
                    padding=["1em", "1em", "4em"],
                    display=["none", "none", "block"],
                    width="100%",
                ),
                # Mobile content
                rx.box(
                    rx.vstack(
                        # Mobile hero
                        rx.box(
                            rx.vstack(
                                rx.heading(
                                    rx.fragment("✏️ ", I18nState.txt_edit_service),
                                    size="5",
                                    color="white",
                                ),
                                rx.text(
                                    I18nState.txt_update_listing,
                                    color="rgba(255,255,255,0.9)",
                                    font_size="0.9em",
                                ),
                                align="center",
                                spacing="2",
                            ),
                            background=f"linear-gradient(135deg, {COLORS['primary']} 0%, {COLORS['primary_light']} 100%)",
                            padding="1.5em",
                            border_radius="12px",
                            width="100%",
                        ),
                        edit_service_form(),
                        spacing="3",
                        width="100%",
                    ),
                    padding="1em",
                    display=["block", "block", "none"],
                    width="100%",
                ),
            ),
        ),
        on_mount=EditServiceState.load_service,
    )


def service_detail_page() -> rx.Component:
    """Service detail page with full info and contact button"""
    return rx.box(
        navbar(),
        # Main content with desktop offset
        rx.box(
            # Loading state
            rx.cond(
                ServiceDetailState.is_loading,
                rx.center(
                    rx.spinner(size="3"),
                    padding="4em",
                    min_height="60vh",
                ),
                # Error state
                rx.cond(
                    ServiceDetailState.error_message != "",
                    rx.center(
                        rx.vstack(
                            rx.text("😕", font_size="3em"),
                            rx.heading(I18nState.txt_no_services, size="5"),
                            rx.text(ServiceDetailState.error_message, color="gray"),
                            rx.link(
                                rx.button(I18nState.txt_browse_services, color_scheme="blue"),
                                href="/browse",
                            ),
                            spacing="4",
                            align="center",
                        ),
                        padding="4em",
                        min_height="60vh",
                    ),
                    # Service found - show details
                    rx.box(
                        # Header with service title (mobile only)
                        rx.box(
                            rx.vstack(
                                rx.heading(ServiceDetailState.service.get("title", "Service"), size="7", color="white"),
                                rx.hstack(
                                rx.text(ServiceDetailState.translated_category, color="rgba(255,255,255,0.9)"),
                                rx.text("•", color="rgba(255,255,255,0.7)"),
                                rx.text(ServiceDetailState.service.get("location", ""), color="rgba(255,255,255,0.9)"),
                                spacing="2",
                            ),
                            padding="3em 1em",
                            align="center",
                        ),
                        background="linear-gradient(135deg, #4F7DF3 0%, #6B8FF7 100%)",
                        width="100%",
                    ),
                    # Content
                    rx.center(
                        rx.vstack(
                            # Main info card
                            rx.card(
                                rx.vstack(
                                    # Price and rating row
                                    rx.hstack(
                                        rx.vstack(
                                            rx.text(I18nState.txt_price, color="gray", font_size="0.85em"),
                                            rx.hstack(
                                                rx.text("$", size="5", color="#4F7DF3", font_weight="bold"),
                                                rx.text(
                                                    ServiceDetailState.service.get("price", 0),
                                                    size="5",
                                                    color="#4F7DF3",
                                                    font_weight="bold",
                                                ),
                                                spacing="0",
                                            ),
                                            align_items="start",
                                        ),
                                        rx.spacer(),
                                        rx.vstack(
                                            rx.text(I18nState.txt_rating, color="gray", font_size="0.85em"),
                                            rx.hstack(
                                                rx.text("⭐", font_size="1.2em"),
                                                rx.text(
                                                    ServiceDetailState.service.get("average_rating", 0),
                                                    font_weight="bold",
                                                ),
                                                rx.text("(", color="gray", font_size="0.85em"),
                                                rx.text(
                                                    ServiceDetailState.service.get("review_count", 0),
                                                    color="gray",
                                                    font_size="0.85em",
                                                ),
                                                rx.text(I18nState.txt_reviews, color="gray", font_size="0.85em"),
                                                rx.text(")", color="gray", font_size="0.85em"),
                                                spacing="1",
                                                align="center",
                                            ),
                                            align_items="end",
                                        ),
                                        width="100%",
                                    ),
                                    rx.divider(width="100%"),
                                    # Description
                                    rx.vstack(
                                        rx.text(I18nState.txt_description, font_weight="bold"),
                                        rx.text(
                                            ServiceDetailState.service.get("description", ""),
                                            color="gray",
                                            white_space="pre-wrap",
                                        ),
                                        align_items="start",
                                        width="100%",
                                    ),
                                    rx.divider(width="100%"),
                                    # Provider info
                                    rx.vstack(
                                        rx.text(I18nState.txt_provider, font_weight="bold"),
                                        rx.hstack(
                                            rx.avatar(
                                                src=ServiceDetailState.provider.get("avatar_url", ""),
                                                fallback="U",
                                                size="5",
                                            ),
                                            rx.vstack(
                                                rx.text(
                                                    rx.cond(
                                                        ServiceDetailState.provider.get("display_name", "") != "",
                                                        ServiceDetailState.provider.get("display_name", ""),
                                                        ServiceDetailState.provider.get("email", "Provider"),
                                                    ),
                                                    font_weight="500",
                                                ),
                                                rx.hstack(
                                                    rx.cond(
                                                        ServiceDetailState.provider.get("first_name", "") != "",
                                                        rx.text(ServiceDetailState.provider.get("first_name", ""), color="gray", font_size="0.9em"),
                                                    ),
                                                    rx.cond(
                                                        ServiceDetailState.provider.get("last_name", "") != "",
                                                        rx.text(ServiceDetailState.provider.get("last_name", ""), color="gray", font_size="0.9em"),
                                                    ),
                                                    spacing="1",
                                                ),
                                                align_items="start",
                                                spacing="0",
                                            ),
                                            spacing="3",
                                        ),
                                        align_items="start",
                                        width="100%",
                                    ),
                                    spacing="4",
                                    width="100%",
                                    padding="6",
                                ),
                                width="100%",
                                max_width="700px",
                            ),
                            # Contact button
                            rx.cond(
                                ServiceDetailState.is_authenticated,
                                rx.cond(
                                    ServiceDetailState.user.get("user_id", "") != ServiceDetailState.service.get("user_id", ""),
                                    rx.button(
                                        rx.hstack(
                                            rx.text("💬"),
                                            rx.text(I18nState.txt_contact_provider),
                                            spacing="2",
                                        ),
                                        size="3",
                                        color_scheme="blue",
                                        width="100%",
                                        max_width="700px",
                                        on_click=ServiceDetailState.contact_provider,
                                    ),
                                    rx.text(I18nState.txt_my_services, color="gray"),
                                ),
                                rx.link(
                                    rx.button(
                                        I18nState.txt_sign_in,
                                        size="3",
                                        variant="outline",
                                        width="100%",
                                        max_width="700px",
                                    ),
                                    href="/login",
                                    width="100%",
                                    max_width="700px",
                                ),
                            ),
                            # Back link
                            rx.link(
                                rx.hstack(
                                    rx.text("←"),
                                    rx.text(I18nState.txt_back_to_browse),
                                    spacing="1",
                                    color="gray",
                                    _hover={"color": "#4F7DF3"},
                                ),
                                href="/browse",
                                margin_top="2em",
                            ),
                            spacing="4",
                            align="center",
                            width="100%",
                            padding="2em 1em",
                        ),
                    ),
                ),
            ),
        ),
        # Desktop offset for sidebar and header
        margin_left=["0", "0", "250px"],
        padding_top=["0", "0", "60px"],
        padding_bottom=["80px", "80px", "0"],
        ),
        footer(),
        bottom_nav(),
        min_height="100vh",
        display="flex",
        flex_direction="column",
        background="#FAFAFA",
    )


# ============== MESSAGES PAGE ==============

def chat_message(msg: dict, user_id: str) -> rx.Component:
    """Render a single chat message"""
    sender_id = msg.get("sender_id", "")
    is_own = sender_id == user_id
    msg_lang = msg.get("language", "en")
    translated_text = msg.get("translated_text", msg.get("text", ""))
    original_text = msg.get("text", "")
    show_original = msg_lang != MessagesState.current_language
    timestamp = msg.get("timestamp", "")

    return rx.box(
        rx.vstack(
            # Message bubble
            rx.box(
                rx.text(
                    translated_text,
                    color=rx.cond(is_own, "white", "black"),
                ),
                background=rx.cond(is_own, "#4F7DF3", "#f0f0f0"),
                padding="0.75em 1em",
                border_radius="15px",
                max_width="80%",
            ),
            # Show original if translated
            rx.cond(
                show_original,
                rx.box(
                    rx.text(
                        original_text,
                        font_size="0.75em",
                        color="gray",
                        font_style="italic",
                    ),
                    padding_top="0.25em",
                ),
            ),
            # Timestamp
            rx.text(
                timestamp,
                font_size="0.7em",
                color="gray",
            ),
            align_items=rx.cond(is_own, "flex-end", "flex-start"),
            width="100%",
        ),
        width="100%",
        display="flex",
        justify_content=rx.cond(is_own, "flex-end", "flex-start"),
        padding="0.5em 0",
    )


def chat_list_item(chat: dict) -> rx.Component:
    """Render a chat list item"""
    chat_id = chat.get("id", "")
    is_selected = MessagesState.selected_chat_id == chat_id

    # Get other participant name - we'll show it from the chat data
    return rx.box(
        rx.hstack(
            rx.avatar(
                fallback="U",
                size="3",
            ),
            rx.vstack(
                rx.hstack(
                    rx.text(
                        chat.get("other_user_name", "User"),
                        font_weight="bold",
                        font_size="0.95em",
                    ),
                    rx.spacer(),
                    rx.text(
                        chat.get("last_message_at", ""),
                        font_size="0.75em",
                        color="gray",
                    ),
                    width="100%",
                ),
                rx.text(
                    f"{chat.get('message_count', 0)} messages",
                    font_size="0.8em",
                    color="gray",
                ),
                align_items="start",
                spacing="0",
                flex="1",
            ),
            spacing="3",
            width="100%",
            align="center",
        ),
        padding="1em",
        background=rx.cond(is_selected, "#e8f0fe", "white"),
        border_bottom="1px solid #eee",
        cursor="pointer",
        _hover={"background": "#f5f5f5"},
        on_click=lambda: MessagesState.select_chat(chat_id),
    )


def messages_page() -> rx.Component:
    """Messages/Chat page"""

    # Messages hero section
    def messages_hero() -> rx.Component:
        return rx.box(
            rx.hstack(
                rx.vstack(
                    rx.heading(
                        rx.fragment("💬 ", I18nState.txt_messages),
                        size="6",
                        color="white",
                    ),
                    rx.text(
                        I18nState.txt_conversations,
                        color="rgba(255,255,255,0.9)",
                        font_size="0.95em",
                    ),
                    rx.cond(
                        MessagesState.is_gemini_enabled,
                        rx.badge("🤖 AI Translation", color_scheme="green", size="2"),
                    ),
                    align_items="start",
                    spacing="3",
                ),
                rx.spacer(),
                rx.box(
                    rx.text("📨", font_size="3em"),
                    display=["none", "none", "block"],
                ),
                width="100%",
                align="center",
            ),
            background=f"linear-gradient(135deg, {COLORS['primary']} 0%, {COLORS['primary_light']} 100%)",
            padding="2em",
            border_radius="15px",
            margin_bottom="1.5em",
            width="100%",
        )

    # Chat container component
    def chat_container() -> rx.Component:
        return rx.hstack(
            # Chat list (left column)
            rx.box(
                rx.vstack(
                    rx.heading(I18nState.txt_conversations, size="4", padding="1em"),
                    rx.divider(),
                    # Chat list
                    rx.cond(
                        MessagesState.has_chats,
                        rx.vstack(
                            rx.foreach(
                                MessagesState.chats,
                                chat_list_item,
                            ),
                            width="100%",
                            spacing="0",
                        ),
                        rx.center(
                            rx.vstack(
                                rx.text("📭", font_size="2em"),
                                rx.text(I18nState.txt_no_messages, color="gray"),
                                rx.text(
                                    "Start a conversation by contacting a service provider",
                                    font_size="0.85em",
                                    color="gray",
                                    text_align="center",
                                ),
                                spacing="2",
                                align="center",
                                padding="2em",
                            ),
                        ),
                    ),
                    width="100%",
                    align_items="stretch",
                ),
                width=["100%", "100%", "300px"],
                min_width="280px",
                border_right="1px solid #eee",
                height="calc(100vh - 350px)",
                overflow_y="auto",
                display=["none", "none", "block"],
            ),
            # Chat view (right column)
            rx.box(
                rx.cond(
                    MessagesState.has_selected_chat,
                    # Chat selected - show messages
                    rx.vstack(
                        # Chat header
                        rx.hstack(
                            rx.avatar(
                                fallback="U",
                                size="3",
                            ),
                            rx.vstack(
                                rx.heading(
                                    MessagesState.other_user.get("display_name", "User"),
                                    size="4",
                                ),
                                rx.cond(
                                    MessagesState.chat_service.get("title", "") != "",
                                    rx.text(
                                        MessagesState.chat_service.get("title", ""),
                                        font_size="0.85em",
                                        color="gray",
                                    ),
                                ),
                                align_items="start",
                                spacing="0",
                            ),
                            rx.spacer(),
                            rx.cond(
                                MessagesState.is_gemini_enabled,
                                rx.badge("🤖 AI", color_scheme="green"),
                            ),
                            width="100%",
                            padding="1em",
                            border_bottom="1px solid #eee",
                        ),
                        # Messages container
                        rx.box(
                            rx.cond(
                                MessagesState.translated_messages.length() > 0,
                                rx.vstack(
                                    rx.foreach(
                                        MessagesState.translated_messages,
                                        lambda msg: chat_message(
                                            msg,
                                            MessagesState.user.get("user_id", ""),
                                        ),
                                    ),
                                    width="100%",
                                    spacing="1",
                                    padding="1em",
                                ),
                                rx.center(
                                    rx.text(
                                        "No messages yet. Start the conversation!",
                                        color="gray",
                                    ),
                                    padding="3em",
                                ),
                            ),
                            flex="1",
                            overflow_y="auto",
                            width="100%",
                        ),
                        # Smart replies
                        rx.cond(
                            MessagesState.show_smart_replies,
                            rx.box(
                                rx.vstack(
                                    rx.text(
                                        "💡 Suggested replies:",
                                        font_weight="bold",
                                        font_size="0.85em",
                                    ),
                                    rx.hstack(
                                        rx.foreach(
                                            MessagesState.smart_replies,
                                            lambda reply: rx.button(
                                                reply,
                                                size="1",
                                                variant="outline",
                                                on_click=lambda: MessagesState.send_smart_reply(reply),
                                            ),
                                        ),
                                        wrap="wrap",
                                        spacing="2",
                                    ),
                                    spacing="2",
                                    padding="0.75em 1em",
                                    width="100%",
                                ),
                                background="#f8f9fa",
                                border_top="1px solid #eee",
                            ),
                        ),
                        # Error message (above input for visibility)
                        rx.box(
                            rx.cond(
                                MessagesState.error_message != "",
                                rx.callout(
                                    MessagesState.error_message,
                                    icon="triangle_alert",
                                    color="red",
                                    width="100%",
                                ),
                                rx.fragment(),
                            ),
                            padding_x="1em",
                            padding_y="0.5em",
                            display=rx.cond(
                                MessagesState.error_message != "",
                                "block",
                                "none",
                            ),
                        ),
                        # Smart replies button (always visible when AI enabled)
                        rx.cond(
                            MessagesState.is_gemini_enabled,
                            rx.box(
                                rx.button(
                                    "✨ Get Smart Replies",
                                    variant="soft",
                                    color_scheme="purple",
                                    on_click=MessagesState.generate_smart_replies,
                                    width="100%",
                                ),
                                padding="0.5em 1em",
                                border_top="1px solid #eee",
                            ),
                        ),
                        # Message input - larger text area
                        rx.box(
                            rx.vstack(
                                rx.el.textarea(
                                    placeholder="Type a message...",
                                    value=MessagesState.message_input,
                                    on_change=MessagesState.set_message_input,
                                    style={
                                        "width": "100%",
                                        "min_height": "100px",
                                        "max_height": "200px",
                                        "padding": "12px",
                                        "border": "1px solid #ddd",
                                        "border_radius": "8px",
                                        "font_size": "16px",
                                        "resize": "vertical",
                                        "box_sizing": "border-box",
                                        "overflow_y": "auto",
                                        "word_wrap": "break-word",
                                        "white_space": "pre-wrap",
                                    },
                                ),
                                rx.hstack(
                                    rx.spacer(),
                                    rx.button(
                                        I18nState.txt_send,
                                        on_click=MessagesState.send_message,
                                        color_scheme="blue",
                                        size="3",
                                        loading=MessagesState.is_sending,
                                    ),
                                    width="100%",
                                    padding_top="0.5em",
                                ),
                                spacing="2",
                                width="100%",
                                padding="1em",
                            ),
                            border_top="1px solid #eee",
                            width="100%",
                            min_width="0",
                        ),
                        height="calc(100vh - 350px)",
                        width="100%",
                        min_width="0",
                        overflow="hidden",
                    ),
                    # No chat selected
                    rx.center(
                        rx.vstack(
                            rx.text("👈", font_size="3em"),
                            rx.heading(I18nState.txt_select_conversation, size="5"),
                            rx.text(
                                "Choose a conversation from the list to start chatting",
                                color="gray",
                            ),
                            spacing="4",
                            align="center",
                        ),
                        height="calc(100vh - 350px)",
                    ),
                ),
                flex="1",
                min_width="0",
            ),
            width="100%",
            height="calc(100vh - 350px)",
            border="1px solid #eee",
            border_radius="10px",
            overflow="hidden",
            background="white",
            spacing="0",
        )

    return desktop_layout(
        # Auth check - not authenticated
        rx.cond(
            ~MessagesState.is_authenticated,
            rx.center(
                rx.card(
                    rx.vstack(
                        rx.text("🔒", font_size="3em"),
                        rx.heading(I18nState.txt_sign_in_required, size="5"),
                        rx.text("Please sign in to view your messages", color="gray"),
                        rx.link(
                            rx.button(I18nState.txt_sign_in, color_scheme="blue"),
                            href="/login",
                        ),
                        spacing="4",
                        align="center",
                        padding="6",
                    ),
                ),
                padding="4em",
                min_height="60vh",
            ),
            # Authenticated - show messages
            rx.box(
                # Desktop content
                rx.box(
                    messages_hero(),
                    chat_container(),
                    padding=["1em", "1em", "4em"],
                    display=["none", "none", "block"],
                    width="100%",
                ),
                # Mobile content
                rx.box(
                    rx.vstack(
                        # Mobile hero
                        rx.box(
                            rx.vstack(
                                rx.heading(
                                    rx.fragment("💬 ", I18nState.txt_messages),
                                    size="5",
                                    color="white",
                                ),
                                rx.text(
                                    I18nState.txt_conversations,
                                    color="rgba(255,255,255,0.9)",
                                    font_size="0.9em",
                                ),
                                align="center",
                                spacing="2",
                            ),
                            background=f"linear-gradient(135deg, {COLORS['primary']} 0%, {COLORS['primary_light']} 100%)",
                            padding="1.5em",
                            border_radius="12px",
                            width="100%",
                        ),
                        # Mobile chat list or chat view
                        rx.cond(
                            MessagesState.has_chats,
                            rx.card(
                                rx.vstack(
                                    rx.foreach(
                                        MessagesState.chats,
                                        chat_list_item,
                                    ),
                                    width="100%",
                                    spacing="0",
                                ),
                                width="100%",
                            ),
                            rx.card(
                                rx.center(
                                    rx.vstack(
                                        rx.text("📭", font_size="2em"),
                                        rx.text(I18nState.txt_no_messages, color="gray"),
                                        spacing="2",
                                        align="center",
                                        padding="2em",
                                    ),
                                ),
                                width="100%",
                            ),
                        ),
                        spacing="3",
                        width="100%",
                    ),
                    padding="1em",
                    display=["block", "block", "none"],
                    width="100%",
                ),
            ),
        ),
        on_mount=MessagesState.load_chats,
    )


# ============== SMART MATCH PAGE ==============

def smart_match_result_card(service: dict, index: int) -> rx.Component:
    """Render a single smart match result card"""
    # Use rx.match for rank emoji based on index
    rank_emoji = rx.match(
        index,
        (0, "🥇"),
        (1, "🥈"),
        (2, "🥉"),
        "⭐",
    )
    match_score = service.get("match_score", 0)
    service_id = service.get("id", "")
    provider_id = service.get("user_id", "")
    provider_name = service.get("provider_name", "Unknown")

    return rx.card(
        rx.vstack(
            # Header with rank and score
            rx.hstack(
                rx.hstack(
                    rx.text(rank_emoji, font_size="1.5em"),
                    rx.heading(service.get("title", "Service"), size="4"),
                    spacing="2",
                ),
                rx.spacer(),
                rx.badge(
                    f"{match_score}% Match",
                    color_scheme="green",
                    size="2",
                ),
                width="100%",
                align="center",
            ),
            # Details
            rx.hstack(
                rx.vstack(
                    rx.text(f"📁 {service.get('category', 'N/A')}", font_size="0.9em"),
                    rx.text(f"📍 {service.get('location', 'N/A')}", font_size="0.9em"),
                    rx.text(f"⭐ {service.get('average_rating', 0)} ({service.get('review_count', 0)} reviews)", font_size="0.9em"),
                    align_items="start",
                    spacing="1",
                ),
                rx.spacer(),
                rx.vstack(
                    rx.text(I18nState.txt_provider, font_size="0.85em", color="gray"),
                    rx.text(provider_name, font_weight="bold"),
                    align_items="end",
                    spacing="1",
                ),
                width="100%",
            ),
            # Description (truncated in CSS)
            rx.text(
                service.get("description", ""),
                color="gray",
                font_size="0.9em",
                no_of_lines=3,
            ),
            # AI Reasoning (if available)
            rx.cond(
                service.get("match_reasoning", "") != "",
                rx.box(
                    rx.hstack(
                        rx.text("💡", font_size="0.9em"),
                        rx.text(service.get("match_reasoning", ""), font_size="0.85em", color="gray"),
                        spacing="2",
                    ),
                    padding="0.5em",
                    background="#f8f9fa",
                    border_radius="5px",
                    width="100%",
                ),
            ),
            # Contact button
            rx.button(
                f"💬 {I18nState.txt_contact} {provider_name}",
                on_click=lambda: SmartMatchState.contact_provider(service_id, provider_id),
                color_scheme="blue",
                width="100%",
            ),
            spacing="3",
            width="100%",
        ),
        width="100%",
        padding="4",
    )


def smart_match_page() -> rx.Component:
    """Smart Match - AI-powered service discovery"""

    # Smart Match welcome hero (similar to home page hero)
    def smart_match_hero() -> rx.Component:
        return rx.box(
            rx.hstack(
                rx.vstack(
                    rx.heading(
                        rx.fragment("✨ ", I18nState.txt_smart_match),
                        size="6",
                        color="white",
                    ),
                    rx.text(
                        I18nState.txt_find_provider,
                        color="rgba(255,255,255,0.9)",
                        font_size="0.95em",
                    ),
                    # AI Status badge
                    rx.cond(
                        SmartMatchState.is_ai_enabled,
                        rx.badge("🤖 AI Active", color_scheme="green", size="2"),
                        rx.badge("🔤 Basic Mode", color_scheme="yellow", size="2"),
                    ),
                    align_items="start",
                    spacing="3",
                ),
                rx.spacer(),
                rx.box(
                    rx.text("🎯", font_size="3em"),
                    display=["none", "none", "block"],
                ),
                width="100%",
                align="center",
            ),
            background=f"linear-gradient(135deg, {COLORS['primary']} 0%, {COLORS['primary_light']} 100%)",
            padding="2em",
            border_radius="15px",
            margin_bottom="1.5em",
            width="100%",
        )

    # Smart match content card
    def smart_match_content() -> rx.Component:
        return rx.card(
            rx.vstack(
                # Stage: Initial
                rx.cond(
                    SmartMatchState.is_initial_stage,
                    rx.vstack(
                        rx.heading(f"👋 {I18nState.txt_welcome_smart_match}", size="5"),
                        rx.text(
                            "Tell me what service you're looking for, and I'll find the best matches for you.",
                            color="gray",
                            text_align="center",
                        ),
                        rx.vstack(
                            rx.text("Try saying:", font_weight="bold"),
                            rx.text("• 'I need someone to walk my dog on weekdays'", color="gray", font_size="0.9em"),
                            rx.text("• 'Looking for a house cleaner in Madrid'", color="gray", font_size="0.9em"),
                            rx.text("• 'Need a math tutor for my teenager'", color="gray", font_size="0.9em"),
                            align_items="start",
                            padding="1em",
                            background="#f8f9fa",
                            border_radius="8px",
                            width="100%",
                        ),
                        rx.divider(width="100%"),
                        # Search input
                        rx.vstack(
                            rx.input(
                                placeholder=I18nState.txt_what_looking_for,
                                value=SmartMatchState.user_input,
                                on_change=SmartMatchState.set_user_input,
                                width="100%",
                                size="3",
                            ),
                            rx.button(
                                I18nState.txt_search_services,
                                on_click=SmartMatchState.start_search,
                                color_scheme="blue",
                                width="100%",
                                size="3",
                            ),
                            spacing="3",
                            width="100%",
                        ),
                        spacing="4",
                        padding="4",
                        width="100%",
                        align="center",
                    ),
                ),
                # Stage: Gathering more info
                rx.cond(
                    SmartMatchState.is_gathering_stage,
                    rx.vstack(
                        rx.heading(f"💬 {I18nState.txt_refine_search}", size="5"),
                        # Conversation history
                        rx.vstack(
                            rx.foreach(
                                SmartMatchState.conversation,
                                lambda msg: rx.box(
                                    rx.text(
                                        msg["content"],
                                        color=rx.cond(msg["role"] == "user", "white", "black"),
                                    ),
                                    background=rx.cond(msg["role"] == "user", "#4F7DF3", "#f0f0f0"),
                                    padding="0.75em 1em",
                                    border_radius="15px",
                                    max_width="80%",
                                    align_self=rx.cond(msg["role"] == "user", "flex-end", "flex-start"),
                                ),
                            ),
                            width="100%",
                            spacing="2",
                            padding="1em",
                        ),
                        # Follow-up input
                        rx.hstack(
                            rx.input(
                                placeholder="Your answer...",
                                value=SmartMatchState.user_input,
                                on_change=SmartMatchState.set_user_input,
                                width="100%",
                                size="3",
                            ),
                            rx.button(
                                rx.cond(
                                    SmartMatchState.is_loading,
                                    rx.hstack(
                                        rx.spinner(size="1"),
                                        rx.text(I18nState.txt_searching),
                                        spacing="2",
                                        align="center",
                                    ),
                                    rx.text(I18nState.txt_continue),
                                ),
                                on_click=SmartMatchState.continue_conversation,
                                color_scheme="blue",
                                disabled=SmartMatchState.is_loading,
                            ),
                            width="100%",
                            spacing="2",
                        ),
                        rx.button(
                            I18nState.txt_skip_results,
                            on_click=SmartMatchState.skip_to_results,
                            variant="ghost",
                            width="100%",
                        ),
                        spacing="4",
                        padding="4",
                        width="100%",
                    ),
                ),
                # Stage: Results
                rx.cond(
                    SmartMatchState.is_results_stage,
                    rx.vstack(
                        rx.heading(f"🎯 {I18nState.txt_recommendations}", size="5"),
                        # AI message (if any)
                        rx.cond(
                            SmartMatchState.conversation.length() > 0,
                            rx.box(
                                rx.foreach(
                                    SmartMatchState.conversation,
                                    lambda msg: rx.cond(
                                        msg["role"] == "assistant",
                                        rx.box(
                                            rx.hstack(
                                                rx.text("🤖", font_size="1.2em"),
                                                rx.text(msg["content"], color="gray"),
                                                spacing="2",
                                            ),
                                            padding="1em",
                                            background="#e8f4fd",
                                            border_radius="8px",
                                            width="100%",
                                            margin_bottom="1em",
                                        ),
                                        rx.fragment(),
                                    ),
                                ),
                            ),
                        ),
                        # Results list
                        rx.cond(
                            SmartMatchState.has_results,
                            rx.vstack(
                                rx.foreach(
                                    SmartMatchState.results,
                                    lambda service, idx: smart_match_result_card(service, idx),
                                ),
                                width="100%",
                                spacing="3",
                            ),
                            rx.center(
                                rx.vstack(
                                    rx.text("😕", font_size="3em"),
                                    rx.text(I18nState.txt_no_matches, color="gray"),
                                    spacing="2",
                                    align="center",
                                ),
                                padding="2em",
                            ),
                        ),
                        # Action buttons
                        rx.divider(width="100%"),
                        rx.hstack(
                            rx.button(
                                f"🔄 {I18nState.txt_start_over}",
                                on_click=SmartMatchState.start_over,
                                variant="outline",
                            ),
                            rx.link(
                                rx.button(
                                    f"🔍 {I18nState.txt_browse}",
                                    variant="outline",
                                ),
                                href="/browse",
                            ),
                            spacing="3",
                            justify="center",
                            width="100%",
                        ),
                        spacing="4",
                        padding="4",
                        width="100%",
                    ),
                ),
                width="100%",
            ),
            width="100%",
        )

    return desktop_layout(
        # Auth check - not authenticated
        rx.cond(
            ~SmartMatchState.is_authenticated,
            rx.center(
                rx.card(
                    rx.vstack(
                        rx.text("🔒", font_size="3em"),
                        rx.heading(I18nState.txt_sign_in_required, size="5"),
                        rx.text("Please sign in to use Smart Match", color="gray"),
                        rx.link(
                            rx.button(I18nState.txt_sign_in, color_scheme="blue"),
                            href="/login",
                        ),
                        spacing="4",
                        align="center",
                        padding="6",
                    ),
                ),
                padding="4em",
                min_height="60vh",
            ),
            # Authenticated - show smart match
            rx.box(
                # Desktop content
                rx.box(
                    smart_match_hero(),
                    smart_match_content(),
                    padding=["1em", "1em", "4em"],
                    display=["none", "none", "block"],
                    width="100%",
                ),
                # Mobile content
                rx.box(
                    rx.vstack(
                        # Mobile hero
                        rx.box(
                            rx.vstack(
                                rx.heading(
                                    rx.fragment("✨ ", I18nState.txt_smart_match),
                                    size="5",
                                    color="white",
                                ),
                                rx.text(
                                    I18nState.txt_find_provider,
                                    color="rgba(255,255,255,0.9)",
                                    font_size="0.9em",
                                ),
                                rx.cond(
                                    SmartMatchState.is_ai_enabled,
                                    rx.badge("🤖 AI Active", color_scheme="green", size="1"),
                                    rx.badge("🔤 Basic Mode", color_scheme="yellow", size="1"),
                                ),
                                align="center",
                                spacing="2",
                            ),
                            background=f"linear-gradient(135deg, {COLORS['primary']} 0%, {COLORS['primary_light']} 100%)",
                            padding="1.5em",
                            border_radius="12px",
                            width="100%",
                        ),
                        smart_match_content(),
                        spacing="3",
                        width="100%",
                    ),
                    padding="1em",
                    display=["block", "block", "none"],
                    width="100%",
                ),
            ),
        ),
        on_mount=SmartMatchState.load_services,
    )


# ============== APP CONFIG ==============

# Custom styles
style = {
    "font_family": "'Inter', sans-serif",
    "background": "#ffffff",
}

# Create app
app = rx.App(style=style)

# Add pages with routes
app.add_page(index, route="/", title="Bilimano - Local Services Marketplace")
app.add_page(login_page, route="/login", title="Sign In - Bilimano")
app.add_page(browse_page, route="/browse", title="Browse Services - Bilimano")
app.add_page(add_service_page, route="/add-service", title="Add Service - Bilimano")
app.add_page(
    edit_service_page,
    route="/edit-service/[service_id]",
    title="Edit Service - Bilimano",
    on_load=EditServiceState.load_service,
)
app.add_page(profile_page, route="/profile", title="Profile - Bilimano")
app.add_page(
    service_detail_page,
    route="/service/[service_id]",
    title="Service Details - Bilimano",
    on_load=ServiceDetailState.load_service,
)
app.add_page(
    messages_page,
    route="/messages",
    title="Messages - Bilimano",
    on_load=MessagesState.load_chats,
)
app.add_page(
    smart_match_page,
    route="/smart-match",
    title="Smart Match - Bilimano",
    on_load=SmartMatchState.load_services,
)
