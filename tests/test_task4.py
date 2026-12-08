def test_health_is_public(client):
    assert client.get("/health").status_code == 200

def test_missing_key_returns_401(client):
    assert client.post("/sessions").status_code == 401

def test_invalid_key_returns_403(client):
    assert client.post("/sessions", headers={"x-api-key":"wrong"}).status_code == 403

def test_create_session(client, auth_headers):
    response = client.post("/sessions", headers=auth_headers)
    assert response.status_code == 200
    assert "session_id" in response.json()

def test_chat_and_get_messages(client, auth_headers):
    sid = client.post("/sessions", headers=auth_headers).json()["session_id"]
    response = client.post(f"/sessions/{sid}/chat", headers=auth_headers,
                           json={"message":"Hello"})
    assert response.status_code == 200
    assert "Mock assistant" in response.json()["reply"]
    assert len(client.get(f"/sessions/{sid}/messages", headers=auth_headers).json()["messages"]) == 2

def test_empty_message_returns_422(client, auth_headers):
    sid = client.post("/sessions", headers=auth_headers).json()["session_id"]
    assert client.post(f"/sessions/{sid}/chat", headers=auth_headers,
                       json={"message":""}).status_code == 422

def test_long_message_returns_413(client, auth_headers):
    sid = client.post("/sessions", headers=auth_headers).json()["session_id"]
    assert client.post(f"/sessions/{sid}/chat", headers=auth_headers,
                       json={"message":"x"*2001}).status_code == 413

def test_unknown_session_returns_404(client, auth_headers):
    response = client.post("/sessions/not-real/chat", headers=auth_headers,
                           json={"message":"hello"})
    assert response.status_code == 404
    assert "error" in response.json()
