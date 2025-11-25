import asyncio
from playwright.async_api import async_playwright
import pandas as pd

async def scrape_languages():
    url = "https://streamscharts.com/languages"
    data = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)  # True = sans fenêtre
        page = await browser.new_page()
        await page.goto(url)
        await page.wait_for_selector("div.grid.grid-cols-5")

        platforms = await page.query_selector_all("div.grid.grid-cols-5 > div")

        for platform in platforms:
            # Nom de la plateforme (Twitch, Kick, ...)
            platform_name = await platform.query_selector("div.border-b .font-bold")
            platform_name_text = await platform_name.inner_text() if platform_name else "Unknown"

            # Heures regardées
            hours_elem = await platform.query_selector("div.text-right .font-bold.text-sm")
            hours_text = await hours_elem.inner_text() if hours_elem else "N/A"

            # Langues
            language_rows = await platform.query_selector_all("div.h-10")

            for row in language_rows:
                language_elem = await row.query_selector("div.font-bold")
                percent_elem = await row.query_selector("div.ml-auto")
                if language_elem and percent_elem:
                    language = await language_elem.inner_text()
                    percent = await percent_elem.inner_text()

                    data.append({
                        "Plateforme": platform_name_text.strip(),
                        "Heures Regardées": hours_text.strip(),
                        "Langue": language.strip(),
                        "Pourcentage": percent.strip()
                    })

        await browser.close()

    # Exporter en CSV
    df = pd.DataFrame(data)
    df.to_csv("Most_Popular_Streaming_Platforms_Languages.csv", index=False, encoding='utf-8')
    print(df)

asyncio.run(scrape_languages())
