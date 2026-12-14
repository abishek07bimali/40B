"""
=============================================================
  Token Service — creates and checks password-reset tokens
=============================================================
  - Uses itsdangerous (comes with Flask) to SIGN the user id
    with the app SECRET_KEY, so nobody can fake a token.
  - Tokens expire after RESET_TOKEN_MAX_AGE seconds.
  - The current password hash is mixed into the signature, so
    once the password changes the old link stops working
    (each link can only be used once).
=============================================================
"""
from flask import current_app
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired

SALT = "password-reset"


class TokenService:

    @staticmethod
    def _serializer():
        return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt=SALT)

    @staticmethod
    def _fingerprint(password_hash):
        # Last part of the hash changes whenever the password changes
        return password_hash[-10:]

    @staticmethod
    def generate_reset_token(user_data):
        """Create a token for a user row (dict from the database)."""
        payload = {
            "id": user_data["id"],
            "fp": TokenService._fingerprint(user_data["password"]),
        }
        return TokenService._serializer().dumps(payload)

    @staticmethod
    def verify_reset_token(token, user_model):
        """
        Return the user row if the token is valid, otherwise None.
        user_model is a User() object used to look up the user.
        """
        max_age = current_app.config.get("RESET_TOKEN_MAX_AGE", 1800)
        try:
            payload = TokenService._serializer().loads(token, max_age=max_age)
        except (SignatureExpired, BadSignature):
            return None

        user_data = user_model.find_by_id(payload.get("id"))
        if not user_data:
            return None

        # Password already changed with this link -> reject it
        if payload.get("fp") != TokenService._fingerprint(user_data["password"]):
            return None

        return user_data
