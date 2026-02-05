"""
Bilimano State Management
Handles authentication and app-wide state
"""

import reflex as rx
from typing import Optional, List, Dict
import sys
import os

# Add parent directory to import existing utils
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from utils.config import get_env
from utils.auth import FirebaseAuth
from utils.database import get_database
from utils.smart_match import SmartMatchEngine
from utils.translation import Translator

# Initialize services (reusing your existing code!)
FIREBASE_API_KEY = get_env('FIREBASE_API_KEY')
GCP_PROJECT_ID = get_env('GCP_PROJECT_ID')
GEMINI_API_KEY = get_env('GEMINI_API_KEY')

auth = FirebaseAuth(FIREBASE_API_KEY)
db = get_database(GCP_PROJECT_ID)
content_moderator = SmartMatchEngine(GEMINI_API_KEY)

# Initialize translator for dynamic content translation
try:
    translator = Translator(GCP_PROJECT_ID)
except Exception:
    translator = None

# Available categories
CATEGORIES = [
    "Home Cleaning",
    "Babysitting",
    "Pet Sitting",
    "Tutoring",
    "Gardening",
    "Other"
]


class AuthState(rx.State):
    """Authentication state - replaces st.session_state"""

    # User data
    user: Dict = {}
    is_authenticated: bool = False

    # Form fields
    email: str = ""
    password: str = ""
    display_name: str = ""

    # UI state
    error_message: str = ""
    success_message: str = ""
    is_loading: bool = False
    show_signup: bool = False

    def toggle_form(self):
        """Switch between login and signup"""
        self.show_signup = not self.show_signup
        self.error_message = ""
        self.success_message = ""

    def sign_in(self):
        """Sign in with email/password - uses YOUR existing auth.py!"""
        self.is_loading = True
        self.error_message = ""

        result = auth.sign_in(self.email, self.password)

        if result.get("success"):
            # Auth returns fields directly, not nested under "user"
            self.user = {
                "user_id": result.get("user_id"),
                "email": result.get("email"),
                "id_token": result.get("id_token"),
            }
            self.is_authenticated = True
            self.email = ""
            self.password = ""
            self.is_loading = False
            return rx.redirect("/")
        else:
            self.error_message = result.get("error", "Sign in failed")
            self.is_loading = False

    def sign_up(self):
        """Sign up new user - uses YOUR existing auth.py!"""
        self.is_loading = True
        self.error_message = ""

        result = auth.sign_up(self.email, self.password)

        if result.get("success"):
            # Auth returns fields directly, not nested under "user"
            user_id = result.get("user_id")
            user_email = result.get("email")

            # Create user profile in Firestore
            db.create_user_profile(
                user_id,
                user_email,
                display_name=self.display_name or None
            )

            self.user = {
                "user_id": user_id,
                "email": user_email,
                "id_token": result.get("id_token"),
            }
            self.is_authenticated = True
            self.email = ""
            self.password = ""
            self.display_name = ""
            self.is_loading = False
            return rx.redirect("/")
        else:
            self.error_message = result.get("error", "Sign up failed")
            self.is_loading = False

    def sign_out(self):
        """Sign out user"""
        self.user = {}
        self.is_authenticated = False
        return rx.redirect("/login")


