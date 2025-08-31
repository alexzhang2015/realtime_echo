"""
Translation API endpoints
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from typing import List, Optional
import logging
from uuid import uuid4

from app.schemas.translation import (
    TranslateRequest,
    TranslateResponse,
    BatchTranslateRequest,
    BatchTranslateResponse,
    TranslationHistory
)
from app.services.translation_service import TranslationService
from app.services.cache_service import CacheService
from app.core.dependencies import get_translation_service, get_cache_service

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/text", response_model=TranslateResponse)
async def translate_text(
    request: TranslateRequest,
    background_tasks: BackgroundTasks,
    translation_service: TranslationService = Depends(get_translation_service),
    cache_service: CacheService = Depends(get_cache_service)
) -> TranslateResponse:
    """
    Translate text from source language to target language
    """
    try:
        # Check cache first
        cache_key = f"translate:{request.source_lang}:{request.target_lang}:{hash(request.text)}"
        cached_result = await cache_service.get(cache_key)
        
        if cached_result:
            logger.info(f"Cache hit for translation: {request.text[:50]}...")
            return TranslateResponse(
                translated_text=cached_result,
                source_language=request.source_lang,
                target_language=request.target_lang,
                confidence=0.95,
                translation_id=str(uuid4())
            )
        
        # Perform translation
        result = await translation_service.translate(
            text=request.text,
            source_lang=request.source_lang,
            target_lang=request.target_lang
        )
        
        # Cache result in background
        background_tasks.add_task(
            cache_service.set,
            cache_key,
            result.translated_text,
            3600  # 1 hour TTL
        )
        
        logger.info(f"Translation completed: {request.text[:50]}... -> {result.translated_text[:50]}...")
        
        return result
        
    except Exception as e:
        logger.error(f"Translation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Translation failed: {str(e)}")


@router.post("/batch", response_model=BatchTranslateResponse)
async def translate_batch(
    request: BatchTranslateRequest,
    translation_service: TranslationService = Depends(get_translation_service)
) -> BatchTranslateResponse:
    """
    Batch translate multiple texts
    """
    try:
        results = []
        
        for text in request.texts:
            result = await translation_service.translate(
                text=text,
                source_lang=request.source_lang,
                target_lang=request.target_lang
            )
            results.append(result)
        
        return BatchTranslateResponse(
            results=results,
            batch_id=str(uuid4())
        )
        
    except Exception as e:
        logger.error(f"Batch translation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Batch translation failed: {str(e)}")


@router.get("/detect/{text}")
async def detect_language(
    text: str,
    translation_service: TranslationService = Depends(get_translation_service)
) -> dict:
    """
    Detect the language of given text
    """
    try:
        detected = await translation_service.detect_language(text)
        return {
            "detected_language": detected.language,
            "confidence": detected.confidence,
            "text_length": len(text)
        }
        
    except Exception as e:
        logger.error(f"Language detection failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Language detection failed: {str(e)}")


@router.get("/history/{session_id}")
async def get_translation_history(
    session_id: str,
    limit: int = 50,
    cache_service: CacheService = Depends(get_cache_service)
) -> List[TranslationHistory]:
    """
    Get translation history for a session
    """
    try:
        history = await cache_service.get_list(f"history:{session_id}", limit)
        return history or []
        
    except Exception as e:
        logger.error(f"Failed to get translation history: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve history")


@router.delete("/history/{session_id}")
async def clear_translation_history(
    session_id: str,
    cache_service: CacheService = Depends(get_cache_service)
) -> dict:
    """
    Clear translation history for a session
    """
    try:
        await cache_service.delete(f"history:{session_id}")
        return {"message": "History cleared successfully"}
        
    except Exception as e:
        logger.error(f"Failed to clear translation history: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to clear history")


@router.post("/feedback")
async def submit_translation_feedback(
    translation_id: str,
    rating: int,
    feedback: Optional[str] = None
) -> dict:
    """
    Submit feedback for a translation
    """
    try:
        if not 1 <= rating <= 5:
            raise HTTPException(status_code=400, detail="Rating must be between 1 and 5")
        
        # Store feedback (in production, save to database)
        logger.info(f"Translation feedback received: ID={translation_id}, Rating={rating}")
        
        return {
            "message": "Feedback submitted successfully",
            "translation_id": translation_id
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to submit feedback: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to submit feedback")