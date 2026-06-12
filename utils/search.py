import aiohttp

HF_API = "https://gopallikehack-Gpsirtgbot.hf.space"

async def search_telegram(query: str, search_type: str = "all"):
    if search_type == "username":
        url = f"{HF_API}/search/username?q={query}&limit=5"
    elif search_type == "user_id":
        url = f"{HF_API}/search/user_id?q={query}&limit=5"
    else:
        url = f"{HF_API}/search?q={query}&limit=5"
    
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            return await resp.json()
