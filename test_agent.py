import unittest
from unittest.mock import patch, MagicMock
import asyncio
import json
import os

# Import modules to test
from engine.script_gen import generate_script
from engine.safety_check import safety_check
from main import load_next_topic

class TestAgent(unittest.TestCase):
    def test_safety_check_pass(self):
        safe, reason = safety_check("This is a safe script about space.")
        self.assertTrue(safe)
        self.assertEqual(reason, "Passed")

    def test_safety_check_fail(self):
        safe, reason = safety_check("This script contains violence and death.")
        self.assertFalse(safe)
        self.assertIn("Flagged word detected", reason)

    @patch('engine.script_gen.subprocess.run')
    def test_generate_script_ollama(self, mock_run):
        mock_run.return_value = MagicMock(
            stdout='{"title": "Test Title", "hook": "Hook", "point_1": "P1", "point_2": "P2", "point_3": "P3", "cta": "CTA"}',
            returncode=0
        )
        script = generate_script("Topic")
        self.assertEqual(script["title"], "Test Title")

    def test_load_next_topic(self):
        with open("config/topics_test.json", "w") as f:
            json.dump(["Topic 1", "Topic 2"], f)

        with patch('main.TOPICS_FILE', 'config/topics_test.json'):
            topic = load_next_topic()
            self.assertEqual(topic, "Topic 1")

            # Check rotation
            with open("config/topics_test.json", "r") as f:
                topics = json.load(f)
            self.assertEqual(topics, ["Topic 2", "Topic 1"])

        os.remove("config/topics_test.json")

if __name__ == '__main__':
    unittest.main()
