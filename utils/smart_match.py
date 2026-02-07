"""
Smart Match - AI-Powered Service Discovery Assistant
Uses Gemini to match users with service providers.
"""

import json
import math
import re
from typing import List, Dict, Optional

try:
    from google import genai
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False


def strip_markdown_json(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\n", "", text)
        text = re.sub(r"\n```$", "", text)
    return text.strip()


class SmartMatchEngine:
    """AI-powered service matching engine using Gemini."""

    def __init__(self, api_key: Optional[str] = None):
        self.enabled = False

        if not GENAI_AVAILABLE:
            return

        if not api_key or api_key == "your_gemini_api_key_here":
            return

        try:
            self.client = genai.Client(api_key=api_key)
            self.model_name = "gemini-3-flash-preview"
            self.embedding_model = "gemini-embedding-001"
            self.enabled = True
        except Exception:
            pass

    def generate_embedding(self, text: str) -> Optional[List[float]]:
        if not self.enabled:
            return None
        try:
            response = self.client.models.embed_content(
                model=self.embedding_model,
                contents=text,
            )
            return list(response.embeddings[0].values)
        except Exception:
            return None

    @staticmethod
    def _cosine_similarity(a: List[float], b: List[float]) -> float:
        dot = sum(x * y for x, y in zip(a, b))
        norm_a = math.sqrt(sum(x * x for x in a))
        norm_b = math.sqrt(sum(x * x for x in b))
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return dot / (norm_a * norm_b)

    def search_services(self, query: str, services: List[Dict], top_n: int = 10) -> List[Dict]:
        if not self.enabled:
            return services[:top_n]

        query_embedding = self.generate_embedding(query)
        if not query_embedding:
            return services[:top_n]

        scored = []
        no_embedding = []
        for service in services:
            emb = service.get("embedding")
            if emb:
                score = self._cosine_similarity(query_embedding, emb)
                scored.append((score, service))
            else:
                no_embedding.append(service)

        scored.sort(key=lambda x: x[0], reverse=True)

        # Include similarity score with each service (convert to 0-100 scale)
        results = []
        for sim_score, service in scored[:top_n]:
            service_copy = service.copy()
            service_copy["match_score"] = sim_score * 100  # Convert 0-1 to 0-100
            results.append(service_copy)

        # Add services without embeddings with low score
        for service in no_embedding[:max(0, top_n - len(results))]:
            service_copy = service.copy()
            service_copy["match_score"] = 10  # Low score for no embedding
            results.append(service_copy)

        return results

    def check_service_content(self, title: str, description: str) -> Dict:
        if not self.enabled:
            return {"approved": True, "reason": ""}

        prompt = (
            "You are a content moderator for a service marketplace.\n"
            "Review the following service listing and check for:\n"
            "- Spam or duplicate-style content\n"
            "- Illegal services or activities\n"
            "- Offensive, hateful, or discriminatory language\n"
            "- Fake or misleading claims (e.g. unrealistic promises)\n\n"
            f'Title: "{title}"\n'
            f'Description: "{description}"\n\n'
            'Respond with ONLY valid JSON:\n'
            '{"approved": true or false, "reason": "explanation if not approved, empty string if approved"}\n\n'
            "JSON:"
        )

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
            )
            return json.loads(strip_markdown_json(response.text))
        except Exception:
            return {"approved": True, "reason": ""}

    BLOCKED_KEYWORDS = [
        "sex", "sexy", "nude", "nudes", "porn", "xxx", "fuck", "fucking", "fucked",
        "dick", "cock", "pussy", "asshole", "bitch", "slut", "whore",
        "horny", "erotic", "orgasm", "masturbat", "blowjob", "handjob",
        "kill you", "murder", "rape",
        "ssn", "social security", "bank account number", "credit card number",
        "wire transfer", "western union", "gift card code", "bitcoin wallet",
    ]

    def _check_blocked_keywords(self, message: str) -> Dict | None:
        message_lower = message.lower()
        for keyword in self.BLOCKED_KEYWORDS:
            if keyword in message_lower:
                return {"approved": False, "reason": "Message contains inappropriate content"}
        return None

    def check_message_content(self, message: str) -> Dict:
        keyword_result = self._check_blocked_keywords(message)
        if keyword_result:
            return keyword_result

        if not self.enabled:
            return {"approved": True, "reason": ""}

        prompt = (
            "You are a strict content moderator for a professional service marketplace chat.\n"
            "Review the following chat message and BLOCK if it contains ANY of these:\n"
            "- Sexual content, innuendo, or suggestive language\n"
            "- Profanity, vulgar, or offensive language\n"
            "- Harassment, threats, or bullying\n"
            "- Hate speech or discriminatory language\n"
            "- Spam or scam attempts\n"
            "- Requests for personal information\n"
            "- Illegal activities or solicitation\n\n"
            f'Message: "{message}"\n\n'
            "This is a strictly professional platform. When in doubt, BLOCK the message.\n\n"
            'Respond with ONLY valid JSON:\n'
            '{"approved": true or false, "reason": "brief explanation if not approved, empty string if approved"}\n\n'
            "JSON:"
        )

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
            )
            return json.loads(strip_markdown_json(response.text))
        except Exception:
            return {"approved": True, "reason": ""}

    def is_enabled(self) -> bool:
        return self.enabled

    def extract_user_intent(self, user_message: str, user_language: str) -> Optional[Dict]:
        print(f"[DEBUG SmartMatch] extract_user_intent called, enabled={self.enabled}")
        if not self.enabled:
            return None

        try:
            prompt = (
                "Analyze this user request and extract structured information.\n"
                f"The user speaks {user_language}.\n\n"
                f'User message: "{user_message}"\n\n'
                "Extract the following information:\n"
                "- service_type\n"
                "- location\n"
                "- requirements\n"
                "- urgency\n"
                "- budget\n"
                "- frequency\n\n"
                "Return ONLY valid JSON with these fields. Use null for missing information.\n\n"
                "JSON:"
            )
            print(f"[DEBUG SmartMatch] Calling Gemini model={self.model_name}")
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
            )
            print(f"[DEBUG SmartMatch] Response: {response.text[:200] if response.text else 'None'}")
            return json.loads(strip_markdown_json(response.text))
        except Exception as e:
            print(f"[DEBUG SmartMatch] Exception: {e}")
            return None

    def generate_clarifying_questions(
        self,
        intent: Dict,
        available_categories: List[str],
        user_language: str,
    ) -> List[str]:
        if not self.enabled:
            return []

        try:
            prompt = (
                "The user is looking for a service with these details:\n"
                f"{json.dumps(intent, indent=2)}\n\n"
                f"Available service categories: {', '.join(available_categories)}\n\n"
                "Generate 2-3 relevant follow-up questions to better match them with a provider.\n"
                "- Keep questions short and conversational\n"
                "- Ask about missing important information\n"
                "- Be friendly and helpful\n"
                f"- Write in {user_language}\n"
                "- Return ONLY the questions, one per line, without numbering\n\n"
                "Questions:"
            )
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
            )
            questions = [q.strip() for q in response.text.strip().split("\n") if q.strip()]
            return questions[:3]
        except Exception:
            return []

    def rank_services(
        self,
        user_requirements: Dict,
        services: List[Dict],
        user_location: Optional[str] = None,
        user_language: str = "en",
        top_n: int = 3,
    ) -> List[Dict]:
        if not self.enabled or not services:
            return services[:top_n]

        try:
            service_summaries = []
            for idx, service in enumerate(services):
                service_summaries.append({
                    "index": idx,
                    "id": service.get("id"),
                    "title": service.get("title"),
                    "description": service.get("description", "")[:200],
                    "category": service.get("category"),
                    "location": service.get("location"),
                    "price_range": service.get("price_range"),
                    "rating": service.get("average_rating", 0),
                    "review_count": service.get("review_count", 0),
                    "language": service.get("language", "en"),
                })

            prompt = (
                "Rank these services for the user's needs.\n\n"
                f"User requirements:\n{json.dumps(user_requirements, indent=2)}\n\n"
                f"User location: {user_location or 'Not specified'}\n"
                f"User language: {user_language}\n\n"
                f"Available services:\n{json.dumps(service_summaries, indent=2)}\n\n"
                f"Task:\n"
                f"1. Analyze each service against user requirements\n"
                f"2. Consider: relevance, location proximity, ratings, language compatibility\n"
                f"3. Select the top {top_n} best matches\n"
                f"4. For each match, provide:\n"
                f"   - service_index\n"
                f"   - match_score\n"
                f"   - reasoning\n"
                f"   - key_highlights\n\n"
                f"Return ONLY valid JSON array of top {top_n} matches, ordered by match_score.\n\n"
                "JSON:"
            )

            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
            )
            rankings = json.loads(strip_markdown_json(response.text))

            ranked_services = []
            for rank in rankings:
                service_idx = rank.get("service_index")
                if service_idx is not None and 0 <= service_idx < len(services):
                    service = services[service_idx].copy()
                    service["match_score"] = rank.get("match_score", 0)
                    service["match_reasoning"] = rank.get("reasoning", "")
                    service["match_highlights"] = rank.get("key_highlights", [])
                    ranked_services.append(service)
            return ranked_services
        except Exception:
            raise

    def generate_recommendation_message(self, ranked_services: List[Dict], user_language: str) -> str:
        if not self.enabled or not ranked_services:
            return "Here are some services that might interest you:"

        try:
            service_info = []
            for idx, service in enumerate(ranked_services):
                service_info.append({
                    "rank": idx + 1,
                    "title": service.get("title"),
                    "match_score": service.get("match_score", 0),
                    "rating": service.get("average_rating", 0),
                    "location": service.get("location"),
                    "reasoning": service.get("match_reasoning", ""),
                    "highlights": service.get("match_highlights", []),
                })

            prompt = (
                "Write a friendly, conversational message presenting these service recommendations.\n\n"
                f"Services:\n{json.dumps(service_info, indent=2)}\n\n"
                f"Requirements:\n"
                f"- Write in {user_language}\n"
                "- Be enthusiastic and helpful\n"
                "- Mention why each service is recommended\n"
                "- Keep it concise (3-4 sentences per service)\n"
                "- Use emojis appropriately (🥇, 🥈, 🥉)\n"
                "- End with asking if they'd like to contact any provider\n\n"
                "Message:"
            )

            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
            )
            return response.text.strip()
        except Exception:
            return "Here are the top matches I found for you:"


def calculate_simple_match_score(service: Dict, keywords: List[str]) -> int:
    text = f"{service.get('title', '')} {service.get('description', '')} {service.get('category', '')}".lower()
    matches = sum(1 for keyword in keywords if keyword.lower() in text)
    score = min(100, (matches / max(len(keywords), 1)) * 100)
    rating_boost = service.get("average_rating", 0) * 5
    return min(100, int(score + rating_boost))
