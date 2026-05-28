import asyncio
import json
from playwright.async_api import async_playwright
from app.config import CDP_URL, TARGET_URL_KEYWORD, UPDATE_INTERVAL_SECONDS

TABLE_SELECTORS = [
    "table tbody tr",
    ".genTbl tbody tr",
    "tbody tr",
]

async def find_investing_page(context):
    for current_page in context.pages:
        try:
            url = current_page.url or ""
            if TARGET_URL_KEYWORD in url and "portfolio" in url:
                return current_page
        except Exception:
            pass
    return None

async def extract_quotes(page):
    await page.wait_for_load_state("domcontentloaded")
    await page.wait_for_timeout(3000)

    rows_locator = page.locator("table tbody tr")
    row_count = await rows_locator.count()

    print(f"[SCRAPER] seletor usado: table tbody tr")
    print(f"[SCRAPER] total de linhas encontradas: {row_count}")

    data = []

    for i in range(row_count):
        row = rows_locator.nth(i)
        cols = row.locator("td")
        col_count = await cols.count()

        if col_count == 0:
            continue

        raw_texts = []
        for c in range(col_count):
            txt = (await cols.nth(c).inner_text()).strip()
            raw_texts.append(txt)

        print(f"[SCRAPER] linha {i}: {raw_texts}")

        texts = [t for t in raw_texts if t]
        if len(texts) < 2:
            continue

        ativo = texts[0]
        ultimo = texts[-1]

        variacao = ""
        hora = ""

        for t in texts:
            if "%" in t:
                variacao = t
            elif ":" in t:
                hora = t

        if not ativo or not ultimo:
            continue

        data.append({
            "ativo": ativo,
            "ultimo": ultimo,
            "variacao": variacao,
            "hora": hora
        })

    print(f"[SCRAPER] total de ativos extraídos: {len(data)}")
    return data

async def watch_quotes(manager, state):
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp(CDP_URL)
        context = browser.contexts[0]

        page = await find_investing_page(context)
        if page is None:
            raise RuntimeError("Nenhuma aba autenticada do Investing Portfolio foi encontrada.")

        print(f"[SCRAPER] aba encontrada: {page.url}")

        last_payload = ""

        while True:
            try:
                quotes = await extract_quotes(page)
                payload_obj = {"type": "quotes", "items": quotes}
                payload = json.dumps(payload_obj, ensure_ascii=False)

                if payload != last_payload:
                    last_payload = payload
                    state["latest"] = payload
                    await manager.broadcast(payload)
                    print("[SCRAPER] broadcast enviado")

            except Exception as e:
                error_payload = json.dumps(
                    {"type": "error", "message": str(e)},
                    ensure_ascii=False
                )
                await manager.broadcast(error_payload)
                print(f"[SCRAPER] erro geral: {e}")

            await asyncio.sleep(UPDATE_INTERVAL_SECONDS)