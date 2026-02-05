"""
Bilimano - Reflex App
Main application file with all pages
"""

import reflex as rx
from .state import AuthState, ServiceState, AddServiceState, ProfileState, ServiceDetailState, CATEGORIES
from .components import navbar, service_card, hero_section, auth_form, footer
from .i18n import I18nState


# ============== PAGES ==============

def index() -> rx.Component:
    """Home page"""
    return rx.box(
        navbar(),
        hero_section(),
        # Featured services section
        rx.box(
            rx.vstack(
                rx.heading(I18nState.txt_featured_services, size="6", margin_bottom="1em"),
                # Service grid
                rx.grid(
                    rx.foreach(
                        ServiceState.filtered_services,
                        service_card,
                    ),
                    columns="3",
                    spacing="4",
                    width="100%",
                ),
                rx.cond(
                    ServiceState.is_loading,
                    rx.spinner(size="3"),
                ),
                rx.link(
                    rx.button(I18nState.txt_view_all, size="3", variant="outline"),
                    href="/browse",
                    margin_top="2em",
                ),
                padding=["1em", "2em", "4em"],
                align="center",
                width="100%",
            ),
        ),
        # How it works section
        rx.box(
            rx.vstack(
                rx.heading(I18nState.txt_how_it_works, size="6", margin_bottom="1em"),
                rx.grid(
                    rx.card(
                        rx.vstack(
                            rx.text("🔍", font_size="2em"),
                            rx.heading(I18nState.txt_step1_title, size="4"),
                            rx.text(I18nState.txt_step1_desc, color="gray", text_align="center"),
                            align="center",
                            padding="4",
                        ),
                    ),
                    rx.card(
                        rx.vstack(
                            rx.text("💬", font_size="2em"),
                            rx.heading(I18nState.txt_step2_title, size="4"),
                            rx.text(I18nState.txt_step2_desc, color="gray", text_align="center"),
                            align="center",
                            padding="4",
                        ),
                    ),
                    rx.card(
                        rx.vstack(
                            rx.text("✅", font_size="2em"),
                            rx.heading(I18nState.txt_step3_title, size="4"),
                            rx.text(I18nState.txt_step3_desc, color="gray", text_align="center"),
                            align="center",
                            padding="4",
                        ),
                    ),
                    columns="3",
                    spacing="4",
                    width="100%",
                ),
                padding=["1em", "2em", "4em"],
                align="center",
                width="100%",
                background="#f8f9fa",
            ),
        ),
        footer(),
        min_height="100vh",
        display="flex",
        flex_direction="column",
        on_mount=ServiceState.load_services,
    )


def login_page() -> rx.Component:
    """Login/Signup page"""
    return rx.box(
        navbar(),
        rx.center(
            auth_form(),
            padding="4em 1em",
            min_height="80vh",
        ),
        footer(),
        min_height="100vh",
        display="flex",
        flex_direction="column",
    )


def browse_page() -> rx.Component:
    """Browse services page"""
    return rx.box(
        navbar(),
        # Header
        rx.box(
            rx.vstack(
                rx.heading(I18nState.txt_browse_services, size="7", color="white"),
                rx.text(I18nState.txt_find_provider, color="rgba(255,255,255,0.9)"),
                padding="3em 1em",
                align="center",
            ),
            background="linear-gradient(135deg, #4F7DF3 0%, #6B8FF7 100%)",
            width="100%",
        ),
        # Filters
        rx.box(
            rx.hstack(
                # Search
                rx.input(
                    placeholder=I18nState.txt_search_placeholder,
                    value=ServiceState.search_query,
                    on_change=ServiceState.set_search_query,
                    width=["100%", "100%", "300px"],
                    size="3",
                ),
                # Category filter with translated labels
                rx.select.root(
                    rx.select.trigger(
                        width=["100%", "auto", "auto"],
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
                spacing="4",
                width="100%",
                padding="1em",
                flex_wrap="wrap",
            ),
            background="#f8f9fa",
            width="100%",
        ),
        # Services grid
        rx.box(
            rx.cond(
                ServiceState.is_loading,
                rx.center(rx.spinner(size="3"), padding="4em"),
                rx.cond(
                    ServiceState.filtered_services.length() > 0,
                    rx.grid(
                        rx.foreach(ServiceState.filtered_services, service_card),
                        columns="3",
                        spacing="4",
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
            ),
            padding=["1em", "2em", "4em"],
        ),
        footer(),
        min_height="100vh",
        display="flex",
        flex_direction="column",
        on_mount=ServiceState.load_services,
    )


def profile_page() -> rx.Component:
    """User profile page with editing"""
    return rx.box(
        navbar(),
        # Header
        rx.box(
            rx.vstack(
                rx.heading(I18nState.txt_profile, size="7", color="white"),
                rx.text(I18nState.txt_manage_account, color="rgba(255,255,255,0.9)"),
                padding="3em 1em",
                align="center",
            ),
            background="linear-gradient(135deg, #4F7DF3 0%, #6B8FF7 100%)",
            width="100%",
        ),
        # Content
        rx.cond(
            ProfileState.is_authenticated,
            # Authenticated view
            rx.box(
                rx.vstack(
                    # Profile Card
                    rx.card(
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
                        max_width="600px",
                    ),
                    # My Services section
                    rx.card(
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
                                            width="100%",
                                            padding="3",
                                            border_bottom="1px solid #eee",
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
                        max_width="600px",
                    ),
                    spacing="4",
                    align="center",
                    width="100%",
                ),
                padding="2em 1em",
                width="100%",
            ),
            # Not authenticated view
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
                    width="100%",
                    max_width="400px",
                ),
                padding="4em 1em",
                min_height="60vh",
            ),
        ),
        footer(),
        min_height="100vh",
        display="flex",
        flex_direction="column",
        on_mount=ProfileState.load_profile,
    )


def add_service_page() -> rx.Component:
    """Add Service page - create new service listings"""
    return rx.box(
        navbar(),
        # Header
        rx.box(
            rx.vstack(
                rx.heading(I18nState.txt_add_service, size="7", color="white"),
                rx.text(I18nState.txt_share_skills, color="rgba(255,255,255,0.9)"),
                padding="3em 1em",
                align="center",
            ),
            background="linear-gradient(135deg, #4F7DF3 0%, #6B8FF7 100%)",
            width="100%",
        ),
        # Form container
        rx.center(
            rx.cond(
                AddServiceState.is_authenticated,
                # Authenticated - show form
                rx.card(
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
                    max_width="600px",
                ),
                # Not authenticated - prompt to login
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
                    width="100%",
                    max_width="400px",
                ),
            ),
            padding="2em 1em",
            width="100%",
        ),
        footer(),
        min_height="100vh",
        display="flex",
        flex_direction="column",
    )


def service_detail_page() -> rx.Component:
    """Service detail page with full info and contact button"""
    return rx.box(
        navbar(),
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
                    # Header with service title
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
        footer(),
        min_height="100vh",
        display="flex",
        flex_direction="column",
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
app.add_page(profile_page, route="/profile", title="Profile - Bilimano")
app.add_page(
    service_detail_page,
    route="/service/[service_id]",
    title="Service Details - Bilimano",
    on_load=ServiceDetailState.load_service,
)
