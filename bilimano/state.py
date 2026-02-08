"""
Bilimano State Management
Handles authentication and app-wide state
"""

import reflex as rx
from typing import Optional, List, Dict
from utils.config import get_env
from utils.auth import FirebaseAuth
from utils.database import get_database
from utils.smart_match import SmartMatchEngine
from utils.translation import Translator
from utils.chat import ChatManager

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

# Initialize chat manager for smart replies
try:
    chat_manager = ChatManager(GEMINI_API_KEY)
except Exception:
    chat_manager = None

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
        """Load services from Firestore with provider names"""
        self.is_loading = True
        raw_services = db.get_all_services(limit=50)

        # Enrich services with provider names
        enriched_services = []
        provider_cache = {}  # Cache to avoid repeated lookups

        for service in raw_services:
            provider_id = service.get("user_id", "")

            # Get provider name from cache or database
            if provider_id and provider_id not in provider_cache:
                profile = db.get_user_profile(provider_id)
                if profile:
                    name = profile.get("display_name") or ""
                    if not name:
                        first = profile.get("first_name", "")
                        last = profile.get("last_name", "")
                        name = f"{first} {last}".strip()
                    if not name:
                        name = profile.get("email", "").split("@")[0] if profile.get("email") else "Provider"
                    provider_cache[provider_id] = name
                else:
                    provider_cache[provider_id] = "Provider"

            # Add provider name to service
            service["provider_name"] = provider_cache.get(provider_id, "Provider")
            enriched_services.append(service)

        self.services = enriched_services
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
                or query in s.get("location", "").lower()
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

    @rx.var
    def welcome_name(self) -> str:
        """Get name with fallback: first+last name, then display_name, then email"""
        if self.first_name or self.last_name:
            return f"{self.first_name} {self.last_name}".strip()
        if self.display_name:
            return self.display_name
        if self.user:
            email = self.user.get("email", "")
            if email:
                return email.split("@")[0]
        return ""

    async def handle_avatar_upload(self, files: list[rx.UploadFile]):
        """Handle avatar file upload with security validation"""
        if not files:
            return

        self.is_uploading = True
        self.error_message = ""

        # Magic bytes for allowed image types
        ALLOWED_SIGNATURES = {
            b'\xff\xd8\xff': 'image/jpeg',  # JPEG
            b'\x89PNG\r\n\x1a\n': 'image/png',  # PNG
            b'RIFF': 'image/webp',  # WebP (starts with RIFF)
            b'GIF87a': 'image/gif',  # GIF
            b'GIF89a': 'image/gif',  # GIF
        }

        try:
            file = files[0]
            upload_data = await file.read()

            # Check file size (max 2MB)
            if len(upload_data) > 2 * 1024 * 1024:
                self.error_message = "Image too large. Max size is 2MB."
                self.is_uploading = False
                return

            # Validate file type by magic bytes (not user-supplied content-type)
            content_type = None
            for signature, mime_type in ALLOWED_SIGNATURES.items():
                if upload_data.startswith(signature):
                    content_type = mime_type
                    break

            if not content_type:
                self.error_message = "Invalid file type. Only JPEG, PNG, WebP, GIF allowed."
                self.is_uploading = False
                return

            # Convert to base64 data URL with validated content type
            import base64
            b64_data = base64.b64encode(upload_data).decode()
            data_url = f"data:{content_type};base64,{b64_data}"

            # Save to Firestore
            user_id = self.user.get("user_id")
            if db.update_user_avatar(user_id, data_url):
                self.avatar_url = data_url
                self.success_message = "Avatar updated!"
            else:
                self.error_message = "Failed to save avatar"

        except Exception:
            self.error_message = "Upload failed. Please try again."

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
        """Delete a service with ownership verification"""
        if not self.is_authenticated or not self.user:
            return

        # Verify ownership before deletion
        service = db.get_service(service_id)
        if not service or service.get("user_id") != self.user.get("user_id"):
            return  # Not owner, silently reject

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


