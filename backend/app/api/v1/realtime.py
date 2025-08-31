"""
Real-time translation WebSocket endpoints
"""

import json
import logging
from typing import Dict, Any
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from fastapi.websockets import WebSocketState
import asyncio
from uuid import uuid4

from app.services.translation_service import TranslationService
from app.core.dependencies import get_translation_service

logger = logging.getLogger(__name__)
router = APIRouter()

# Active WebSocket connections
connections: Dict[str, WebSocket] = {}


@router.websocket("/translate")
async def realtime_translate_websocket(
    websocket: WebSocket,
    translation_service: TranslationService = Depends(get_translation_service)
):
    """
    WebSocket endpoint for real-time translation
    
    Client sends:
    {
        "type": "session.create",
        "source_lang": "zh",
        "target_lang": "en", 
        "session_id": "optional-session-id"
    }
    
    {
        "type": "audio.send",
        "session_id": "session-id",
        "audio_data": "base64-encoded-audio"
    }
    
    {
        "type": "text.send", 
        "session_id": "session-id",
        "text": "text to translate"
    }
    
    Server responds:
    {
        "type": "session.created",
        "session_id": "session-id",
        "status": "connected"
    }
    
    {
        "type": "translation.result",
        "session_id": "session-id", 
        "original_text": "original text",
        "translated_text": "translated text",
        "confidence": 0.95
    }
    """
    await websocket.accept()
    
    connection_id = str(uuid4())
    connections[connection_id] = websocket
    
    logger.info(f"WebSocket connection established: {connection_id}")
    
    try:
        await websocket.send_json({
            "type": "connection.established",
            "connection_id": connection_id,
            "message": "WebSocket connection ready"
        })
        
        async for message in websocket.iter_text():
            try:
                data = json.loads(message)
                await handle_websocket_message(websocket, data, translation_service)
                
            except json.JSONDecodeError:
                await websocket.send_json({
                    "type": "error",
                    "message": "Invalid JSON format"
                })
            except Exception as e:
                logger.error(f"Error handling WebSocket message: {e}")
                await websocket.send_json({
                    "type": "error", 
                    "message": f"Internal server error: {str(e)}"
                })
    
    except WebSocketDisconnect:
        logger.info(f"WebSocket connection closed: {connection_id}")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        if connection_id in connections:
            del connections[connection_id]
        
        # Clean up any associated real-time sessions
        # This would be handled by the translation service
        logger.info(f"WebSocket connection cleanup completed: {connection_id}")


async def handle_websocket_message(
    websocket: WebSocket, 
    data: Dict[str, Any], 
    translation_service: TranslationService
):
    """Handle incoming WebSocket messages"""
    message_type = data.get("type")
    
    if message_type == "session.create":
        await handle_session_create(websocket, data, translation_service)
    elif message_type == "session.close":
        await handle_session_close(websocket, data, translation_service)
    elif message_type == "text.translate":
        await handle_text_translate(websocket, data, translation_service)
    elif message_type == "audio.send":
        await handle_audio_send(websocket, data, translation_service)
    elif message_type == "ping":
        await websocket.send_json({"type": "pong", "timestamp": data.get("timestamp")})
    else:
        await websocket.send_json({
            "type": "error",
            "message": f"Unknown message type: {message_type}"
        })


async def handle_session_create(
    websocket: WebSocket,
    data: Dict[str, Any], 
    translation_service: TranslationService
):
    """Handle real-time session creation"""
    try:
        source_lang = data.get("source_lang", "zh")
        target_lang = data.get("target_lang", "en") 
        session_id = data.get("session_id", str(uuid4()))
        
        # Validate language codes
        supported_langs = translation_service.get_supported_languages()
        if source_lang not in supported_langs or target_lang not in supported_langs:
            await websocket.send_json({
                "type": "error",
                "message": f"Unsupported language. Supported: {supported_langs}"
            })
            return
        
        # Create real-time session
        success = await translation_service.create_realtime_session(
            session_id, source_lang, target_lang
        )
        
        if success:
            await websocket.send_json({
                "type": "session.created",
                "session_id": session_id,
                "source_lang": source_lang,
                "target_lang": target_lang,
                "status": "connected"
            })
            logger.info(f"Real-time session created: {session_id}")
        else:
            await websocket.send_json({
                "type": "error",
                "message": "Failed to create real-time session"
            })
            
    except Exception as e:
        logger.error(f"Error creating session: {e}")
        await websocket.send_json({
            "type": "error",
            "message": f"Session creation failed: {str(e)}"
        })


