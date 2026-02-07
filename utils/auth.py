"""
Firebase Authentication Module
Handles user sign-up, sign-in, and token refresh.
"""

import requests
from typing import Optional, Dict


class FirebaseAuth:
    """Firebase Authentication handler using REST API."""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://identitytoolkit.googleapis.com/v1/accounts"

    def sign_up(self, email: str, password: str) -> Dict:
        url = f"{self.base_url}:signUp?key={self.api_key}"
        payload = {"email": email, "password": password, "returnSecureToken": True}

        try:
            response = requests.post(url, json=payload)
            data = response.json()
            if response.status_code == 200:
                return {
                    "success": True,
                    "user_id": data["localId"],
                    "email": data["email"],
                    "id_token": data["idToken"],
                    "refresh_token": data["refreshToken"],
                }
            error_message = data.get("error", {}).get("message", "Unknown error")
            return {"success": False, "error": error_message}
        except Exception as exc:
            return {"success": False, "error": str(exc)}

    def sign_in(self, email: str, password: str) -> Dict:
        url = f"{self.base_url}:signInWithPassword?key={self.api_key}"
        payload = {"email": email, "password": password, "returnSecureToken": True}

        try:
            response = requests.post(url, json=payload)
            data = response.json()
            if response.status_code == 200:
                return {
                    "success": True,
                    "user_id": data["localId"],
                    "email": data["email"],
                    "id_token": data["idToken"],
                    "refresh_token": data["refreshToken"],
                }
            error_message = data.get("error", {}).get("message", "Unknown error")
            return {"success": False, "error": error_message}
        except Exception as exc:
            return {"success": False, "error": str(exc)}

    def send_password_reset_email(self, email: str) -> Dict:
        url = f"{self.base_url}:sendOobCode?key={self.api_key}"
        payload = {"requestType": "PASSWORD_RESET", "email": email}

        try:
            response = requests.post(url, json=payload)
            if response.status_code == 200:
                return {"success": True, "message": "Password reset email sent"}
            data = response.json()
            error_message = data.get("error", {}).get("message", "Unknown error")
            return {"success": False, "error": error_message}
        except Exception as exc:
            return {"success": False, "error": str(exc)}

    def get_user_info(self, id_token: str) -> Dict:
        url = f"{self.base_url}:lookup?key={self.api_key}"
        payload = {"idToken": id_token}

        try:
            response = requests.post(url, json=payload)
            data = response.json()
            if response.status_code == 200:
                user = data["users"][0]
                return {
                    "success": True,
                    "user_id": user["localId"],
                    "email": user["email"],
                    "email_verified": user.get("emailVerified", False),
                }
            return {"success": False, "error": "Failed to get user info"}
        except Exception as exc:
            return {"success": False, "error": str(exc)}

    def refresh_id_token(self, refresh_token: str) -> Dict:
        url = f"https://securetoken.googleapis.com/v1/token?key={self.api_key}"
        payload = {"grant_type": "refresh_token", "refresh_token": refresh_token}

        try:
            response = requests.post(url, data=payload)
            data = response.json()
            if response.status_code == 200:
                return {
                    "success": True,
                    "id_token": data["id_token"],
                    "refresh_token": data["refresh_token"],
                    "user_id": data["user_id"],
                }
            error_message = data.get("error", {}).get("message", "Token refresh failed")
            return {"success": False, "error": error_message}
        except Exception as exc:
            return {"success": False, "error": str(exc)}