class ServiceState(rx.State):
    """Service listing state with translation support"""

    services: List[Dict] = []
    translated_services: List[Dict] = []
    is_loading: bool = False
    is_translating: bool = False
    selected_category: str = "All"
    search_query: str = ""
    current_language: str = "en"

    # Cache for translations
    _translation_cache: Dict[str, Dict] = {}

    # Category translation mapping
    CATEGORY_TRANSLATIONS: Dict[str, Dict[str, str]] = {
        "en": {
            "All": "All",
            "Home Cleaning": "Home Cleaning",
            "Babysitting": "Babysitting",
            "Pet Sitting": "Pet Sitting",
            "Tutoring": "Tutoring",
            "Gardening": "Gardening",
            "Other": "Other",
        },
        "es": {
            "All": "Todos",
            "Home Cleaning": "Limpieza del hogar",
            "Babysitting": "Cuidado de niños",
            "Pet Sitting": "Cuidado de mascotas",
            "Tutoring": "Tutoría",
            "Gardening": "Jardinería",
            "Other": "Otro",
        },
        "ru": {
            "All": "Все",
            "Home Cleaning": "Уборка дома",
            "Babysitting": "Няня",
            "Pet Sitting": "Уход за животными",
            "Tutoring": "Репетиторство",
            "Gardening": "Садоводство",
            "Other": "Другое",
        },
        "ar": {
            "All": "الكل",
            "Home Cleaning": "تنظيف المنزل",
            "Babysitting": "رعاية الأطفال",
            "Pet Sitting": "رعاية الحيوانات",
            "Tutoring": "دروس خصوصية",
            "Gardening": "البستنة",
            "Other": "أخرى",
        },
    }

    def load_services(self):
        """Load services from Firestore - uses YOUR existing database.py!"""
        self.is_loading = True
        self.services = db.get_all_services(limit=50)
        self.translated_services = self.services.copy()
        self.is_loading = False

    def set_language_and_translate(self, lang: str):
        """Set language and translate services"""
        self.current_language = lang
        self._translate_services()

    def _translate_services(self):
        """Translate all services to the current language"""
        target_lang = self.current_language

        if target_lang == "en" or not translator:
            # For English or no translator, just translate categories
            translated = []
            for service in self.services:
                cat = service.get("category", "Other")
                translated_cat = self.CATEGORY_TRANSLATIONS.get(target_lang, {}).get(cat, cat)
                translated.append({**service, "translated_category": translated_cat})
            self.translated_services = translated
            return

        self.is_translating = True
        translated = []

        for service in self.services:
            service_id = service.get("id", "")
            cache_key = f"{service_id}_{target_lang}"

            # Translate category
            cat = service.get("category", "Other")
            translated_cat = self.CATEGORY_TRANSLATIONS.get(target_lang, {}).get(cat, cat)

            # Check cache first for title/description
            if cache_key in self._translation_cache:
                cached = self._translation_cache[cache_key]
                translated.append({**service, **cached, "translated_category": translated_cat})
                continue

            try:
                # Translate title and description
                title = service.get("title", "")
                desc = service.get("description", "")

                translated_title = translator.translate_text(title, target_lang) if title else ""
                translated_desc = translator.translate_text(desc, target_lang) if desc else ""

                trans_data = {
                    "title": translated_title or title,
                    "description": translated_desc or desc,
                }

                # Cache the translation
                self._translation_cache[cache_key] = trans_data
                translated.append({**service, **trans_data, "translated_category": translated_cat})
            except Exception:
                translated.append({**service, "translated_category": translated_cat})

        self.translated_services = translated
        self.is_translating = False

    @rx.var
    def filtered_services(self) -> List[Dict]:
        """Filter services by category and search"""
        result = self.translated_services if self.translated_services else self.services

        # Filter by original category (not translated)
        if self.selected_category != "All":
            result = [s for s in result if s.get("category") == self.selected_category]

        if self.search_query:
            query = self.search_query.lower()
            result = [
                s for s in result
                if query in s.get("title", "").lower()
                or query in s.get("description", "").lower()
            ]

        return result

    @rx.var
    def translated_categories(self) -> List[Dict[str, str]]:
        """Get categories with translations for display"""
        lang = self.current_language
        cats = self.CATEGORY_TRANSLATIONS.get(lang, self.CATEGORY_TRANSLATIONS["en"])
        return [{"value": k, "label": v} for k, v in cats.items()]

    @rx.var
    def categories(self) -> List[str]:
        """Get unique categories (original English values for filtering)"""
        cats = list(set(s.get("category", "Other") for s in self.services))
        return ["All"] + sorted(cats)


