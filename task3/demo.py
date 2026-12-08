import asyncio
from .tools import execute_tool_calls, tool_loop
from .memory import Conversation

async def main():
    calls = [
        {"id":"call-1","name":"get_order_status","arguments":{"order_id":"1001"}},
        {"id":"call-2","name":"get_customer","arguments":{"customer_id":"C01"}},
        {"id":"call-3","name":"calculate_discount","arguments":{"price":1000,"discount_percent":10}},
    ]
    results = await execute_tool_calls(calls)
    print("Tool calls in one round:", len(results))
    print("Unknown order error:", (await execute_tool_calls([
        {"id":"bad-1","name":"get_order_status","arguments":{"order_id":"9999"}}]))[0])
    # Statelessness: a fresh request only knows what is sent in its messages.
    print("LLMs are stateless: each call must receive the needed conversation messages.")
    conversation = Conversation()
    for turn in range(1, 16):
        if turn == 1:
            conversation.add("user", "Remember this project code: BLUEBIRD-742.")
        else:
            conversation.add("user", f"This is conversation turn {turn}.")
        conversation.add("assistant", f"Reply for turn {turn}.")
    history = conversation.get_messages()
    retained = any("BLUEBIRD-742" in m["content"] for m in history)
    print("Turn 15; early fact retained after summarisation:", retained)
    print("Token budget report:", conversation.token_report())
if __name__ == "__main__":
    asyncio.run(main())
