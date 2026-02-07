"""
Firestore Database Module
Handles database operations for services, profiles, and chat.
"""

from datetime import datetime
from functools import lru_cache
import logging
from typing import List, Dict, Optional

from google.cloud import firestore


logger = logging.getLogger(__name__)


class Database:
    """Firestore database handler."""

    def __init__(self, project_id: str):
        self.db = firestore.Client(project=project_id)
        self.services_collection = self.db.collection("services")
        self.reviews_collection = self.db.collection("reviews")
        self.users_collection = self.db.collection("users")
        self.chats_collection = self.db.collection("chats")
        self.messages_collection = self.db.collection("messages")
        self.sessions_collection = self.db.collection("sessions")

    def create_user_profile(
        self,
        user_id: str,
        email: str,
        display_name: str | None = None,
        first_name: str | None = None,
        last_name: str | None = None,
        avatar_url: str | None = None,
    ) -> bool:
        try:
            user_ref = self.users_collection.document(user_id)

            profile_data = {
                "email": email,
                "updated_at": firestore.SERVER_TIMESTAMP,
            }

            if display_name:
                profile_data["display_name"] = display_name
            elif first_name or last_name:
                profile_data["display_name"] = f"{first_name or ''} {last_name or ''}".strip()
            else:
                existing = user_ref.get()
                if not existing.exists:
                    profile_data["display_name"] = email.split("@")[0]

            if first_name is not None:
                profile_data["first_name"] = first_name
            if last_name is not None:
                profile_data["last_name"] = last_name
            if avatar_url is not None:
                profile_data["avatar_url"] = avatar_url

            existing = user_ref.get()
            if not existing.exists:
                profile_data["created_at"] = firestore.SERVER_TIMESTAMP

            user_ref.set(profile_data, merge=True)
            return True
        except Exception:
            logger.exception("Error creating user profile")
            return False

    def update_user_avatar(self, user_id: str, avatar_url: str) -> bool:
        try:
            self.users_collection.document(user_id).update({
                "avatar_url": avatar_url,
                "updated_at": firestore.SERVER_TIMESTAMP,
            })
            return True
        except Exception:
            logger.exception("Error updating avatar")
            return False

    def get_user_profile(self, user_id: str) -> Optional[Dict]:
        try:
            doc = self.users_collection.document(user_id).get()
            return doc.to_dict() if doc.exists else None
        except Exception:
            logger.exception("Error getting user profile")
            return None

    def create_service(self, service_data: Dict) -> Optional[str]:
        try:
            service_data["created_at"] = firestore.SERVER_TIMESTAMP
            service_data["updated_at"] = firestore.SERVER_TIMESTAMP
            doc_ref = self.services_collection.add(service_data)
            return doc_ref[1].id
        except Exception:
            logger.exception("Error creating service")
            return None

    def get_service(self, service_id: str) -> Optional[Dict]:
        try:
            doc = self.services_collection.document(service_id).get()
            if doc.exists:
                data = doc.to_dict()
                data["id"] = doc.id
                return data
            return None
        except Exception:
            logger.exception("Error getting service")
            return None

    def get_all_services(self, limit: int = 100) -> List[Dict]:
        try:
            docs = (
                self.services_collection.order_by("created_at", direction=firestore.Query.DESCENDING)
                .limit(limit)
                .stream()
            )
            services = []
            for doc in docs:
                data = doc.to_dict()
                data["id"] = doc.id
                services.append(data)
            return services
        except Exception:
            logger.exception("Error getting services")
            return []

    def get_services_by_user(self, user_id: str) -> List[Dict]:
        try:
            docs = (
                self.services_collection.where("user_id", "==", user_id)
                .order_by("created_at", direction=firestore.Query.DESCENDING)
                .stream()
            )
            services = []
            for doc in docs:
                data = doc.to_dict()
                data["id"] = doc.id
                services.append(data)
            return services
        except Exception:
            logger.exception("Error getting user services")
            return []

    def update_service(self, service_id: str, updates: Dict) -> bool:
        try:
            updates["updated_at"] = firestore.SERVER_TIMESTAMP
            self.services_collection.document(service_id).update(updates)
            return True
        except Exception:
            logger.exception("Error updating service")
            return False

    def delete_service(self, service_id: str) -> bool:
        try:
            reviews = self.reviews_collection.where("service_id", "==", service_id).stream()
            for review in reviews:
                review.reference.delete()
            self.services_collection.document(service_id).delete()
            return True
        except Exception:
            logger.exception("Error deleting service")
            return False

    def get_or_create_chat(self, user1_id: str, user2_id: str, service_id: Optional[str] = None) -> Optional[str]:
        try:
            chats = self.chats_collection.where(
                filter=firestore.FieldFilter("participants", "array_contains", user1_id)
            ).stream()
            for chat in chats:
                chat_data = chat.to_dict()
                if user2_id in chat_data.get("participants", []):
                    return chat.id
            return self.create_chat(user1_id, user2_id, service_id)
        except Exception:
            logger.exception("Error getting or creating chat")
            return None

    def create_chat(self, user1_id: str, user2_id: str, service_id: Optional[str] = None) -> Optional[str]:
        try:
            chat_ref = self.chats_collection.document()
            chat_ref.set({
                "participants": [user1_id, user2_id],
                "service_id": service_id,
                "created_at": firestore.SERVER_TIMESTAMP,
                "last_message_at": firestore.SERVER_TIMESTAMP,
                "message_count": 0,
            })
            return chat_ref.id
        except Exception:
            logger.exception("Error creating chat")
            return None

    def get_user_chats(self, user_id: str) -> List[Dict]:
        try:
            chats = (
                self.chats_collection.where(
                    filter=firestore.FieldFilter("participants", "array_contains", user_id)
                )
                .order_by("last_message_at", direction=firestore.Query.DESCENDING)
                .stream()
            )
            result = []
            for chat in chats:
                chat_data = chat.to_dict()
                chat_data["id"] = chat.id
                result.append(chat_data)
            return result
        except Exception:
            logger.exception("Error getting user chats")
            return []

    def get_chat(self, chat_id: str) -> Optional[Dict]:
        try:
            doc = self.chats_collection.document(chat_id).get()
            if doc.exists:
                chat_data = doc.to_dict()
                chat_data["id"] = doc.id
                return chat_data
            return None
        except Exception:
            logger.exception("Error getting chat")
            return None

    def send_message(self, chat_id: str, sender_id: str, text: str, language: str) -> Optional[Dict]:
        try:
            message_ref = self.messages_collection.document()
            message_data = {
                "chat_id": chat_id,
                "sender_id": sender_id,
                "text": text,
                "language": language,
                "timestamp": firestore.SERVER_TIMESTAMP,
                "read": False,
            }
            message_ref.set(message_data)

            self.chats_collection.document(chat_id).update({
                "last_message_at": firestore.SERVER_TIMESTAMP,
                "message_count": firestore.Increment(1),
            })

            message_data["id"] = message_ref.id
            message_data["timestamp"] = datetime.now()
            return message_data
        except Exception:
            logger.exception("Error sending message")
            return None

    def get_chat_messages(self, chat_id: str) -> List[Dict]:
        try:
            messages = (
                self.messages_collection.where(
                    filter=firestore.FieldFilter("chat_id", "==", chat_id)
                )
                .order_by("timestamp")
                .stream()
            )
            result = []
            for msg in messages:
                msg_data = msg.to_dict()
                msg_data["id"] = msg.id
                result.append(msg_data)
            return result
        except Exception:
            logger.exception("Error getting messages")
            return []

    def mark_messages_as_read(self, chat_id: str, user_id: str) -> None:
        try:
            messages = (
                self.messages_collection.where(
                    filter=firestore.FieldFilter("chat_id", "==", chat_id)
                )
                .where(filter=firestore.FieldFilter("read", "==", False))
                .stream()
            )
            for msg in messages:
                msg_data = msg.to_dict()
                if msg_data.get("sender_id") != user_id:
                    msg.reference.update({"read": True})
        except Exception:
            logger.exception("Error marking messages as read")

    def get_unread_message_count(self, user_id: str) -> int:
        try:
            user_chats = self.get_user_chats(user_id)
            if not user_chats:
                return 0
            unread_count = 0
            for chat in user_chats:
                messages = (
                    self.messages_collection.where(
                        filter=firestore.FieldFilter("chat_id", "==", chat["id"])
                    )
                    .where(filter=firestore.FieldFilter("read", "==", False))
                    .stream()
                )
                for msg in messages:
                    msg_data = msg.to_dict()
                    if msg_data.get("sender_id") != user_id:
                        unread_count += 1
            return unread_count
        except Exception:
            return 0

    def get_translation(self, service_id: str, field: str, target_lang: str) -> Optional[str]:
        try:
            doc = self.services_collection.document(service_id).get()
            if doc.exists:
                data = doc.to_dict()
                translations = data.get("translations", {})
                return translations.get(f"{field}_{target_lang}")
            return None
        except Exception:
            return None

    def save_translation(self, service_id: str, field: str, target_lang: str, translated_text: str) -> None:
        try:
            self.services_collection.document(service_id).update({
                f"translations.{field}_{target_lang}": translated_text
            })
        except Exception:
            logger.exception("Error saving translation")

    def get_message_translation(self, message_id: str, target_lang: str) -> Optional[str]:
        try:
            doc = self.messages_collection.document(message_id).get()
            if doc.exists:
                data = doc.to_dict()
                translations = data.get("translations", {})
                return translations.get(target_lang)
            return None
        except Exception:
            return None

    def save_message_translation(self, message_id: str, target_lang: str, translated_text: str) -> None:
        try:
            self.messages_collection.document(message_id).update({
                f"translations.{target_lang}": translated_text
            })
        except Exception:
            pass


@lru_cache(maxsize=1)
def get_database(project_id: str) -> Database:
    return Database(project_id)
