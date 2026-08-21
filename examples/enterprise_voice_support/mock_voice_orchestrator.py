"""
Enterprise Voice AI - Offline Mock Orchestrator CLI
Simulates real-time STT -> LLM -> TTS pipeline for quick demonstration and integration testing.
"""

import sys
import time
import json
from agent import EnterpriseVoiceSession

def main():
    print("=" * 70)
    print("  Enterprise Real-Time AI Voice Support Orchestrator (Demo Runner)")
    print("=" * 70)
    
    session = EnterpriseVoiceSession(session_id="vses_demo_9921", customer_id="cust_acme_corp")
    print(f"\n[+] Voice Session Initialized: {session.session_id} (Customer: {session.customer_id})\n")

    sample_prompts = [
        "Hi, I would like to check the status of my order ORD-88291.",
        "Can you process a refund for my order as well?",
        "I need to speak with a human representative please."
    ]

    for turn_num, prompt in enumerate(sample_prompts, start=1):
        print(f"--- Turn {turn_num} ---")
        print(f"User Speech (Transcribed STT): \"{prompt}\"")
        time.sleep(0.3)  # Simulate STT/LLM latency
        
        result = session.process_voice_turn(prompt, stt_ms=110.0, llm_ms=230.0, tts_ms=160.0)
        
        print(f"Agent Audio Output (TTS): \"{result['agent_response']}\"")
        if result["tool_result"]:
            print(f"Executed Tool Payload: {json.dumps(result['tool_result'], indent=2)}")
        print(f"Turn Latency: {result['latency']['total_turn_ms']}ms (STT: {result['latency']['stt_ms']}ms | LLM: {result['latency']['llm_ms']}ms | TTS: {result['latency']['tts_ms']}ms)\n")

    print("=" * 70)
    print("Session Final Telemetry Summary:")
    print(json.dumps(session.get_summary(), indent=2))
    print("=" * 70)

if __name__ == "__main__":
    main()
