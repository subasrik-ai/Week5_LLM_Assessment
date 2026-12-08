import os
import time
from .providers import ask_openai, ask_claude

def measure_stream_first_token(prompt):
    start = time.perf_counter()
    if os.getenv("OPENAI_API_KEY"):
        from openai import OpenAI
        client = OpenAI()
        stream = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[{"role": "user", "content": prompt}], stream=True)
        for chunk in stream:
            piece = chunk.choices[0].delta.content
            if piece:
                return time.perf_counter() - start
    else:
        # Offline mock: yield the first word immediately.
        next(iter(("[MOCK STREAM] " + prompt).split()))
        return time.perf_counter() - start
    return time.perf_counter() - start

def main():
    ask_openai("Explain what an API is in one sentence.")
    ask_claude("Explain what an API is in one sentence.", "You are a helpful tutor.")
    start = time.perf_counter()
    ask_openai("Say hello.")
    non_stream_time = time.perf_counter() - start
    first_token_time = measure_stream_first_token("Say hello.")
    print(f"Non-streaming response time: {non_stream_time:.3f}s")
    print(f"Streaming time to first token: {first_token_time:.3f}s")
    print("Compare these measured values on your machine; network and provider load affect live results.")

if __name__ == "__main__":
    main()
