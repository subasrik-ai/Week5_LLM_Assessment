from task1.common import count_tokens, validate_token_limit, calculate_cost

def test_count_tokens():
    assert count_tokens([{"role":"user","content":"hello"}]) > 0

def test_token_limit_rejects_large_input():
    try:
        validate_token_limit([{"content":"word " * 100}], limit=2)
        assert False
    except ValueError:
        assert True

def test_cost_is_non_negative():
    assert calculate_cost(100, 50) >= 0
