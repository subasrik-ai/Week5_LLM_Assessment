import os
from dotenv import load_dotenv
from .common import validate_token_limit, log_usage, calculate_cost

load_dotenv()

def ask_openai(prompt):
    messages = [{"role": "user", "content": prompt}]
    validate_token_limit(messages)
    if not os.getenv("OPENAI_API_KEY"):
        answer, model, input_tokens, output_tokens = (
            "[MOCK OPENAI] " + prompt, "mock-openai", len(prompt.split()), len(prompt.split()) + 2)
    else:
        from openai import OpenAI
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        response = client.chat.completions.create(model=model, messages=messages)
        answer = response.choices[0].message.content or ""
        input_tokens = response.usage.prompt_tokens
        output_tokens = response.usage.completion_tokens
    cost = calculate_cost(input_tokens, output_tokens)
    log_usage("openai", model, input_tokens, output_tokens, cost)
    print(f"Model: {model}\nInput tokens: {input_tokens}; output tokens: {output_tokens}\n{answer}")
    return {"answer": answer, "model": model, "input_tokens": input_tokens,
            "output_tokens": output_tokens, "cost": cost}

def ask_claude(prompt, system):
    messages = [{"role": "user", "content": prompt}]
    validate_token_limit([{"role": "system", "content": system}, *messages])
    if not os.getenv("ANTHROPIC_API_KEY"):
        answer, model, input_tokens, output_tokens = (
            "[MOCK CLAUDE] " + prompt, "mock-claude", len((system + prompt).split()), len(prompt.split()) + 2)
    else:
        import anthropic
        client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        model = os.getenv("ANTHROPIC_MODEL", "claude-3-5-haiku-latest")
        response = client.messages.create(model=model, max_tokens=1000, system=system, messages=messages)
        answer = "".join(block.text for block in response.content if getattr(block, "text", None))
        input_tokens, output_tokens = response.usage.input_tokens, response.usage.output_tokens
    cost = calculate_cost(input_tokens, output_tokens)  # illustrative OpenAI rates; configure provider rates as needed
    log_usage("anthropic", model, input_tokens, output_tokens, cost)
    print(f"Model: {model}\nInput tokens: {input_tokens}; output tokens: {output_tokens}\n{answer}")
    return {"answer": answer, "model": model, "input_tokens": input_tokens,
            "output_tokens": output_tokens, "cost": cost}