class EditServiceState(AuthState):
    """State for editing an existing service"""

    # Service being edited
    editing_id: str = ""
    original_service: Dict = {}

    # Form fields
    title: str = ""
    description: str = ""
    category: str = "Home Cleaning"
    location: str = ""
    price: str = ""
    contact_info: str = ""

    # UI state
    is_loading: bool = False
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

    def load_service(self):
        """Load service data for editing from route parameter"""
        self.is_loading = True
        self.error_message = ""

        # Get service_id from router params
        service_id = self.router.page.params.get("service_id", "")
        if not service_id:
            self.error_message = "No service ID provided"
            self.is_loading = False
            return

        self.editing_id = service_id
        service = db.get_service(service_id)
        if service:
            # Verify ownership
            if service.get("user_id") != self.user.get("user_id"):
                self.error_message = "You can only edit your own services"
                self.is_loading = False
                return

            self.original_service = service
            self.title = service.get("title", "")
            self.description = service.get("description", "")
            self.category = service.get("category", "Home Cleaning")
            self.location = service.get("location", "")
            self.price = str(service.get("price", "")) if service.get("price") else ""
            self.contact_info = service.get("contact_info", "")
        else:
            self.error_message = "Service not found"

        self.is_loading = False

    def save_service(self):
        """Save service changes"""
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

        if not self.is_authenticated or not self.user:
            self.error_message = "Please sign in to edit services"
            return rx.redirect("/login")

        self.is_submitting = True

        # Content moderation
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

        # Update service
        updates = {
            "title": self.title.strip(),
            "description": self.description.strip(),
            "category": self.category,
            "location": self.location.strip(),
            "price": price_value,
            "contact_info": self.contact_info.strip() if self.contact_info else "",
        }

        success = db.update_service(self.editing_id, updates)

        if success:
            self.success_message = "Service updated successfully!"
            self.is_submitting = False
            return rx.redirect("/profile")
        else:
            self.error_message = "Failed to update service. Please try again."
            self.is_submitting = False

    def delete_service(self):
        """Delete the service with ownership verification"""
        if not self.editing_id:
            return

        if not self.is_authenticated or not self.user:
            return rx.redirect("/login")

        # Verify ownership before deletion
        service = db.get_service(self.editing_id)
        if not service or service.get("user_id") != self.user.get("user_id"):
            self.error_message = "You can only delete your own services"
            return

        success = db.delete_service(self.editing_id)
        if success:
            return rx.redirect("/profile")


