# backend/api/middleware.py

from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from backend.auth.auth_service import AuthService

# This should be loaded from environment variables in a real application
SECRET_KEY = "your-secret-key"
auth_service = AuthService(SECRET_KEY)

async def auth_middleware(request: Request, call_next):
    # Skip authentication for specific paths (e.g., health checks, public endpoints)
    if request.url.path in ["/health", "/docs", "/openapi.json"] or request.url.path.startswith("/static"):
        response = await call_next(request)
        return response

    token = request.headers.get("Authorization")
    if not token or not token.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")

    token = token.split(" ")[1]
    decoded_token = auth_service.decode_access_token(token)

    if not decoded_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")

    # Attach user information to the request state
    request.state.user = decoded_token

    response = await call_next(request)
    return response

async def rbac_middleware(request: Request, call_next, required_roles: list[str] = []):
    if not required_roles:
        response = await call_next(request)
        return response

    user_roles = request.state.user.get("role", []) # Assuming 'role' is a string or list of strings
    if isinstance(user_roles, str):
        user_roles = [user_roles]

    if not any(role in user_roles for role in required_roles):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")

    response = await call_next(request)
    return response
