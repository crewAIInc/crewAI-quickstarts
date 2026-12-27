# Route embeddings and chat to one OpenAI-compatible endpoint

This example answers a question from two short notes. It embeds the question and both notes in one batch, scores them locally with cosine similarity, and passes only the best match to the chat model. A zero or non-finite vector stops the run before chat. No vector database is required.

CrewAI's two clients take different arguments. The embedding function uses `api_base` and `model_name`. The chat client uses `base_url` and `model`. With `custom_openai=True`, CrewAI uses its OpenAI-compatible client even when a model name suggests another provider. Both clients receive the same explicit key.

## Run offline

From this directory, install the dependencies in a Python 3.12 virtual environment. The installation downloads packages. The tests use synthetic HTTP responses and dummy credentials.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
CREWAI_DISABLE_TELEMETRY=true OTEL_SDK_DISABLED=true .venv/bin/python -m unittest -v test_retrieve.py
```

The test vectors deliberately give the unrelated note a larger dot product. Normalization makes the relevant note rank first. The tests check both request paths, the key, the model IDs, the selected note and the missing-key and zero-vector cases.

## Try a real prompt

This example uses [GreenPT's EU endpoint](https://docs.greenpt.ai/get-started). Set `GREENPT_API_KEY` through your environment or a secret manager. Use an API credit key with access to `green-embedding` and your chosen chat model. Check [model access](https://docs.greenpt.ai/models) first.

Choose one command. Each run sends one billable embedding batch and one billable chat request under normal conditions. Both notes are sent for embedding. Keep the sample data synthetic.

```sh
.venv/bin/python retrieve.py --model deepseek-v4.1-flash-1214
.venv/bin/python retrieve.py --model glm-5.4
```

The expected answer identifies Sam. To adapt the example to another endpoint, update the URL, credential variable and models in `retrieve.py`. Check that its embedding API supports batches and the response format requested by the OpenAI SDK.
