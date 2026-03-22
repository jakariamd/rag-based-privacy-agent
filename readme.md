## RAG-Based IoT Privacy Agent

A retrieval-augmented generation (RAG) service and Streamlit UI for answering privacy and security questions about IoT devices using curated device-policy data and local LLMs (Ollama).

## What This Provides

- RAG service with FAISS-based retrieval and citation-aware answers.
- Streamlit device chat UI for querying a specific device with context.
- Utilities and notebooks for building and inspecting IoT device data.

## Project Layout

- [src/pages/device_chat.py](src/pages/device_chat.py): Streamlit UI for device chat.
- [src/privacy_agent/rag_iot_service.py](src/privacy_agent/rag_iot_service.py): Socket-based RAG service and client.
- [src/privacy_agent/rag_iot_qa.py](src/privacy_agent/rag_iot_qa.py): Local, in-process RAG system.
- [src/privacy_agent/rag_client.py](src/privacy_agent/rag_client.py): Minimal client helpers.
- [src/privacy_agent/rag_iot_data/device_database](src/privacy_agent/rag_iot_data/device_database): RAG artifacts (FAISS index, embeddings, metadata).

## Requirements

- Python 3.13+
- Ollama running locally (for LLM generation)

## Setup

If you use `uv`:

```bash
uv sync
```

If you use `pip`:

```bash
pip install -r requirements.txt
```

Note: There is no `requirements.txt` in this repo today. If you prefer `pip`, create one from [pyproject.toml](pyproject.toml).

## Data Artifacts

The RAG service expects the following files under [src/privacy_agent/rag_iot_data/device_database](src/privacy_agent/rag_iot_data/device_database):

- `corpus.parquet`
- `index.faiss`
- `embeddings.npy`

If any are missing, the service will refuse to start and will log which files are missing.

## Run the RAG Service

```bash
python -m privacy_agent.rag_iot_service --mode service --host localhost --port 8899
```

To check status or send a quick query (from another shell):

```bash
python -c "from privacy_agent.rag_client import status, query; print(status()); print(query('What data does this device collect?'))"
```

## Run the Streamlit UI

```bash
streamlit run src/pages/device_chat.py
```

The UI expects a `device_mac_address` query param. Example:

```text
http://localhost:8501/?device_mac_address=AA:BB:CC:DD:EE:FF
```

## Configuration

These environment variables control the LLM service:

- `OLLAMA_URL` (default: `http://localhost:11434`)
- `LLM_MODEL` (default: `llama3:latest`)
- `LLM_TIMEOUT` (seconds)
- `LLM_MAX_RETRIES`

## Notes

- The RAG service runs as a socket server with a JSON request/response protocol.
- If Ollama is unavailable, the service will return top retrieved passages instead of a generated answer.

## Tests

```bash
pytest
```
