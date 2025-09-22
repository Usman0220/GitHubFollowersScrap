import aiohttp
import asyncio
import re
import async_timeout

BASE_URL = "https://github.com/{}?tab=followers"
MAX_DEPTH = 99999999999999999999993
START_USER = "Usman0220"
OUTPUT_FILE = "g.txt"

FOLLOWER_RE = re.compile(r'data-hovercard-url="/users/([^/"]+)')

async def fetch_followers(session, user, retries=3):
    url = BASE_URL.format(user)
    for attempt in range(retries):
        try:
            async with async_timeout.timeout(20):
                async with session.get(url) as resp:
                    if resp.status == 200:
                        html = await resp.text()
                        followers = list(set(FOLLOWER_RE.findall(html)))
                        followers = [f for f in followers if f.lower() != user.lower()]
                        return followers
                    else:
                        print(f"Failed {user}: HTTP {resp.status}")
                        return []
        except Exception as e:
            print(f"Error fetching {user} (attempt {attempt+1}): {e}")
            await asyncio.sleep(2)
    return []  # give up after retries

async def crawl(session, user, depth, seen, file):
    if depth > MAX_DEPTH or user in seen:
        return
    seen.add(user)

    followers = await fetch_followers(session, user)
    if followers:
        print(f"Followers of {user}: {followers}", flush=True)
        file.write(f"{user}: {followers}\n")
        file.flush()

    tasks = []
    for f in followers:
        if f not in seen:
            tasks.append(crawl(session, f, depth + 1, seen, file))

    await asyncio.gather(*tasks)

async def main():
    seen = set()
    async with aiohttp.ClientSession() as session:
        with open(OUTPUT_FILE, "a") as file:
            await crawl(session, START_USER, 1, seen, file)

if __name__ == "__main__":
    asyncio.run(main())
