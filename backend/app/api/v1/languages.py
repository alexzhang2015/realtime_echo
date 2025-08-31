"""Languages API endpoints"""

from fastapi import APIRouter
from app.schemas.translation import SupportedLanguage

router = APIRouter()


@router.get("/")
async def get_supported_languages():
    """Get list of supported languages"""
    languages = [
        {
            "code": lang.value,
            "name": lang.name.title().replace("_", " ")
        }
        for lang in SupportedLanguage
    ]
    
    return {
        "languages": languages,
        "count": len(languages)
    }


@router.get("/{language_code}")
async def get_language_info(language_code: str):
    """Get information about a specific language"""
    try:
        lang = SupportedLanguage(language_code)
        return {
            "code": lang.value,
            "name": lang.name.title().replace("_", " "),
            "supported": True
        }
    except ValueError:
        return {
            "code": language_code,
            "name": "Unknown",
            "supported": False
        }