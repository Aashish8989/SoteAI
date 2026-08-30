import hmac
from fastapi import Security, HTTPException, status, Depends
from fastapi.security import APIKeyHeader
from app.core.config import get_settings, Settings

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

def get_api_key(api_key_header: str = Security(api_key_header), settings: Settings = Depends(get_settings)) -> str:
    if not api_key_header:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API Key header missing"
        )
    
    expected_api_key = settings.secret_api_key.get_secret_value()
    
    if not hmac.compare_digest(api_key_header, expected_api_key):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API Key"
        )
    
    return api_key_header
