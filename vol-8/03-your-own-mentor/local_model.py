"""The only file that talks to a model, and the only network call in the mentor.

Both models run in Ollama on this machine. If you ever swap in a cloud model,
this is the file you change, and the README says what would start to leave.
"""
import json
import sys
import urllib.error
import urllib.request

HOST = "http://localhost:11434"
CHAT_MODEL = "gemma3:4b"            # gpt-oss:20b if you have the memory for it
EMBED_MODEL = "embeddinggemma"      # also from Google, turns text into numbers


def _post(path, body):
    request = urllib.request.Request(
        HOST + path, data=json.dumps(body).encode(), headers={"content-type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=600) as reply:
            return json.load(reply)
    except urllib.error.HTTPError as error:
        sys.exit(f"Ollama said no: {error.read().decode('utf-8', 'replace')}\n"
                 f"Did you run: ollama pull {body['model']}")
    except OSError as error:
        sys.exit(f"cannot reach Ollama at {HOST} ({error}). Is it running?")


def chat(messages, model=CHAT_MODEL, schema=None):
    """One reply. With a schema, Ollama forces the answer into that JSON shape."""
    body = {"model": model, "messages": messages, "stream": False,
            "options": {"temperature": 0.2, "num_ctx": 8192}}
    if schema:
        body["format"] = schema
    return _post("/api/chat", body)["message"]["content"].strip()


def embed(texts):
    """One list of numbers per text. Similar meanings point in similar directions."""
    return _post("/api/embed", {"model": EMBED_MODEL, "input": texts})["embeddings"]
