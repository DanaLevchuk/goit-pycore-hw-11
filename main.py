import aiohttp
import asyncio
import sys
from datetime import datetime, timedelta
from aiofile import AIOFile
from aiopath import AsyncPath

API_URL = "https://api.privatbank.ua/p24api/exchange_rates?date={date}&json"


async def fetch_rate(session, date, currencies):
    url = API_URL.format(date=date.strftime("%d.%m.%Y"))
    try:
        async with session.get(url) as response:
            if response.status != 200:
                print(f"Error: {response.status} for {url}")
                return None
            data = await response.json()
            rates = {}
            for c in currencies:
                for r in data.get("exchangeRate", []):
                    if r.get("currency") == c:
                        rates[c] = {
                            "sale": r.get("saleRate"),
                            "purchase": r.get("purchaseRate")
                        }
            return {date.strftime("%d.%m.%Y"): rates}
    except Exception as e:
        print(f"Network error: {e}")
        return None


async def log_exchange(command):
    log_path = AsyncPath("logs.txt")
    async with AIOFile(log_path, "a") as afp:
        await afp.write(f"{datetime.now()} - команда: {command}\n")


async def main():
    # отримуємо кількість днів з аргументу
    try:
        days = int(sys.argv[1])
        if days > 10:
            print("Максимум 10 днів")
            return
    except (IndexError, ValueError):
        print("Використання: python main.py <кількість_днів> [валюти...]")
        return

    # валюти (за замовчуванням EUR, USD)
    currencies = ["EUR", "USD"]
    if len(sys.argv) > 2:
        currencies = sys.argv[2:]

    await log_exchange(f"exchange {days} {' '.join(currencies)}")

    async with aiohttp.ClientSession() as session:
        tasks = []
        for i in range(days):
            date = datetime.now() - timedelta(days=i)
            tasks.append(fetch_rate(session, date, currencies))
        results = await asyncio.gather(*tasks)

    results = [r for r in results if r]
    print(results)


if __name__ == "__main__":
    asyncio.run(main())
