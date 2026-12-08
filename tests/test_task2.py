import pytest
from task2.retries import retry_demo, reliable_call, HTTPStatusError

def test_retries_twice_then_success():
    result, calls = retry_demo()
    assert result == "success"
    assert calls == 3

def test_401_is_not_retried():
    calls = {"n":0}
    def unauthorized():
        calls["n"] += 1
        raise HTTPStatusError(401)
    with pytest.raises(HTTPStatusError):
        reliable_call(unauthorized)
    assert calls["n"] == 1
