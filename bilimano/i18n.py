"""
Bilimano Internationalization (i18n) Module
Handles UI translations and dynamic content translation for Reflex
"""

import reflex as rx
from typing import Dict
import os

from .translations import UI_TRANSLATIONS, COMMON_LANGUAGES, Translator

# Initialize translator for dynamic content
GCP_PROJECT_ID = os.getenv('GCP_PROJECT_ID', '')

try:
    translator = Translator(GCP_PROJECT_ID) if GCP_PROJECT_ID else None
except Exception:
    translator = None


# Supported languages (subset for Reflex UI)
SUPPORTED_LANGUAGES = {
    'en': 'English',
    'es': 'Español',
    'ru': 'Русский',
    'ar': 'العربية',
}


class I18nState(rx.State):
    """Internationalization state - manages current language"""

    current_language: str = "en"

    # Pre-defined language list as state variable for foreach
    languages_list: list[dict[str, str]] = [
        {"code": "en", "name": "English"},
        {"code": "es", "name": "Español"},
        {"code": "ru", "name": "Русский"},
        {"code": "ar", "name": "العربية"},
    ]

    def set_language(self, lang: str):
        """Change the current language and trigger service translation"""
        if lang in SUPPORTED_LANGUAGES:
            self.current_language = lang

    @rx.var
    def is_rtl(self) -> bool:
        """Check if current language is right-to-left"""
        return self.current_language == "ar"

    # Category translations
    @rx.var
    def txt_cat_all(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("all", "All")

    @rx.var
    def txt_cat_home_cleaning(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("home_cleaning", "Home Cleaning")

    @rx.var
    def txt_cat_babysitting(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("babysitting", "Babysitting")

    @rx.var
    def txt_cat_pet_sitting(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("pet_sitting", "Pet Sitting")

    @rx.var
    def txt_cat_tutoring(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("tutoring", "Tutoring")

    @rx.var
    def txt_cat_gardening(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("gardening", "Gardening")

    @rx.var
    def txt_cat_other(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("other", "Other")

    # Common UI text - computed vars for reactive translation
    @rx.var
    def txt_browse(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("browse_services", "Browse")

    @rx.var
    def txt_add_service(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("add_service", "Add Service")

    @rx.var
    def txt_messages(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("messages", "Messages")

    @rx.var
    def txt_profile(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("my_profile", "Profile")

    @rx.var
    def txt_sign_in(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("sign_in", "Sign In")

    @rx.var
    def txt_sign_out(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("sign_out", "Sign Out")

    @rx.var
    def txt_sign_up(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("sign_up", "Sign Up")

    @rx.var
    def txt_welcome_back(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("welcome", "Welcome Back")

    @rx.var
    def txt_create_account(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("create_account", "Create Account")

    @rx.var
    def txt_email(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("email", "Email")

    @rx.var
    def txt_password(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("password", "Password")

    @rx.var
    def txt_hero_title(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("hero_title", "Find Local Services")

    @rx.var
    def txt_hero_subtitle(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get(
            "hero_subtitle", "Connect with trusted local service providers in your area"
        )

    @rx.var
    def txt_browse_services(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("browse_services", "Browse Services")

    @rx.var
    def txt_offer_service(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("add_service", "Offer a Service")

    @rx.var
    def txt_featured_services(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("recent_services", "Featured Services")

    @rx.var
    def txt_view_all(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("browse_all", "View All Services")

    @rx.var
    def txt_how_it_works(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("how_it_works", "How It Works")

    @rx.var
    def txt_search_placeholder(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get(
            "search_placeholder", "Search by title, description, or location..."
        )

    @rx.var
    def txt_filter_category(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("filter_by_category", "Filter by category")

    @rx.var
    def txt_contact_provider(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("contact_provider", "Contact Provider")

    @rx.var
    def txt_view_details(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("view_details", "View Details")

    @rx.var
    def txt_service_title(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("service_title", "Service Title")

    @rx.var
    def txt_description(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("description", "Description")

    @rx.var
    def txt_category(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("category", "Category")

    @rx.var
    def txt_location(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("location", "Location")

    @rx.var
    def txt_price(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("price", "Price")

    @rx.var
    def txt_create_listing(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("create_listing", "Create Listing")

    @rx.var
    def txt_my_services(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("my_services", "My Services")

    @rx.var
    def txt_edit_profile(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("edit_profile", "Edit Profile")

    @rx.var
    def txt_update_profile(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("update_profile", "Update Profile")

    @rx.var
    def txt_first_name(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("first_name", "First Name")

    @rx.var
    def txt_last_name(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("last_name", "Last Name")

    @rx.var
    def txt_display_name(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("display_name", "Display Name")

    # Additional translations for all pages
    @rx.var
    def txt_cancel(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("cancel", "Cancel")

    @rx.var
    def txt_save_changes(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("save_changes", "Save Changes")

    @rx.var
    def txt_no_services(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("no_services", "No services found")

    @rx.var
    def txt_no_services_yet(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("no_services_yet", "No services yet")

    @rx.var
    def txt_create_first_service(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("create_listing", "Create your first service")

    @rx.var
    def txt_add_new(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("add_service", "+ Add New")

    @rx.var
    def txt_sign_in_required(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("sign_in", "Sign In Required")

    @rx.var
    def txt_sign_in_to_view(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("sign_in", "Please sign in to view")

    @rx.var
    def txt_manage_account(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("profile_information", "Manage your account")

    @rx.var
    def txt_service_details(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("service_details", "Service Details")

    @rx.var
    def txt_share_skills(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("create_service", "Share your skills")

    @rx.var
    def txt_find_provider(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("find_perfect_service", "Find the perfect service")

    @rx.var
    def txt_search_services(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("search_services", "Search services")

    @rx.var
    def txt_searching(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("searching", "Searching...")

    @rx.var
    def txt_required_fields(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("required_fields_missing", "Required fields")

    @rx.var
    def txt_contact_info(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("contact", "Contact Info")

    @rx.var
    def txt_rating(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("rating", "Rating")

    @rx.var
    def txt_reviews(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("reviews", "reviews")

    @rx.var
    def txt_provider(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("provider", "Service Provider")

    @rx.var
    def txt_back_to_browse(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("browse_services", "Back to Browse")

    @rx.var
    def txt_step1_title(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("step1_title", "Browse")

    @rx.var
    def txt_step1_desc(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("step1_desc", "Find services in your area")

    @rx.var
    def txt_step2_title(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("step2_title", "Connect")

    @rx.var
    def txt_step2_desc(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("step2_desc", "Chat with providers directly")

    @rx.var
    def txt_step3_title(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("step3_title", "Book")

    @rx.var
    def txt_step3_desc(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("step3_desc", "Schedule and confirm service")

    # Messages page translations
    @rx.var
    def txt_conversations(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("conversations", "Conversations")

    @rx.var
    def txt_no_messages(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("no_messages", "No messages yet")

    @rx.var
    def txt_select_conversation(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("select_conversation", "Select a conversation")

    @rx.var
    def txt_type_message(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("type_message", "Type a message...")

    @rx.var
    def txt_send(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("send", "Send")

    @rx.var
    def txt_smart_replies(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("smart_replies", "Smart Replies")

    @rx.var
    def txt_get_suggestions(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("get_suggestions", "Get Suggestions")

    @rx.var
    def txt_chat_with(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("chat_with", "Chat with")

    @rx.var
    def txt_about_service(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("about_service", "About")

    @rx.var
    def txt_original(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("original", "Original")

    @rx.var
    def txt_ai_enabled(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("ai_enabled", "AI Enabled")

    @rx.var
    def txt_new_messages(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("new_messages", "new")

    # Smart Match page translations
    @rx.var
    def txt_smart_match(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("smart_match", "Smart Match")

    @rx.var
    def txt_ai_assistant(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("ai_assistant", "AI Assistant")

    @rx.var
    def txt_what_looking_for(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("what_need", "What are you looking for?")

    @rx.var
    def txt_search_services(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("search_services", "Search Services")

    @rx.var
    def txt_ai_active(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("ai_active", "AI Assistant is active")

    @rx.var
    def txt_ai_disabled(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("ai_disabled", "AI is running in basic mode")

    @rx.var
    def txt_welcome_smart_match(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("welcome_smart_match", "Welcome to Smart Match")

    @rx.var
    def txt_refine_search(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("refine_search", "Let's refine your search")

    @rx.var
    def txt_continue(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("continue", "Continue")

    @rx.var
    def txt_skip_results(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("skip_results", "Skip to Results")

    @rx.var
    def txt_recommendations(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("recommendations", "Recommendations")

    @rx.var
    def txt_match(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("match", "Match")

    @rx.var
    def txt_why_match(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("why_match", "Why this match?")

    @rx.var
    def txt_start_over(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("start_over", "Start Over")

    @rx.var
    def txt_no_matches(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("no_matches_found", "No matches found")

    @rx.var
    def txt_contact(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("contact", "Contact")

    # New design translations
    @rx.var
    def txt_search_any_language(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get(
            "search_any_language", "Search in any language, we'll understand"
        )

    @rx.var
    def txt_try_smart_match(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("try_smart_match", "Try Smart Match AI")

    @rx.var
    def txt_popular_categories(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("popular_categories", "Popular Categories")

    @rx.var
    def txt_home(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("home", "Home")

    @rx.var
    def txt_search(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("search", "Search")

    @rx.var
    def txt_per_hour(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("per_hour", "/hr")

    @rx.var
    def txt_away(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("away", "away")

    @rx.var
    def txt_by(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("by", "by")

    @rx.var
    def txt_handyman(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("handyman", "Handyman")

    @rx.var
    def txt_my_bookings(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("my_bookings", "My Bookings")

    @rx.var
    def txt_customer(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("customer", "Customer")

    # Edit service translations
    @rx.var
    def txt_edit_service(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("edit_service", "Edit Service")

    @rx.var
    def txt_update_listing(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("update_listing", "Update your listing")

    @rx.var
    def txt_delete(self) -> str:
        return UI_TRANSLATIONS.get(self.current_language, {}).get("delete", "Delete")


def t(key: str, lang: str = "en") -> str:
    """
    Get translated text for a key (static helper for compile-time)

    Args:
        key: Translation key
        lang: Language code

    Returns:
        Translated string or key if not found
    """
    translations = UI_TRANSLATIONS.get(lang, UI_TRANSLATIONS.get("en", {}))
    return translations.get(key, UI_TRANSLATIONS.get("en", {}).get(key, key))


def get_translations(lang: str) -> Dict[str, str]:
    """Get all translations for a language"""
    return UI_TRANSLATIONS.get(lang, UI_TRANSLATIONS.get("en", {}))


# Pre-compiled translation dictionaries for reactive access
def create_translation_var(key: str) -> rx.Var:
    """
    Create a reactive translation variable

    This creates a computed var that returns the translated text
    based on the current language.
    """
    translations = {
        lang: UI_TRANSLATIONS.get(lang, {}).get(key, key)
        for lang in SUPPORTED_LANGUAGES
    }
    return translations


class TranslationState(I18nState):
    """Extended state with translation methods"""

    # Cache for translated service content
    _translated_services: Dict[str, Dict] = {}

    def translate_service(self, service: Dict, target_lang: str) -> Dict:
        """
        Translate service content to target language

        Args:
            service: Service dictionary with title, description
            target_lang: Target language code

        Returns:
            Service dict with translated content
        """
        if not translator or target_lang == "en":
            return service

        service_id = service.get("id", "")
        cache_key = f"{service_id}_{target_lang}"

        # Check cache
        if cache_key in self._translated_services:
            cached = self._translated_services[cache_key]
            return {**service, **cached}

        try:
            # Translate title and description
            translated_title = translator.translate_text(
                service.get("title", ""),
                target_lang
            )
            translated_desc = translator.translate_text(
                service.get("description", ""),
                target_lang
            )

            translated = {
                "title": translated_title or service.get("title", ""),
                "description": translated_desc or service.get("description", ""),
            }

            # Cache the translation
            self._translated_services[cache_key] = translated

            return {**service, **translated}
        except Exception:
            return service


# UI Text mapping - maps keys to all language variants
# Used for reactive text display
UI_TEXT = {}
for key in UI_TRANSLATIONS.get("en", {}).keys():
    UI_TEXT[key] = {
        lang: UI_TRANSLATIONS.get(lang, {}).get(key, UI_TRANSLATIONS["en"].get(key, key))
        for lang in SUPPORTED_LANGUAGES
    }
