"""
Unit and Integration Tests for Enterprise Voice AI Control Plane & Support Agent
"""

import unittest
import sys
import os

# Add examples path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../examples/enterprise_voice_support")))

from agent import EnterpriseVoiceSession, CustomerSupportTools
from fastapi.testclient import TestClient
from server import app

class TestEnterpriseVoiceAgent(unittest.TestCase):

    def setUp(self):
        self.session = EnterpriseVoiceSession(session_id="test_sess_001", customer_id="cust_test_123")
        self.client = TestClient(app)

    def test_customer_support_tools(self):
        # Test order status tool
        order_status = CustomerSupportTools.check_order_status("ORD-100")
        self.assertEqual(order_status["status"], "in_transit")
        self.assertIn("items", order_status)

        # Test refund processing tool
        refund = CustomerSupportTools.process_refund("ORD-100", 50.0, "Damaged package")
        self.assertEqual(refund["status"], "approved")
        self.assertEqual(refund["amount_refunded"], 50.0)

        # Test escalation tool
        escalation = CustomerSupportTools.escalate_to_human("System issue", urgency="high")
        self.assertEqual(escalation["status"], "transferred")

    def test_voice_turn_processing(self):
        turn_res = self.session.process_voice_turn("Can you check my order status ORD-88291?")
        self.assertIn("in transit", turn_res["agent_response"].lower())
        self.assertIsNotNone(turn_res["tool_result"])
        
        summary = self.session.get_summary()
        self.assertEqual(summary["turns_count"], 1)
        self.assertEqual(summary["tool_calls_count"], 1)

    def test_fastapi_control_plane_endpoints(self):
        # Health check
        res = self.client.get("/health")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["status"], "healthy")

        # Start session endpoint
        start_res = self.client.post("/api/v1/sessions/start", json={"customer_id": "cust_api_1"})
        self.assertEqual(start_res.status_code, 201)
        session_id = start_res.json()["session_id"]
        
        # Turn processing endpoint
        turn_res = self.client.post(f"/api/v1/sessions/{session_id}/turn", json={
            "user_transcript": "I need a refund for my last order."
        })
        self.assertEqual(turn_res.status_code, 200)
        self.assertIn("refund", turn_res.json()["agent_response"].lower())

        # List sessions
        list_res = self.client.get("/api/v1/sessions")
        self.assertEqual(list_res.status_code, 200)
        self.assertGreaterEqual(list_res.json()["total_active"], 1)

        # End session
        end_res = self.client.post(f"/api/v1/sessions/{session_id}/end")
        self.assertEqual(end_res.status_code, 200)

if __name__ == "__main__":
    unittest.main()
