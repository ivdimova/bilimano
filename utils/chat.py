"""
Chat Module with Multilingual Support and Gemini Smart Features
"""

from datetime import datetime
from typing import List, Dict, Optional
import json
import re

try:
    from google import genai
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False


def strip_markdown_json(text: str) -> str:
    """Strip markdown code block formatting from JSON response."""
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\n", "", text)
        text = re.sub(r"\n```$", "", text)
    return text.strip()


class ChatManager:
    """Manages chat operations with multilingual support."""

    def __init__(self, gemini_api_key: Optional[str] = None):
        self.gemini_enabled = False

        if GENAI_AVAILABLE and gemini_api_key and gemini_api_key != "your_gemini_api_key_here":
            try:
                self.client = genai.Client(api_key=gemini_api_key)
                self.model_name = "gemini-3-flash-preview"
                self.gemini_enabled = True
            except Exception:
                pass

    def is_gemini_enabled(self) -> bool:
        return self.gemini_enabled

    def generate_smart_replies(self, conversation_history: List[Dict], user_language: str) -> List[str]:
        if not self.gemini_enabled or not conversation_history:
            return []

        try:
            context = "\n".join([
                f"{msg['sender']}: {msg['text']}"
                for msg in conversation_history[-5:]
            ])

            prompt = (
                "Based on the following conversation, suggest 3 short, relevant replies for the user.\n"
                f"The user's language is {user_language}.\n"
                "Keep replies concise (max 10 words each).\n"
                "Return ONLY the replies, one per line, without numbering or bullets.\n\n"
                f"Conversation:\n{context}\n\nSuggested replies:"
            )

            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
            )
            replies = [line.strip() for line in response.text.strip().split("\n") if line.strip()]
            return replies[:3]
        except Exception:
            return []

    def summarize_conversation(self, conversation_history: List[Dict], user_language: str) -> str:
        if not self.gemini_enabled or not conversation_history:
            return "No conversation to summarize."

        try:
            context = "\n".join([
                f"{msg['sender']}: {msg['text']}"
                for msg in conversation_history
            ])

            prompt = (
                "Summarize the key points of the following conversation in 3-4 bullet points.\n"
                f"Write the summary in {user_language}.\n\n"
                f"Conversation:\n{context}\n\nSummary:"
            )

            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
            )
            return response.text.strip()
        except Exception:
            return "Unable to generate summary."

    def extract_booking_details(self, message: str) -> Optional[Dict]:
        if not self.gemini_enabled:
            return None

        try:
            prompt = (
                "Analyze this message and extract any dates, times, locations, or prices mentioned.\n"
                "Return the data as a JSON object with keys: date, time, location, price.\n"
                "If a field is not mentioned, use null.\n"
                "Return ONLY valid JSON, no additional text.\n\n"
                f'Message: "{message}"\n\nJSON:'
            )

            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
            )
            clean_text = strip_markdown_json(response.text)
            details = json.loads(clean_text)
            return {k: v for k, v in details.items() if v is not None}
        except Exception:
            return None


def format_timestamp(dt: datetime) -> str:
    """Format timestamp for display."""
    if dt is None:
        return "Unknown"

    now = datetime.now()
    if dt.tzinfo is not None:
        dt = dt.replace(tzinfo=None)

    try:
        diff = now - dt
        if diff.days == 0:
            if diff.seconds < 60:
                return "Just now"
            if diff.seconds < 3600:
                return f"{diff.seconds // 60}m ago"
            return f"{diff.seconds // 3600}h ago"
        if diff.days == 1:
            return "Yesterday"
        return dt.strftime("%b %d")
    except Exception:
        return dt.strftime("%b %d, %Y")
