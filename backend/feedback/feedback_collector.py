# backend/feedback/feedback_collector.py

from typing import Dict, Any, Optional
import asyncio
import json
from datetime import datetime

class FeedbackCollector:
    def __init__(self, feedback_file: str = "./feedback_data.json"):
        self.feedback_file = feedback_file
        print(f"[FeedbackCollector] Initialized. Storing feedback in {self.feedback_file}.")

    def _read_feedback_file(self) -> List[Dict[str, Any]]:
        if not os.path.exists(self.feedback_file):
            return []
        with open(self.feedback_file, 'r') as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []

    def _write_feedback_file(self, all_feedback: List[Dict[str, Any]]):
        with open(self.feedback_file, 'w') as f:
            json.dump(all_feedback, f, indent=2)

    async def collect_feedback(self, feedback_data: Dict[str, Any]) -> Dict[str, Any]:
        """Collects user feedback on generated answers."""
        print("[FeedbackCollector] Collecting feedback.")
        
        feedback_id = feedback_data.get("feedback_id", str(uuid.uuid4()))
        timestamp = datetime.utcnow().isoformat()

        new_feedback_entry = {
            "feedback_id": feedback_id,
            "timestamp": timestamp,
            **feedback_data # Merge incoming feedback data
        }

        all_feedback = self._read_feedback_file()
        all_feedback.append(new_feedback_entry)
        self._write_feedback_file(all_feedback)
        
        print(f"[FeedbackCollector] Received feedback (ID: {feedback_id}): {json.dumps(new_feedback_entry, indent=2)}")

        return {"status": "feedback_received", "feedback_id": feedback_id, "timestamp": timestamp}

# Example Usage
if __name__ == "__main__":
    import uuid
    import os

    async def main():
        collector = FeedbackCollector()

        feedback = {
            "query": "What is the capital of France?",
            "answer": "The capital of France is Paris.",
            "user_id": "test_user_1",
            "rating": "thumbs_up",
            "comment": "Very accurate!",
            "trace_id": "mock-trace-xyz"
        }

        response = await collector.collect_feedback(feedback)
        print("\n--- Feedback Collection Response ---")
        print(response)

    asyncio.run(main())