class MessagesState(AuthState):
    """State for Messages/Chat page"""

    # Chat list
    chats: List[Dict] = []
    selected_chat_id: str = ""
    selected_chat: Dict = {}

    # Messages
    messages: List[Dict] = []
    translated_messages: List[Dict] = []

    # Other participant info
    other_user: Dict = {}

    # Service info (if chat is about a service)
    chat_service: Dict = {}

    # Message input
    message_input: str = ""

    # Smart replies
    smart_replies: List[str] = []
    show_smart_replies: bool = False

    # UI state
    is_loading: bool = False
    is_sending: bool = False
    error_message: str = ""
    current_language: str = "en"

    def set_message_input(self, value: str):
        self.message_input = value

    def set_language(self, lang: str):
        """Set the current language for translation"""
        self.current_language = lang
        # Re-translate messages when language changes
        if self.messages:
            self._translate_messages()

    def load_chats(self):
        """Load user's chat list with other user names"""
        if not self.is_authenticated or not self.user:
            return

        self.is_loading = True
        user_id = self.user.get("user_id")
        raw_chats = db.get_user_chats(user_id)

        # Enrich chats with other user's name
        enriched_chats = []
        for chat in raw_chats:
            participants = chat.get("participants", [])
            other_user_id = [p for p in participants if p != user_id]
            if other_user_id:
                other_profile = db.get_user_profile(other_user_id[0])
                if other_profile:
                    # Use display_name, or first_name + last_name, or email
                    name = other_profile.get("display_name") or ""
                    if not name:
                        first = other_profile.get("first_name", "")
                        last = other_profile.get("last_name", "")
                        name = f"{first} {last}".strip()
                    if not name:
                        name = other_profile.get("email", "User")
                    chat["other_user_name"] = name
                else:
                    chat["other_user_name"] = "User"
            else:
                chat["other_user_name"] = "User"
            enriched_chats.append(chat)

        self.chats = enriched_chats
        self.is_loading = False

        # If we have a chat_id from URL, select it
        chat_id_from_url = self.router.page.params.get("chat", "")
        if chat_id_from_url and not self.selected_chat_id:
            self.select_chat(chat_id_from_url)

    def select_chat(self, chat_id: str):
        """Select a chat and load its messages"""
        self.selected_chat_id = chat_id
        self.show_smart_replies = False
        self.smart_replies = []

        # Get chat details
        chat = db.get_chat(chat_id)
        if not chat:
            self.error_message = "Chat not found"
            return

        self.selected_chat = chat

        # Get other participant
        user_id = self.user.get("user_id")
        other_user_id = [p for p in chat.get("participants", []) if p != user_id]
        if other_user_id:
            profile = db.get_user_profile(other_user_id[0])
            self.other_user = profile if profile else {"display_name": "Unknown"}

        # Get service info if available
        service_id = chat.get("service_id")
        if service_id:
            service = db.get_service(service_id)
            self.chat_service = service if service else {}

        # Load messages
        self._load_messages()

    def _load_messages(self):
        """Load messages for selected chat"""
        if not self.selected_chat_id:
            return

        self.messages = db.get_chat_messages(self.selected_chat_id)

        # Mark messages as read
        user_id = self.user.get("user_id")
        db.mark_messages_as_read(self.selected_chat_id, user_id)

        # Translate messages
        self._translate_messages()

    def _translate_messages(self):
        """Translate messages to current language"""
        if not self.messages:
            self.translated_messages = []
            return

        target_lang = self.current_language
        translated = []

        for msg in self.messages:
            msg_lang = msg.get("language", "en")

            if msg_lang == target_lang or not translator:
                translated.append({**msg, "translated_text": msg.get("text", "")})
            else:
                # Check cache first
                cached = db.get_message_translation(msg.get("id", ""), target_lang)
                if cached:
                    translated.append({**msg, "translated_text": cached})
                else:
                    # Translate
                    try:
                        trans_text = translator.translate_text(
                            msg.get("text", ""),
                            target_language=target_lang,
                            source_language=msg_lang
                        )
                        if trans_text:
                            db.save_message_translation(msg.get("id", ""), target_lang, trans_text)
                            translated.append({**msg, "translated_text": trans_text})
                        else:
                            translated.append({**msg, "translated_text": msg.get("text", "")})
                    except Exception:
                        translated.append({**msg, "translated_text": msg.get("text", "")})

        self.translated_messages = translated

    def handle_message_submit(self, form_data: dict):
        """Handle message form submission"""
        message = form_data.get("message", "").strip()
        if not message or not self.selected_chat_id:
            return

        self.is_sending = True
        self.error_message = ""

        # Check message content with moderation
        moderation_result = content_moderator.check_message_content(message)

        if not moderation_result.get("approved", True):
            reason = moderation_result.get('reason', 'Content policy violation')
            self.error_message = f"⚠️ Message blocked: {reason}"
            self.is_sending = False
            return rx.toast.error(f"Message blocked: {reason}", duration=5000)

        # If approved, clear any previous error
        self.error_message = ""

        # Send message
        user_id = self.user.get("user_id")
        db.send_message(
            self.selected_chat_id,
            user_id,
            message,
            self.current_language
        )

        # Reload messages
        self.show_smart_replies = False
        self._load_messages()
        self.is_sending = False

    def send_message(self):
        """Send a message in the current chat (legacy - kept for smart replies)"""
        if not self.message_input.strip() or not self.selected_chat_id:
            return

        self.is_sending = True
        self.error_message = ""

        # Check message content with moderation
        moderation_result = content_moderator.check_message_content(self.message_input)

        if not moderation_result.get("approved", True):
            reason = moderation_result.get('reason', 'Content policy violation')
            self.error_message = f"⚠️ Message blocked: {reason}"
            self.is_sending = False
            # Return a toast notification as well
            return rx.toast.error(f"Message blocked: {reason}", duration=5000)

        # If approved, clear any previous error
        self.error_message = ""

        # Send message
        user_id = self.user.get("user_id")
        db.send_message(
            self.selected_chat_id,
            user_id,
            self.message_input.strip(),
            self.current_language
        )

        # Clear input and reload messages
        self.message_input = ""
        self.show_smart_replies = False
        self._load_messages()
        self.is_sending = False

    def send_smart_reply(self, reply: str):
        """Send a smart reply"""
        # Check content first
        moderation_result = content_moderator.check_message_content(reply)

        if not moderation_result.get("approved", True):
            self.error_message = f"Reply not sent: {moderation_result.get('reason', 'Content policy violation')}"
            return

        user_id = self.user.get("user_id")
        db.send_message(
            self.selected_chat_id,
            user_id,
            reply,
            self.current_language
        )

        self.show_smart_replies = False
        self.smart_replies = []
        self._load_messages()

    def generate_smart_replies(self):
        """Generate AI-powered smart reply suggestions"""
        if not chat_manager or not chat_manager.is_gemini_enabled():
            return

        if not self.messages:
            return

        # Build conversation history
        user_id = self.user.get("user_id")
        other_name = self.other_user.get("display_name", "Other")

        conv_history = [
            {
                "sender": "You" if m.get("sender_id") == user_id else other_name,
                "text": m.get("text", "")
            }
            for m in self.messages[-5:]
        ]

        replies = chat_manager.generate_smart_replies(conv_history, self.current_language)

        if replies:
            self.smart_replies = replies
            self.show_smart_replies = True

    def refresh_messages(self):
        """Refresh messages (for polling)"""
        if self.selected_chat_id:
            self._load_messages()

    def get_unread_count(self, chat: Dict) -> int:
        """Get unread message count for a chat"""
        user_id = self.user.get("user_id")
        messages = db.get_chat_messages(chat.get("id", ""))
        return sum(
            1 for m in messages
            if not m.get("read", False) and m.get("sender_id") != user_id
        )

    @rx.var
    def has_chats(self) -> bool:
        """Check if user has any chats"""
        return len(self.chats) > 0

    @rx.var
    def has_selected_chat(self) -> bool:
        """Check if a chat is selected"""
        return bool(self.selected_chat_id)

    @rx.var
    def is_gemini_enabled(self) -> bool:
        """Check if smart features are available"""
        return chat_manager is not None and chat_manager.is_gemini_enabled()


