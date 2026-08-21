# Enterprise Real-Time AI Voice Agent Platform

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-009688.svg)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED.svg)](https://www.docker.com/)
[![Redis](https://img.shields.io/badge/Redis-Session%20State-DC382D.svg)](https://redis.io/)

An enterprise-grade platform for building, orchestrating, and scaling real-time conversational AI voice agents. Designed for ultra-low latency audio processing, dynamic STT/LLM/TTS pipeline management, function calling tool integration, and centralized session control.

---

## Architecture Overview

```
+------------------+         WebSockets / WebRTC          +----------------------------------+
|                  | <=================================> |                                  |
| Customer Caller  |                                      | Enterprise Voice AI Control Plane|
| (Voice Stream)   | <---------------------------------- | (FastAPI & Session Manager)      |
+------------------+                                      +----------------------------------+
                                                                 |                 |
                                                                 v                 v
                                                          +--------------+  +---------------+
                                                          | Redis Cache  |  | Tool Execution|
                                                          | Session State|  | (DB/Refunds)  |
                                                          +--------------+  +---------------+
                                                                 |
            +----------------------------------------------------+
            |
            v
+------------------+     +--------------------+     +-------------------+     +------------------+
| Speech-To-Text   | --> | LLM Reasoning &    | --> | Function Calling  | --> | Text-To-Speech   |
| (Deepgram/Azure) |     | Dialog Processing  |     | Tool Execution    |     | (ElevenLabs/v2)  |
+------------------+     +--------------------+     +-------------------+     +------------------+
```

---

## Core Features

- **Real-Time Audio Pipeline Orchestration**: Sub-second latency streaming connecting Speech-to-Text (STT), Large Language Models (LLM), and Text-to-Speech (TTS).
- **Enterprise Customer Support Tools**: Pre-built function calling tools for order status lookup, automated refunds, appointment scheduling, and human escalation queues.
- **FastAPI Control Plane API**: Centralized REST API for session initialization, real-time audio turn processing, telemetry monitoring, and clean teardowns.
- **Redis Session Management**: Distributed state persistence tracking turn latencies, caller conversation history, and tool invocation audits.
- **Containerized Deployment**: Ready-to-use Docker and Docker Compose setup for local development and cloud production.

---

## Technology Stack

- **Core**: Python 3.10+, Asyncio, WebSockets
- **API Framework**: FastAPI, Pydantic v2, Uvicorn
- **Audio Processing**: PyAudio, NumPy, LiveKit Agents Core
- **Orchestration**: Deepgram (STT), OpenAI / Anthropic (LLM), ElevenLabs / Cartesia (TTS)
- **Infrastructure**: Redis, Docker, Docker Compose

---

## Quickstart & Local Development

### 1. Prerequisites
- Python 3.10+
- Docker & Docker Compose (optional)

### 2. Installation
```bash
git clone https://github.com/mynameisjeff-1/enterprise-realtime-voice-ai.git
cd enterprise-realtime-voice-ai

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt || pip install fastapi uvicorn pydantic redis pytest
```

### 3. Environment Setup
Copy the example environment configuration:
```bash
cp .env.example .env
```
Fill in your API keys in `.env` for STT, LLM, and TTS providers.

---

## Running the Platform

### Option A: Using Docker Compose (Recommended)
```bash
cd examples/enterprise_voice_support
docker-compose up --build
```
The FastAPI control plane will be available at `http://localhost:8000`. Direct your browser to `http://localhost:8000/docs` for the interactive OpenAPI documentation.

### Option B: Local CLI Demo Orchestrator
To execute an offline end-to-end simulation of the customer support voice agent without external cloud keys:
```bash
python3 examples/enterprise_voice_support/mock_voice_orchestrator.py
```

### Option C: Standalone FastAPI Control Server
```bash
python3 examples/enterprise_voice_support/server.py
```

---

## API Examples

### 1. Initialize a Voice Session
```bash
curl -X POST "http://localhost:8000/api/v1/sessions/start" \
     -H "Content-Type: application/json" \
     -d '{"customer_id": "cust_acme_102", "stt_provider": "deepgram", "llm_model": "gpt-4o"}'
```

### 2. Process User Speech Turn
```bash
curl -X POST "http://localhost:8000/api/v1/sessions/vses_<SESSION_ID>/turn" \
     -H "Content-Type: application/json" \
     -d '{"user_transcript": "Can you check my order status for ORD-88291?"}'
```

### 3. Fetch Telemetry Metrics
```bash
curl -X GET "http://localhost:8000/metrics"
```

---

## Running Tests

Execute the automated test suite covering session state, tool routing, and control plane API endpoints:
```bash
pytest tests/test_enterprise_voice_agent.py -v
```

---

## Future Enhancements

- Multi-modal video + voice synchronization for AI avatars.
- WebRTC edge media server fallback routing.
- Advanced acoustic noise cancellation pipeline.

---
