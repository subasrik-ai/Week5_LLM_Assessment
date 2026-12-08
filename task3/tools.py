import asyncio, json

ORDERS = {"1001": "Shipped", "1002": "In production"}
CUSTOMERS = {"C01": {"name": "Asha", "tier": "gold"}, "C02": {"name": "Ravi", "tier": "silver"}}

TOOL_SCHEMAS = [
 {"type":"function","function":{"name":"get_order_status","description":"Get the current status of an order by its order ID.",
  "parameters":{"type":"object","properties":{"order_id":{"type":"string","description":"Order ID, e.g. 1001"}},
  "required":["order_id"],"additionalProperties":False}}},
 {"type":"function","function":{"name":"get_customer","description":"Get customer details by customer ID.",
  "parameters":{"type":"object","properties":{"customer_id":{"type":"string","description":"Customer ID, e.g. C01"}},
  "required":["customer_id"],"additionalProperties":False}}},
 {"type":"function","function":{"name":"calculate_discount","description":"Calculate price after a percentage discount.",
  "parameters":{"type":"object","properties":{"price":{"type":"number","minimum":0},"discount_percent":{"type":"number","minimum":0,"maximum":100}},
  "required":["price","discount_percent"],"additionalProperties":False}}}
]

def get_order_status(order_id):
    if not isinstance(order_id, str) or not order_id:
        raise ValueError("order_id must be a non-empty string")
    if order_id not in ORDERS:
        raise LookupError(f"Order {order_id} not found")
    return {"order_id": order_id, "status": ORDERS[order_id]}

def get_customer(customer_id):
    if not isinstance(customer_id, str) or not customer_id:
        raise ValueError("customer_id must be a non-empty string")
    if customer_id not in CUSTOMERS:
        raise LookupError(f"Customer {customer_id} not found")
    return CUSTOMERS[customer_id]

def calculate_discount(price, discount_percent):
    if not isinstance(price, (int, float)) or price < 0:
        raise ValueError("price must be a non-negative number")
    if not isinstance(discount_percent, (int, float)) or not 0 <= discount_percent <= 100:
        raise ValueError("discount_percent must be between 0 and 100")
    return {"final_price": round(price * (1 - discount_percent / 100), 2)}

FUNCTIONS = {"get_order_status": get_order_status, "get_customer": get_customer,
             "calculate_discount": calculate_discount}

def execute_tool(name, arguments):
    try:
        if name not in FUNCTIONS:
            raise ValueError(f"Unknown tool: {name}")
        if not isinstance(arguments, dict):
            raise ValueError("Arguments must be a JSON object")
        result = FUNCTIONS[name](**arguments)
        return result
    except Exception as exc:
        return {"error": str(exc)}

async def execute_tool_calls(tool_calls):
    async def one(call):
        name = call["name"]
        args = call.get("arguments", {})
        if isinstance(args, str):
            try:
                args = json.loads(args)
            except json.JSONDecodeError:
                args = None
        return {"tool_call_id": call["id"], "role": "tool",
                "name": name, "content": json.dumps(execute_tool(name, args))}
    return await asyncio.gather(*(one(call) for call in tool_calls))

async def tool_loop(get_model_reply, messages, max_rounds=5):
    for _ in range(max_rounds):
        reply = await get_model_reply(messages)
        if not reply.get("tool_calls"):
            return reply.get("content", "")
        messages.append({"role": "assistant", "tool_calls": reply["tool_calls"]})
        results = await execute_tool_calls(reply["tool_calls"])
        messages.extend(results)
    return "Stopped: maximum 5 tool rounds reached."