class SmartMatchState(AuthState):
    """State for Smart Match AI-powered service discovery"""

    # Stage: "initial", "gathering", "results"
    stage: str = "initial"

    # Conversation history
    conversation: List[Dict] = []

    # User intent extracted by AI
    intent: Dict = {}

    # Search results
    results: List[Dict] = []

    # User input
    user_input: str = ""

    # UI state
    is_loading: bool = False
    error_message: str = ""
    current_language: str = "en"

    # Services loaded from database
    all_services: List[Dict] = []

    def set_user_input(self, value: str):
        self.user_input = value

    def set_language(self, lang: str):
        """Set the current language"""
        self.current_language = lang

    def load_services(self):
        """Load services for matching with provider names"""
        raw_services = db.get_all_services(limit=100)

        # Enrich services with provider names
        enriched_services = []
        provider_cache = {}

        for service in raw_services:
            provider_id = service.get("user_id", "")
            if provider_id and provider_id not in provider_cache:
                profile = db.get_user_profile(provider_id)
                if profile:
                    name = profile.get("display_name") or ""
                    if not name:
                        first = profile.get("first_name", "")
                        last = profile.get("last_name", "")
                        name = f"{first} {last}".strip()
                    if not name:
                        name = profile.get("email", "").split("@")[0] if profile.get("email") else "Provider"
                    provider_cache[provider_id] = name
                else:
                    provider_cache[provider_id] = "Provider"

            service["provider_name"] = provider_cache.get(provider_id, "Provider")
            enriched_services.append(service)

        self.all_services = enriched_services

    # Store query for two-step processing (no underscore = synced state var)
    pending_query: str = ""

    def start_search(self):
        """Step 1: Show user message immediately, then trigger actual search"""
        if not self.user_input.strip():
            return

        query = self.user_input
        self.user_input = ""
        self.pending_query = query

        # Add user message to conversation immediately
        self.conversation = self.conversation + [
            {"role": "user", "content": query},
        ]
        # Switch to gathering stage to show conversation
        self.stage = "gathering"

        # Return toast and trigger the search
        return [
            rx.toast.info("🔍 Searching with AI...", duration=5000),
            SmartMatchState.do_actual_search,
        ]

    def do_actual_search(self):
        """Step 2: Perform the actual search"""
        query = self.pending_query
        self.pending_query = ""

        if not query:
            return

        self._process_search(query)

    def _process_search(self, query: str):
        """Internal method to process the search query"""
        # Try AI intent extraction
        if content_moderator and content_moderator.is_enabled():
            try:
                intent = content_moderator.extract_user_intent(query, self.current_language)

                if intent:
                    self.intent = intent

                    # Check if we need more info
                    if intent.get("service_type") and not intent.get("location"):
                        # Get categories for clarifying questions
                        categories = list(set(
                            s.get("category", "") for s in self.all_services if s.get("category")
                        ))
                        questions = content_moderator.generate_clarifying_questions(
                            intent, categories, self.current_language
                        )

                        if questions:
                            # Add assistant question to conversation
                            self.conversation = self.conversation + [{
                                "role": "assistant",
                                "content": questions[0],
                            }]
                            self.stage = "gathering"
                            return

                    # Have enough info, go to results
                    self._find_matches()
                    self.stage = "results"
                else:
                    # AI failed, use simple search
                    self.intent = {"query": query}
                    self._find_matches()
                    self.stage = "results"
            except Exception:
                # Fallback to simple search
                self.intent = {"query": query}
                self._find_matches()
                self.stage = "results"
        else:
            # No AI, use simple search
            self.intent = {"query": query}
            self._find_matches()
            self.stage = "results"

    def do_search(self):
        """Deprecated - now using yield in start_search"""
        pass

    def continue_conversation(self):
        """Step 1: Show user message immediately, then process"""
        if not self.user_input.strip():
            return

        follow_up = self.user_input
        self.user_input = ""
        self.pending_query = follow_up

        # Add user message to conversation immediately
        self.conversation = self.conversation + [
            {"role": "user", "content": follow_up},
        ]

        return [
            rx.toast.info("🔍 Processing...", duration=5000),
            SmartMatchState.do_continue_search,
        ]

    def do_continue_search(self):
        """Step 2: Process the follow-up - just update location, skip re-parsing"""
        follow_up = self.pending_query
        self.pending_query = ""

        if not follow_up:
            return

        # Simply update the location in existing intent (skip AI call)
        if self.intent:
            self.intent["location"] = follow_up.strip()
        else:
            self.intent = {"query": follow_up, "location": follow_up.strip()}

        # Move to results
        self._find_matches_fast()
        self.stage = "results"

    def skip_to_results(self):
        """Skip gathering and go directly to results"""
        self._find_matches()
        self.stage = "results"

    def _find_matches(self):
        """Find matching services based on intent"""
        ranked_services = []

        if content_moderator and content_moderator.is_enabled() and self.intent:
            try:
                # Build query from intent
                structured_query = f"{self.intent.get('service_type', '')} {self.intent.get('location', '')} {self.intent.get('requirements', '')}".strip()
                query_text = structured_query if structured_query else self.intent.get("query", "")

                # Search and rank
                candidates = content_moderator.search_services(query_text, self.all_services, top_n=10)

                ranked = content_moderator.rank_services(
                    user_requirements=self.intent,
                    services=candidates,
                    user_location=self.intent.get("location"),
                    user_language=self.current_language,
                    top_n=5
                )

                # Normalize scores - AI may return 0-1 or 0-100
                for r in ranked:
                    score = r.get("match_score", 0)
                    if isinstance(score, (int, float)) and score <= 1:
                        r["match_score"] = score * 100  # Convert 0-1 to 0-100

                # Filter by confidence - threshold is now in percentage (0-100)
                ranked_services = [s for s in ranked if s.get("match_score", 0) >= 80]

                # Generate recommendation message
                if ranked_services:
                    rec_msg = content_moderator.generate_recommendation_message(
                        ranked_services, self.current_language
                    )
                    self.conversation = self.conversation + [{
                        "role": "assistant",
                        "content": rec_msg,
                    }]

            except Exception:
                # Fallback to keyword matching
                ranked_services = self._keyword_match()
        else:
            # Fallback to keyword matching
            ranked_services = self._keyword_match()

        # Enrich results with provider info
        enriched = []
        for service in ranked_services:
            provider = db.get_user_profile(service.get("user_id"))
            service["provider_name"] = (
                provider.get("display_name") or
                f"{provider.get('first_name', '')} {provider.get('last_name', '')}".strip() or
                "Unknown"
            ) if provider else "Unknown"
            enriched.append(service)

        self.results = enriched

    def _find_matches_fast(self):
        """Fast matching using embeddings only - skips expensive AI ranking"""
        if not self.intent:
            self.results = []
            return

        # Build query from intent
        service_type = self.intent.get('service_type', '')
        location = self.intent.get('location', '')
        query_text = f"{service_type} {location}".strip()

        # Filter by location first (fast, no API)
        location_lower = location.lower() if location else ""
        if location_lower:
            location_filtered = [
                s for s in self.all_services
                if location_lower in s.get("location", "").lower()
            ]
        else:
            location_filtered = self.all_services

        # Use embedding search if available, otherwise keyword match
        if content_moderator and content_moderator.is_enabled() and location_filtered:
            # search_services now returns services with match_score included
            candidates = content_moderator.search_services(query_text, location_filtered, top_n=5)
        else:
            # Fallback to keyword matching
            from utils.smart_match import calculate_simple_match_score
            keywords = query_text.lower().split()
            candidates = []
            for service in location_filtered:
                score = calculate_simple_match_score(service, keywords)
                if score > 0:
                    service_copy = service.copy()
                    service_copy["match_score"] = score
                    candidates.append(service_copy)
            candidates = sorted(candidates, key=lambda x: x["match_score"], reverse=True)[:5]

        # Filter by score threshold (80% for high relevance)
        ranked_services = [s for s in candidates if s.get("match_score", 0) >= 80]

        # Enrich with provider info
        enriched = []
        for service in ranked_services:
            provider = db.get_user_profile(service.get("user_id"))
            service["provider_name"] = (
                provider.get("display_name") or
                f"{provider.get('first_name', '')} {provider.get('last_name', '')}".strip() or
                "Unknown"
            ) if provider else "Unknown"
            enriched.append(service)

        self.results = enriched

        # Simple result message (no AI call)
        if enriched:
            count = len(enriched)
            self.conversation = self.conversation + [{
                "role": "assistant",
                "content": f"✨ Found {count} service{'s' if count > 1 else ''} matching your search!",
            }]

    def _keyword_match(self) -> List[Dict]:
        """Simple keyword-based matching fallback"""
        from utils.smart_match import calculate_simple_match_score

        query = self.intent.get("query", "") if self.intent else ""
        keywords = query.lower().split()

        scored = []
        for service in self.all_services:
            score = calculate_simple_match_score(service, keywords)
            if score > 0:
                service_copy = service.copy()
                service_copy["match_score"] = score
                scored.append(service_copy)

        return sorted(scored, key=lambda x: x["match_score"], reverse=True)[:5]

    def contact_provider(self, service_id: str, provider_id: str):
        """Start a chat with a service provider"""
        if not self.is_authenticated:
            return rx.redirect("/login")

        user_id = self.user.get("user_id")

        # Don't contact yourself
        if user_id == provider_id:
            return rx.toast.error("You can't contact yourself")

        # Create or get chat
        chat_id = db.get_or_create_chat(user_id, provider_id, service_id)

        if chat_id:
            return rx.redirect(f"/messages?chat={chat_id}")
        else:
            return rx.toast.error("Failed to start conversation")

    def start_over(self):
        """Reset to initial state"""
        self.stage = "initial"
        self.conversation = []
        self.intent = {}
        self.results = []
        self.user_input = ""
        self.error_message = ""

    @rx.var
    def is_ai_enabled(self) -> bool:
        """Check if AI is available"""
        return content_moderator is not None and content_moderator.is_enabled()

    @rx.var
    def has_results(self) -> bool:
        """Check if there are search results"""
        return len(self.results) > 0

    @rx.var
    def is_initial_stage(self) -> bool:
        """Check if in initial stage"""
        return self.stage == "initial"

    @rx.var
    def is_gathering_stage(self) -> bool:
        """Check if in gathering stage"""
        return self.stage == "gathering"

    @rx.var
    def is_results_stage(self) -> bool:
        """Check if in results stage"""
        return self.stage == "results"
