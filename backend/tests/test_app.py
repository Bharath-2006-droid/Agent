import sys
import types

import numpy as np
import pytest
from fastapi.testclient import TestClient


class FakeModel:
    def __init__(self, *args, **kwargs):
        pass

    def encode(self, texts):
        return np.ones((len(texts), 4))


def fake_chat(model, messages, stream=False, keep_alive=None):
    fake_chat.messages = messages
    reply = {"message": {"content": "answer"}}
    return iter([reply]) if stream else reply


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    # No model downloads or Ollama server needed
    sys.modules["sentence_transformers"] = types.SimpleNamespace(
        SentenceTransformer=FakeModel
    )
    sys.modules["ollama"] = types.SimpleNamespace(chat=fake_chat)

    # The app uses paths relative to the working directory
    with pytest.MonkeyPatch.context() as patch:
        patch.chdir(tmp_path_factory.mktemp("work"))
        from app.main import app

        yield TestClient(app)


def upload(client, name, text):
    return client.post("/upload", files={"file": (name, text.encode())})


def stored():
    from app.services.rag import collection

    return collection.get()["documents"]


def test_second_document_is_stored(client):
    assert upload(client, "a.txt", "first notes").status_code == 200
    assert upload(client, "b.txt", "second notes").status_code == 200
    assert sorted(stored()) == ["first notes", "second notes"]


def test_reupload_replaces_the_old_version(client):
    upload(client, "a.txt", "updated notes")
    assert sorted(stored()) == ["second notes", "updated notes"]


def test_filename_cannot_leave_upload_folder(client):
    response = upload(client, "../../escape.txt", "text")
    assert response.json()["filename"] == "escape.txt"


def test_empty_document_is_rejected(client):
    assert upload(client, "empty.txt", "   ").status_code == 400


def test_history_is_separate_per_session(client):
    client.post("/chat", json={"prompt": "question one", "session_id": "x"})
    client.post("/chat", json={"prompt": "question two", "session_id": "y"})
    assert "question one" not in str(fake_chat.messages)

    client.post("/chat/stream", json={"prompt": "follow up", "session_id": "x"})
    assert fake_chat.messages[1] == {"role": "user", "content": "question one"}
