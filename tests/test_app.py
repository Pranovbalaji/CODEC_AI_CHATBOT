import unittest

from app import app


class ChatbotTests(unittest.TestCase):

    def setUp(self):
        app.config.update(
            TESTING=True,
            SECRET_KEY="test-secret-key"
        )

        self.client = app.test_client()

        # Initialize an isolated conversation session.
        self.client.get("/api/history")

    def tearDown(self):
        self.client.delete("/api/history")

    def test_health_endpoint(self):
        response = self.client.get("/api/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["status"], "online")

    def test_python_question(self):
        response = self.client.post(
            "/api/chat",
            json={"message": "What is Python?"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["intent"], "python")
        self.assertTrue(response.json["reply"])

    def test_nlp_question(self):
        response = self.client.post(
            "/api/chat",
            json={
                "message": "Explain natural language processing"
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["intent"], "nlp")

    def test_flask_question(self):
        response = self.client.post(
            "/api/chat",
            json={"message": "What is Flask?"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["intent"], "flask")

    def test_project_ideas(self):
        response = self.client.post(
            "/api/chat",
            json={
                "message": "What are the basic Python projects?"
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["intent"], "projects")

    def test_unknown_question(self):
        response = self.client.post(
            "/api/chat",
            json={
                "message": "How is the weather on Mars?"
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["intent"], "unknown")

    def test_contextual_follow_up(self):
        first = self.client.post(
            "/api/chat",
            json={"message": "What is Python?"}
        )

        second = self.client.post(
            "/api/chat",
            json={"message": "Tell me more"}
        )

        self.assertEqual(first.json["intent"], "python")
        self.assertEqual(second.json["intent"], "python")

        self.assertIn(
            "web development",
            second.json["reply"].lower()
        )

    def test_conversation_history(self):
        self.client.post(
            "/api/chat",
            json={"message": "What is Python?"}
        )

        response = self.client.get("/api/history")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json["messages"]), 2)

    def test_empty_message(self):
        response = self.client.post(
            "/api/chat",
            json={"message": ""}
        )

        self.assertEqual(response.status_code, 400)

    def test_invalid_message_type(self):
        response = self.client.post(
            "/api/chat",
            json={"message": 123}
        )

        self.assertEqual(response.status_code, 400)

    def test_message_length_limit(self):
        response = self.client.post(
            "/api/chat",
            json={"message": "A" * 1001}
        )

        self.assertEqual(response.status_code, 400)

    def test_session_isolation(self):
        second_client = app.test_client()

        self.client.post(
            "/api/chat",
            json={"message": "What is Python?"}
        )

        response = second_client.get("/api/history")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json["messages"]), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)