import httpx
import asyncio

async def test():
    url = 'https://api.mymemory.translated.net/get'
    params = {
        'q': '会议主题是讨论项目进度',
        'langpair': 'zh|en'
    }
    async with httpx.AsyncClient(timeout=10.0) as client:
        r = await client.get(url, params=params)
        print(r.json())

asyncio.run(test())