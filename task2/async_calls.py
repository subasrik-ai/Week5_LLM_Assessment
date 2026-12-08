import asyncio, os, time

async def _mock_question(question, delay=0.05):
    await asyncio.sleep(delay)
    if "FAIL" in question:
        raise RuntimeError("Simulated individual request failure")
    return f"[MOCK ANSWER] {question}"

async def ask_async(question):
    if not os.getenv("OPENAI_API_KEY"):
        return await _mock_question(question)
    from openai import AsyncOpenAI
    client = AsyncOpenAI()
    response = await client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[{"role": "user", "content": question}])
    return response.choices[0].message.content or ""

async def run_batch(questions):
    start = time.perf_counter()
    sequential = []
    for question in questions:
        try:
            sequential.append(await ask_async(question))
        except Exception as exc:
            sequential.append(f"ERROR: {exc}")
    sequential_time = time.perf_counter() - start

    semaphore = asyncio.Semaphore(3)
    async def limited(question):
        async with semaphore:
            try:
                return await ask_async(question)
            except Exception as exc:
                return f"ERROR: {exc}"
    start = time.perf_counter()
    parallel = await asyncio.gather(*(limited(q) for q in questions))
    parallel_time = time.perf_counter() - start
    return {"sequential": sequential, "sequential_seconds": sequential_time,
            "parallel": parallel, "parallel_seconds": parallel_time}