class ProfileState(AuthState):
    """State for Profile page - inherits auth to access user"""

    # Profile data from Firestore
    profile: Dict = {}
    my_services: List[Dict] = []

    # Editable fields
    first_name: str = ""
    last_name: str = ""
    display_name: str = ""
    avatar_url: str = ""

    # UI state
    is_loading: bool = False
    is_saving: bool = False
    is_uploading: bool = False
    error_message: str = ""
    success_message: str = ""
    show_edit_form: bool = False

    def set_first_name(self, value: str):
        self.first_name = value

    def set_last_name(self, value: str):
        self.last_name = value

    def set_display_name(self, value: str):
        self.display_name = value

    async def handle_avatar_upload(self, files: list[rx.UploadFile]):
        """Handle avatar file upload"""
        if not files:
            return

        self.is_uploading = True
        self.error_message = ""

        try:
            file = files[0]
            upload_data = await file.read()

            # Check file size (max 2MB)
            if len(upload_data) > 2 * 1024 * 1024:
                self.error_message = "Image too large. Max size is 2MB."
                self.is_uploading = False
                return

            # Convert to base64 data URL
            import base64
            content_type = file.content_type or "image/jpeg"
            b64_data = base64.b64encode(upload_data).decode()
            data_url = f"data:{content_type};base64,{b64_data}"

            # Save to Firestore - uses YOUR existing database.py!
            user_id = self.user.get("user_id")
            if db.update_user_avatar(user_id, data_url):
                self.avatar_url = data_url
                self.success_message = "Avatar updated!"
            else:
                self.error_message = "Failed to save avatar"

        except Exception as e:
            self.error_message = f"Upload error: {str(e)}"

        self.is_uploading = False

    def remove_avatar(self):
        """Remove user avatar"""
        user_id = self.user.get("user_id")
        if db.update_user_avatar(user_id, ""):
            self.avatar_url = ""
            self.success_message = "Avatar removed"
        else:
            self.error_message = "Failed to remove avatar"

    def toggle_edit_form(self):
        """Toggle edit form visibility"""
        self.show_edit_form = not self.show_edit_form
        self.error_message = ""
        self.success_message = ""

    def load_profile(self):
        """Load user profile and services from Firestore"""
        if not self.is_authenticated or not self.user:
            return

        self.is_loading = True
        user_id = self.user.get("user_id")

        # Load profile - uses YOUR existing database.py!
        profile = db.get_user_profile(user_id)
        if profile:
            self.profile = profile
            self.first_name = profile.get("first_name", "") or ""
            self.last_name = profile.get("last_name", "") or ""
            self.display_name = profile.get("display_name", "") or ""
            self.avatar_url = profile.get("avatar_url", "") or ""

        # Load user's services - uses YOUR existing database.py!
        self.my_services = db.get_services_by_user(user_id)

        self.is_loading = False

    def save_profile(self):
        """Save profile changes to Firestore"""
        if not self.is_authenticated or not self.user:
            self.error_message = "Please sign in to update profile"
            return

        self.is_saving = True
        self.error_message = ""
        self.success_message = ""

        user_id = self.user.get("user_id")
        email = self.user.get("email", "")

        # Update profile - uses YOUR existing database.py!
        success = db.create_user_profile(
            user_id=user_id,
            email=email,
            display_name=self.display_name.strip() if self.display_name else None,
            first_name=self.first_name.strip() if self.first_name else None,
            last_name=self.last_name.strip() if self.last_name else None,
        )

        if success:
            self.success_message = "Profile updated successfully!"
            self.show_edit_form = False
            # Reload profile to get updated data
            self.load_profile()
        else:
            self.error_message = "Failed to update profile"

        self.is_saving = False

    def delete_service(self, service_id: str):
        """Delete a service - uses YOUR existing database.py!"""
        if db.delete_service(service_id):
            # Reload services list
            self.my_services = db.get_services_by_user(self.user.get("user_id"))


