import asyncio
from playwright.async_api import async_playwright
import pandas as pd

async def scrape_top_40_streamscharts():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        data = []

        # URLS des deux pages (page 1 et page 2)
        urls = [
            "https://streamscharts.com/games?platform=twitch&time=30-days&page=1",
            "https://streamscharts.com/games?platform=twitch&time=30-days&page=2"
        ]

        for url in urls:
            await page.goto(url)
            await page.wait_for_selector("table tbody tr")
            rows = await page.query_selector_all("table tbody tr")

            for row in rows:
                cols = await row.query_selector_all("td")
                try:
                    game_name = await cols[2].inner_text()
                    hours_watched = await cols[4].inner_text()
                    peak_viewers = await cols[5].inner_text()
                    avg_viewers = await cols[6].inner_text()
                    peak_channels = await cols[7].inner_text()
                    avg_channels = await cols[8].inner_text()
                    viewers_per_channel = await cols[9].inner_text()

                    data.append({
                        "Nom du jeu": game_name.strip(),
                        "Heures regardées": hours_watched.strip(),
                        "Spectateurs max": peak_viewers.strip(),
                        "Spectateurs moyens": avg_viewers.strip(),
                        "Peak Channels": peak_channels.strip(),
                        "Avg Channels": avg_channels.strip(),
                        "Viewers/Channel": viewers_per_channel.strip()
                    })
                except Exception as e:
                    print("⚠️ Erreur sur une ligne :", e)

        await browser.close()

        df = pd.DataFrame(data)
        df.to_csv("Most_Watched_Games_and_Categories_on_Twitch_last_30_days.csv", index=False, encoding="utf-8")
        print("✅ Export terminé → TMost_Watched_Games_and_Categories_on_Twitch_last_30_days.csv (40 lignes)")

asyncio.run(scrape_top_40_streamscharts())

