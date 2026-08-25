import asyncio
from agent import analyze_sentiment

async def test():
    res = await analyze_sentiment("I can't afford it, it's too expensive right now", 'fake_sub')
    print("RESULT:", res)

asyncio.run(test())
