import base64
import json
import os
import struct
import unittest
from unittest.mock import patch

import httpx
from retrieve import MODELS, answer


class RetrievalTest(unittest.TestCase):
    def test_routes(self):
        for model in MODELS:
            seen = []

            def reply(transport, request, model=model, seen=seen):
                data = json.loads(request.content)
                seen.append(data["model"])
                self.assertEqual(request.headers["Authorization"], "Bearer dummy")
                if data["model"] == "green-embedding":
                    self.assertEqual(
                        str(request.url), "https://api.greenpt.ai/v1/embeddings"
                    )
                    self.assertEqual(len(data["input"]), 3)
                    rows = []
                    for i, vector in enumerate([[1.0, 0.0], [5.0, 10.0], [1.0, 0.0]]):
                        if data.get("encoding_format") == "base64":
                            vector = base64.b64encode(
                                struct.pack("2f", *vector)
                            ).decode()
                        rows.append(
                            {"index": i, "object": "embedding", "embedding": vector}
                        )
                    return httpx.Response(200, json={"data": rows, "object": "list"})
                self.assertEqual(
                    str(request.url), "https://api.greenpt.ai/v1/chat/completions"
                )
                self.assertEqual(data["model"], model)
                self.assertIn("Sam", str(data["messages"]))
                self.assertNotIn("Ava", str(data["messages"]))
                return httpx.Response(
                    200,
                    json={
                        "id": "test",
                        "created": 1234,
                        "model": model,
                        "object": "chat.completion",
                        "choices": [
                            {
                                "index": 0,
                                "finish_reason": "stop",
                                "message": {"role": "assistant", "content": "Sam"},
                            }
                        ],
                    },
                )

            with (
                self.subTest(model=model),
                patch.dict(os.environ, GREENPT_API_KEY="dummy", OPENAI_API_KEY="wrong"),
                patch.object(
                    httpx.HTTPTransport,
                    "handle_request",
                    autospec=True,
                    side_effect=reply,
                ),
            ):
                self.assertEqual(answer("Who sends the report?", model), "Sam")
                self.assertEqual(seen, ["green-embedding", model])

    def test_missing_key(self):
        with patch.dict(os.environ, GREENPT_API_KEY=""), self.assertRaises(ValueError):
            answer("Question", MODELS[0])

    def test_zero_vector_stops_before_chat(self):
        with (
            patch.dict(os.environ, GREENPT_API_KEY="dummy"),
            patch("retrieve.OpenAIEmbeddingFunction") as embed,
            patch("retrieve.LLM") as chat,
        ):
            embed.return_value.return_value = [[0.0, 0.0], [1.0, 0.0], [0.0, 1.0]]
            with self.assertRaisesRegex(ValueError, "Cannot rank"):
                answer("Who sends the report?", MODELS[0])
            chat.assert_not_called()
