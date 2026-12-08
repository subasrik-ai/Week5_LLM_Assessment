import asyncio
from .retries import retry_demo, reliable_call, HTTPStatusError
from .async_calls import run_batch

async def main():
    result, calls = retry_demo()
    print("Retry result:", result, "| calls:", calls)
    
    count = {"n": 0}
    def unauthorized():
        count["n"] += 1
        raise HTTPStatusError(401)
    try:
        reliable_call(unauthorized)
    except HTTPStatusError:
        print("401 not retried; calls:", count["n"])
    questions = [f"Question {i}" for i in range(1, 10)] + ["FAIL this question"]
    result = await run_batch(questions)
    print("Sequential seconds:", round(result["sequential_seconds"], 3))
    print("Parallel (semaphore=3) seconds:", round(result["parallel_seconds"], 3))
    print("Parallel results:", result["parallel"])
if __name__ == "__main__":
    asyncio.run(main())
