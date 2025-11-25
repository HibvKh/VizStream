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
            "https://streamscharts.com/top-live-channels?platform=twitch&page=1",
            "https://streamscharts.com/top-live-channels?platform=twitch&page=2"
        ]

        for url in urls:
            await page.goto(url)
            await page.wait_for_selector("table tbody tr")
            rows = await page.query_selector_all("table tbody tr")

            for row in rows:
                cols = await row.query_selector_all("td")
                try:
                    Channel_name = await cols[2].inner_text()
                    Live_viewers = await cols[10].inner_text()
                    Followers = await cols[11].inner_text()
                    

                    data.append({
                        "Nom du chaine": Channel_name.strip(),
                        "Téléspectateurs en direct": Live_viewers.strip(),
                        "Abonnées": Followers.strip(),
                        
                    })
                except Exception as e:
                    print("⚠️ Erreur sur une ligne :", e)

        await browser.close()

        df = pd.DataFrame(data)
        df.to_csv("Top_Live_Twitch_Streams_Right_Nowcsv", index=False, encoding="utf-8")
        print("✅ Export terminé → Top_Live_Twitch_Streams_Right_Now.csv (40 lignes)")

asyncio.run(scrape_top_40_streamscharts())