async def handle_session_close(
    websocket: WebSocket,
    data: Dict[str, Any],
    translation_service: TranslationService
):
    """Handle real-time session closure"""
    try:
        session_id = data.get("session_id")
        if not session_id:
            await websocket.send_json({
                "type": "error",
                "message": "session_id is required"
            })
            return
        
        await translation_service.close_realtime_session(session_id)
        
        await websocket.send_json({
            "type": "session.closed",
            "session_id": session_id,
            "status": "disconnected"
        })
        
        logger.info(f"Real-time session closed: {session_id}")
        
    except Exception as e:
        logger.error(f"Error closing session: {e}")
        await websocket.send_json({
            "type": "error",
            "message": f"Session closure failed: {str(e)}"
        })


async def handle_text_translate(
    websocket: WebSocket,
    data: Dict[str, Any],
    translation_service: TranslationService
):
    """Handle text translation request"""
    try:
        text = data.get("text")
        source_lang = data.get("source_lang", "zh")
        target_lang = data.get("target_lang", "en")
        session_id = data.get("session_id", str(uuid4()))
        
        if not text:
            await websocket.send_json({
                "type": "error",
                "message": "text is required"
            })
            return
        
        # Perform translation
        from app.schemas.translation import SupportedLanguage
        
        # Convert string codes to enum values
        source_lang_enum = SupportedLanguage(source_lang)
        target_lang_enum = SupportedLanguage(target_lang)
        
        result = await translation_service.translate(
            text, source_lang_enum, target_lang_enum
        )
        
        await websocket.send_json({
            "type": "translation.result",
            "session_id": session_id,
            "translation_id": result.translation_id,
            "original_text": text,
            "translated_text": result.translated_text,
            "source_lang": result.source_language.value,
            "target_lang": result.target_language.value,
            "confidence": result.confidence,
            "created_at": result.created_at.isoformat()
        })
        
        logger.info(f"Text translation completed: {session_id}")
        
    except ValueError as e:
        await websocket.send_json({
            "type": "error",
            "message": f"Invalid language code: {str(e)}"
        })
    except Exception as e:
        logger.error(f"Error translating text: {e}")
        await websocket.send_json({
            "type": "error",
            "message": f"Translation failed: {str(e)}"
        })


async def handle_audio_send(
    websocket: WebSocket,
    data: Dict[str, Any],
    translation_service: TranslationService
):
    """Handle audio data for real-time translation"""
    try:
        session_id = data.get("session_id")
        audio_data = data.get("audio_data")  # Base64 encoded
        
        if not session_id:
            await websocket.send_json({
                "type": "error",
                "message": "session_id is required"
            })
            return
            
        if not audio_data:
            await websocket.send_json({
                "type": "error", 
                "message": "audio_data is required"
            })
            return
        
        # Decode base64 audio data
        import base64
        try:
            audio_bytes = base64.b64decode(audio_data)
        except Exception as e:
            await websocket.send_json({
                "type": "error",
                "message": f"Invalid base64 audio data: {str(e)}"
            })
            return
        
        # Send audio to real-time session
        await translation_service.send_audio_to_session(session_id, audio_bytes)
        
        await websocket.send_json({
            "type": "audio.received",
            "session_id": session_id,
            "audio_length": len(audio_bytes),
            "status": "processing"
        })
        
        logger.debug(f"Audio data sent to session: {session_id}")
        
    except ValueError as e:
        await websocket.send_json({
            "type": "error",
            "message": f"Session not found: {str(e)}"
        })
    except Exception as e:
        logger.error(f"Error handling audio: {e}")
        await websocket.send_json({
            "type": "error",
            "message": f"Audio processing failed: {str(e)}"
        })


@router.get("/connections")
async def get_active_connections():
    """Get information about active WebSocket connections"""
    active_connections = []
    
    for connection_id, websocket in connections.items():
        status = "connected" if websocket.client_state == WebSocketState.CONNECTED else "disconnected"
        active_connections.append({
            "connection_id": connection_id,
            "status": status,
            "client": str(websocket.client) if websocket.client else None
        })
    
    return {
        "active_connections": len(active_connections),
        "connections": active_connections
    }


@router.post("/broadcast")
async def broadcast_message(message: Dict[str, Any]):
    """Broadcast a message to all connected WebSocket clients"""
    if not connections:
        return {"message": "No active connections"}
    
    disconnected_connections = []
    
    for connection_id, websocket in connections.items():
        try:
            if websocket.client_state == WebSocketState.CONNECTED:
                await websocket.send_json({
                    "type": "broadcast",
                    "data": message
                })
            else:
                disconnected_connections.append(connection_id)
        except Exception as e:
            logger.error(f"Error broadcasting to {connection_id}: {e}")
            disconnected_connections.append(connection_id)
    
    # Clean up disconnected connections
    for connection_id in disconnected_connections:
        if connection_id in connections:
            del connections[connection_id]
    
    return {
        "message": "Broadcast completed",
        "sent_to": len(connections) - len(disconnected_connections),
        "failed": len(disconnected_connections)
    }