import hashlib
import hmac

from fastapi import Header, HTTPException

from app.config import settings

_EXPECTED = hashlib.sha256(settings.squad_api_shared_secret.encode("utf-8")).digest()


async def require_api_key(x_api_key: str = Header(default="")) -> None:
    """FastAPI dependency: 401s any request without a valid `x-api-key`. Both sides are hashed to
    fixed-length bytes before the constant-time compare: `hmac.compare_digest` on str raises
    TypeError for non-ASCII input (a 500 instead of a 401), and an empty key is never valid."""
    provided = hashlib.sha256(x_api_key.encode("utf-8", "surrogatepass")).digest()
    if not x_api_key or not hmac.compare_digest(provided, _EXPECTED):
        raise HTTPException(status_code=401, detail="Unauthorized")
