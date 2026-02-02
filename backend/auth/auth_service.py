# backend/auth/auth_service.py

import jwt
from datetime import datetime, timedelta
from typing import Optional

class AuthService:
    def __init__(self, secret_key: str, algorithm: str = "HS256"):
        self.secret_key = secret_key
        self.algorithm = algorithm

    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None):
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=15)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt

    def decode_access_token(self, token: str):
        try:
            decoded_token = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return decoded_token
        except jwt.PyJWTError:
            return None

# Example Usage (for local testing/development)
if __name__ == "__main__":
    SECRET_KEY = "your-secret-key" # In a real app, use environment variables
    auth_service = AuthService(SECRET_KEY)

    # Create a token
    user_data = {"sub": "user123", "role": "admin"}
    access_token = auth_service.create_access_token(user_data, expires_delta=timedelta(hours=1))
    print(f"Generated Access Token: {access_token}")

    # Decode a token
    decoded_data = auth_service.decode_access_token(access_token)
    if decoded_data:
        print(f"Decoded Data: {decoded_data}")
    else:
        print("Invalid Token")
