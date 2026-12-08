import asyncio
from task3.tools import execute_tool, execute_tool_calls
from task3.memory import Conversation

def test_unknown_order_error():
    assert "error" in execute_tool("get_order_status", {"order_id":"9999"})

def test_invalid_discount_error():
    assert "error" in execute_tool("calculate_discount", {"price":10,"discount_percent":120})

def test_unknown_tool_error():
    assert "error" in execute_tool("not_a_tool", {})

def test_invalid_arguments_error():
    assert "error" in execute_tool("get_customer", {"customer_id":""})

def test_parallel_tool_results_keep_ids():
    results = asyncio.run(execute_tool_calls([
        {"id":"a","name":"get_customer","arguments":{"customer_id":"C01"}},
        {"id":"b","name":"get_order_status","arguments":{"order_id":"1001"}}]))
    assert [r["tool_call_id"] for r in results] == ["a","b"]

def test_conversation_keeps_early_fact():
    c = Conversation(history_budget=100)
    c.add("user", "Remember BLUEBIRD-742.")
    for i in range(15):
        c.add("user", "A long turn with details " * 15)
        c.add("assistant", "A long response with details " * 15)
    assert any("BLUEBIRD-742" in m["content"] for m in c.get_messages())
