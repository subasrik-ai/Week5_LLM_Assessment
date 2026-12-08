import json
import os
from datetime import date
from pathlib import Path
from dotenv import load_dotenv
try:
    import tiktoken
except ImportError: 
    tiktoken = None

load_dotenv()
LOG_FILE = Path(__file__).with_name("usage.jsonl")

def count_tokens(messages):
    try:
        text = " ".join(str(m.get("content", "")) for m in messages)
        if tiktoken is None:
            return len(text.split())  # Approximation used only when tiktoken is not installed.
        enc = tiktoken.get_encoding("cl100k_base")
        return len(enc.encode(text))
    except Exception:
        return len(" ".join(str(m.get("content", "")) for m in messages).split())

def validate_token_limit(messages, limit=None):
    limit = limit or int(os.getenv("MAX_INPUT_TOKENS", "4000"))
    count = count_tokens(messages)
    if count > limit:
        raise ValueError(f"Input has {count} tokens; limit is {limit}")
    return count

def calculate_cost(input_tokens, output_tokens):
    in_rate = float(os.getenv("OPENAI_INPUT_COST_PER_1M", "0.15"))
    out_rate = float(os.getenv("OPENAI_OUTPUT_COST_PER_1M", "0.60"))
    return input_tokens * in_rate / 1_000_000 + output_tokens * out_rate / 1_000_000

def log_usage(provider, model, input_tokens, output_tokens, cost):
    record = {"date": date.today().isoformat(), "provider": provider, "model": model,
              "input_tokens": input_tokens, "output_tokens": output_tokens,
              "total_tokens": input_tokens + output_tokens, "cost": round(cost, 10)}
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
    return record

def todays_usage():
    total_tokens, total_cost = 0, 0.0
    if LOG_FILE.exists():
        for line in LOG_FILE.read_text(encoding="utf-8").splitlines():
            try:
                row = json.loads(line)
                if row.get("date") == date.today().isoformat():
                    total_tokens += row.get("total_tokens", 0)
                    total_cost += row.get("cost", 0.0)
            except json.JSONDecodeError:
                continue
    return {"date": date.today().isoformat(), "total_tokens": total_tokens,
            "total_cost": round(total_cost, 10)}
