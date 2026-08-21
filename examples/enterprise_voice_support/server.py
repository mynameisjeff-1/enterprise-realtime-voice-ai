"""
Enterprise Real-Time AI Voice Agent - Control Plane Server
Provides REST endpoints for session orchestration, live metrics, and health monitoring.
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks, Query
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List
import uuid
import time
import logging

try:
    from .agent import EnterpriseVoiceSession
except ImportError:
    from agent import EnterpriseVoiceSession

app = FastAPI(
    title="Enterprise Real-Time Voice AI Control Plane API",
    description="Production-grade REST control plane for orchestrating real-time STT/LLM/TTS voice sessions, tool invocations, and telemetry.",
    version="1.0.0"
)

# In-memory session state store (can be backed by Redis in production)
ACTIVE_SESSIONS: Dict[str, EnterpriseVoiceSession] = {}

class StartSessionRequest(BaseModel):
    customer_id: Optional[str] = Field(default=None, description="Optional customer account ID")
    voice_preset: str = Field(default="en-US-Neural2-F", description="TTS voice identifier")
    stt_provider: str = Field(default="deepgram", description="Speech-To-Text engine")
    llm_model: str = Field(default="gpt-4o", description="LLM orchestrator model")

class TurnRequest(BaseModel):
    user_transcript: str = Field(..., description="Transcribed customer speech input")
    stt_latency_ms: Optional[float] = Field(default=115.0)
    llm_latency_ms: Optional[float] = Field(default=240.0)
    tts_latency_ms: Optional[float] = Field(default=170.0)

@app.get("/")
def read_root():
    return {
        "service": "Enterprise Real-Time Voice AI Control Plane",
        "status": "online",
        "version": "1.0.0",
        "documentation": "/docs"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "active_sessions_count": len(ACTIVE_SESSIONS)
    }

@app.post("/api/v1/sessions/start", status_code=201)
def start_session(req: StartSessionRequest):
    session_id = f"vses_{uuid.uuid4().hex[:10]}"
    session = EnterpriseVoiceSession(session_id=session_id, customer_id=req.customer_id)
    ACTIVE_SESSIONS[session_id] = session
    
    return {
        "status": "session_created",
        "session_id": session_id,
        "customer_id": session.customer_id,
        "config": {
            "voice_preset": req.voice_preset,
            "stt_provider": req.stt_provider,
            "llm_model": req.llm_model
        },
        "created_at": session.created_at
    }

@app.get("/api/v1/sessions")
def list_sessions(limit: int = Query(default=50, ge=1, le=100)):
    summaries = [session.get_summary() for session in list(ACTIVE_SESSIONS.values())[:limit]]
    return {
        "total_active": len(ACTIVE_SESSIONS),
        "sessions": summaries
    }

@app.get("/api/v1/sessions/{session_id}")
def get_session(session_id: str):
    if session_id not in ACTIVE_SESSIONS:
        raise HTTPException(status_code=404, detail="Voice session not found")
    session = ACTIVE_SESSIONS[session_id]
    return {
        "summary": session.get_summary(),
        "history": session.history
    }

@app.post("/api/v1/sessions/{session_id}/turn")
def process_session_turn(session_id: str, req: TurnRequest):
    if session_id not in ACTIVE_SESSIONS:
        raise HTTPException(status_code=404, detail="Voice session not found")
    session = ACTIVE_SESSIONS[session_id]
    
    result = session.process_voice_turn(
        transcribed_text=req.user_transcript,
        stt_ms=req.stt_latency_ms,
        llm_ms=req.llm_latency_ms,
        tts_ms=req.tts_latency_ms
    )
    return result

@app.post("/api/v1/sessions/{session_id}/end")
def end_session(session_id: str):
    if session_id not in ACTIVE_SESSIONS:
        raise HTTPException(status_code=404, detail="Voice session not found")
    session = ACTIVE_SESSIONS[session_id]
    session.status = "completed"
    summary = session.get_summary()
    del ACTIVE_SESSIONS[session_id]
    
    return {
        "status": "session_terminated",
        "final_summary": summary
    }

@app.get("/metrics")
def get_aggregated_metrics():
    total_turns = sum(s.metrics["turns_count"] for s in ACTIVE_SESSIONS.values())
    total_tools = sum(s.metrics["tool_calls_count"] for s in ACTIVE_SESSIONS.values())
    
    return {
        "active_sessions": len(ACTIVE_SESSIONS),
        "total_turns_processed": total_turns,
        "total_tool_invocations": total_tools,
        "system": {
            "stt_engine": "Deepgram Nova-2",
            "llm_engine": "OpenAI GPT-4o Realtime",
            "tts_engine": "ElevenLabs Turbo v2.5"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
