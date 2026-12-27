"""Route CrewAI embeddings and chat to one OpenAI-compatible endpoint."""

import argparse
import os

import numpy as np
from crewai import LLM
from crewai.rag.embeddings.providers.openai.embedding_callable import (
    OpenAIEmbeddingFunction,
)

BASE_URL = "https://api.greenpt.ai/v1"
MODELS = ("deepseek-v4.1-flash-1214", "glm-5.4")
NOTES = ("Ava checks the draft.", "Sam sends the report on Friday.")


def answer(question: str, model: str) -> str:
    key = os.getenv("GREENPT_API_KEY")
    if not key or any(c.isspace() for c in key):
        raise ValueError("Set GREENPT_API_KEY")
    embed = OpenAIEmbeddingFunction(
        api_base=BASE_URL, api_key=key, model_name="green-embedding"
    )
    vectors = np.stack(embed([question, *NOTES]))
    lengths = np.linalg.norm(vectors, axis=1, keepdims=True)
    if not np.all(np.isfinite(lengths) & (lengths > 0)):
        raise ValueError("Cannot rank zero or invalid vectors")
    unit = vectors / lengths
    note = NOTES[int(np.argmax(unit[1:] @ unit[0]))]
    llm = LLM(model=model, custom_openai=True, base_url=BASE_URL, api_key=key)
    return llm.call(
        [
            {
                "role": "system",
                "content": "Answer only from the note. Say unknown if the answer is missing.",
            },
            {"role": "user", "content": f"Note: {note}\nQuestion: {question}"},
        ]
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", choices=MODELS, default=MODELS[0])
    print(answer("Who sends the report?", parser.parse_args().model))