class ServiceDetailState(AuthState):
    """State for Service Detail page"""

    service: Dict = {}
    provider: Dict = {}
    is_loading: bool = False
    error_message: str = ""
    current_language: str = "en"

    # Category translation mapping (same as ServiceState)
    CATEGORY_TRANSLATIONS: Dict[str, Dict[str, str]] = {
        "en": {
            "All": "All",
            "Home Cleaning": "Home Cleaning",
            "Babysitting": "Babysitting",
            "Pet Sitting": "Pet Sitting",
            "Tutoring": "Tutoring",
            "Gardening": "Gardening",
            "Other": "Other",
        },
        "es": {
            "All": "Todos",
            "Home Cleaning": "Limpieza del hogar",
            "Babysitting": "Cuidado de niños",
            "Pet Sitting": "Cuidado de mascotas",
            "Tutoring": "Tutoría",
            "Gardening": "Jardinería",
            "Other": "Otro",
        },
        "ru": {
            "All": "Все",
            "Home Cleaning": "Уборка дома",
            "Babysitting": "Няня",
            "Pet Sitting": "Уход за животными",
            "Tutoring": "Репетиторство",
            "Gardening": "Садоводство",
            "Other": "Другое",
        },
        "ar": {
            "All": "الكل",
            "Home Cleaning": "تنظيف المنزل",
            "Babysitting": "رعاية الأطفال",
            "Pet Sitting": "رعاية الحيوانات",
            "Tutoring": "دروس خصوصية",
            "Gardening": "البستنة",
            "Other": "أخرى",
        },
    }

    def set_language(self, lang: str):
        """Set the current language for translation"""
        self.current_language = lang

    @rx.var
    def translated_category(self) -> str:
        """Get the translated category for the current service"""
        category = self.service.get("category", "Other")
        lang_cats = self.CATEGORY_TRANSLATIONS.get(self.current_language, {})
        return lang_cats.get(category, category)

    def load_service(self):
        """Load service details from Firestore using route parameter"""
        self.is_loading = True
        self.error_message = ""

        # Get service_id from router params
        service_id = self.router.page.params.get("service_id", "")

        if not service_id:
            self.error_message = "No service ID provided"
            self.is_loading = False
            return

        # Get service - uses YOUR existing database.py!
        service = db.get_service(service_id)

        if service:
            self.service = service
            # Get provider info
            provider_id = service.get("user_id")
            if provider_id:
                provider = db.get_user_profile(provider_id)
                self.provider = provider if provider else {}
        else:
            self.error_message = "Service not found"

        self.is_loading = False

    def contact_provider(self):
        """Create or get chat with provider and redirect to messages"""
        if not self.is_authenticated:
            return rx.redirect("/login")

        if not self.service:
            return

        user_id = self.user.get("user_id")
        provider_id = self.service.get("user_id")
        service_id = self.service.get("id")

        # Don't allow contacting yourself
        if user_id == provider_id:
            self.error_message = "You can't contact yourself"
            return

        # Create or get chat - uses YOUR existing database.py!
        chat_id = db.get_or_create_chat(user_id, provider_id, service_id)

        if chat_id:
            # Redirect to messages (we'll build this page later)
            return rx.redirect(f"/messages?chat={chat_id}")
        else:
            self.error_message = "Failed to start conversation"


class AddServiceState(AuthState):
    """State for Add Service form - inherits auth to access user"""

    # Form fields
    title: str = ""
    description: str = ""
    category: str = "Home Cleaning"
    location: str = ""
    price: str = ""
    contact_info: str = ""

    # UI state
    is_submitting: bool = False
    error_message: str = ""
    success_message: str = ""

    def set_title(self, value: str):
        self.title = value

    def set_description(self, value: str):
        self.description = value

    def set_category(self, value: str):
        self.category = value

    def set_location(self, value: str):
        self.location = value

    def set_price(self, value: str):
        self.price = value

    def set_contact_info(self, value: str):
        self.contact_info = value

    def clear_form(self):
        """Reset form fields"""
        self.title = ""
        self.description = ""
        self.category = "Home Cleaning"
        self.location = ""
        self.price = ""
        self.contact_info = ""
        self.error_message = ""
        self.success_message = ""

    def submit_service(self):
        """Create a new service - uses YOUR existing database.py!"""
        self.error_message = ""
        self.success_message = ""

        # Validate required fields
        if not self.title.strip():
            self.error_message = "Title is required"
            return

        if not self.description.strip():
            self.error_message = "Description is required"
            return

        if not self.location.strip():
            self.error_message = "Location is required"
            return

        # Check if user is authenticated
        if not self.is_authenticated or not self.user:
            self.error_message = "Please sign in to create a service"
            return rx.redirect("/login")

        self.is_submitting = True

        # Content moderation - uses YOUR existing smart_match.py!
        moderation_result = content_moderator.check_service_content(
            self.title,
            self.description
        )

        if not moderation_result.get("approved", True):
            self.error_message = f"Content not approved: {moderation_result.get('reason', 'Policy violation')}"
            self.is_submitting = False
            return

        # Parse price
        try:
            price_value = float(self.price) if self.price.strip() else 0
        except ValueError:
            self.error_message = "Invalid price format"
            self.is_submitting = False
            return

        # Create service - uses YOUR existing database.py!
        service_data = {
            "user_id": self.user.get("user_id"),
            "title": self.title.strip(),
            "description": self.description.strip(),
            "category": self.category,
            "location": self.location.strip(),
            "price": price_value,
            "contact_info": self.contact_info.strip() if self.contact_info else "",
            "average_rating": 0,
            "review_count": 0,
        }
        service_id = db.create_service(service_data)

        if service_id:
            self.success_message = "Service created successfully!"
            self.clear_form()
            self.is_submitting = False
            # Redirect to browse after short delay
            return rx.redirect("/browse")
        else:
            self.error_message = "Failed to create service. Please try again."
            self.is_submitting = False
