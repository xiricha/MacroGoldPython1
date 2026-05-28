import asyncio
import json
from datetime import datetime
from playwright.async_api import async_playwright
from winotify import Notification, audio

from app.config import (
    CDP_URL,
    TARGET_URL_KEYWORD,
    TARGET_URL_SECONDARY,
    UPDATE_INTERVAL_SECONDS,
    PRIORITY_MACRO,
)
from app.collector.normalizer import normalize_quote
from app.analytics.engine import build_macro_snapshot
from app.storage.repository import save_quotes_batch, save_snapshot, save_alerts


def send_score_notification(score, old_score=None):
    title = "Score alterado"

    if old_score is None:
        msg = f"Novo score: {score}"
    else:
        direction = "subiu" if score > old_score else "caiu" if score < old_score else "mudou"
        msg = f"Score {direction}: {old_score} -> {score}"

    toast = Notification(
        app_id="Investing Scraper",
        title=title,
        msg=msg,
        duration="short",
    )
    toast.set_audio(audio.Default, loop=False)
    toast.show()


async def find_investing_page(context):
    for current_page in context.pages:
        try:
            url = current_page.url or ""
            if TARGET_URL_KEYWORD in url and TARGET_URL_SECONDARY in url:
                return current_page
        except Exception:
            pass
    return None


async def get_table_column_indexes(page):
    headers = page.locator("table thead tr th")
    count = await headers.count()

    index_map = {
        "nome": None,
        "ultimo": None,
        "var": None,
        "hora": None,
    }

    for i in range(count):
        txt = (await headers.nth(i).inner_text()).strip().lower()

        if "nome" in txt and index_map["nome"] is None:
            index_map["nome"] = i
        elif "último" in txt or "ultimo" in txt:
            index_map["ultimo"] = i
        elif "var" in txt:
            index_map["var"] = i
        elif "hora" in txt:
            index_map["hora"] = i

    print(f"[SCRAPER] índices do cabeçalho: {index_map}")
    return index_map


async def extract_quotes(page):
    await page.wait_for_load_state("domcontentloaded")
    await page.wait_for_timeout(1500)

    col = await get_table_column_indexes(page)
    if None in (col["nome"], col["ultimo"], col["var"], col["hora"]):
        raise RuntimeError(f"Não foi possível localizar todas as colunas necessárias: {col}")

    rows_locator = page.locator("table tbody tr")
    row_count = await rows_locator.count()
    data = []

    for i in range(row_count):
        row = rows_locator.nth(i)
        cols = row.locator("td")
        col_count = await cols.count()

        if col_count <= max(col["nome"], col["ultimo"], col["var"], col["hora"]):
            continue

        display_name = (await cols.nth(col["nome"]).inner_text()).strip()
        price_text = (await cols.nth(col["ultimo"]).inner_text()).strip()
        change_text = (await cols.nth(col["var"]).inner_text()).strip()
        time_text = (await cols.nth(col["hora"]).inner_text()).strip()

        if not display_name or not price_text:
            continue

        quote = normalize_quote(display_name, price_text, change_text, time_text)

        if quote["symbol"] in PRIORITY_MACRO:
            print(
                f"[SCRAPER] OK | ativo={display_name} | ultimo={price_text} | "
                f"var={change_text} | hora={time_text}"
            )
            data.append(quote)

    return data


async def connect_context_and_page(playwright):
    browser = await playwright.chromium.connect_over_cdp(CDP_URL)
    if not browser.contexts:
        raise RuntimeError("Nenhum contexto disponível no navegador conectado por CDP.")

    context = browser.contexts[0]
    page = await find_investing_page(context)

    if page is None:
        raise RuntimeError("Nenhuma aba autenticada do Investing Portfolio foi encontrada.")

    print(f"[SCRAPER] aba conectada: {page.url}")
    return browser, context, page


async def watch_quotes(manager, state, repository):
    async with async_playwright() as p:
        browser = None
        context = None
        page = None

        while True:
            try:
                if page is None:
                    print("[SCRAPER] conectando ao navegador...")
                    browser, context, page = await connect_context_and_page(p)

                if page.is_closed():
                    print("[SCRAPER] página fechada, reconectando...")
                    page = None
                    await asyncio.sleep(1)
                    continue

                quotes = await extract_quotes(page)
                now_iso = datetime.now().isoformat()

                print(f"[SCRAPER] ciclo em {now_iso} | ativos: {len(quotes)}")

                state["latest_quotes"] = quotes
                save_quotes_batch(repository, quotes, now_iso)

                snapshot = build_macro_snapshot(quotes, state["history"])
                snapshot["updated_at"] = now_iso
                state["latest_snapshot"] = snapshot

                new_score = snapshot.get("score")
                last_score = state.get("last_notified_score")

                if new_score is not None and new_score != last_score:
                    send_score_notification(new_score, last_score)
                    state["last_notified_score"] = new_score
                    print(f"[NOTIFY] score alterado: {last_score} -> {new_score}")

                save_snapshot(repository, snapshot)
                save_alerts(repository, snapshot.get("alerts", []), now_iso)

                payload = json.dumps(
                    {
                        "type": "macro_snapshot",
                        "quotes": quotes,
                        "snapshot": snapshot
                    },
                    ensure_ascii=False
                )

                await manager.broadcast_json(payload)
                print("[WS] snapshot enviado")

            except Exception as e:
                print(f"[SCRAPER] erro no loop: {repr(e)}")
                page = None
                context = None
                browser = None

                error_payload = json.dumps(
                    {"type": "error", "message": str(e)},
                    ensure_ascii=False
                )
                await manager.broadcast_json(error_payload)

                await asyncio.sleep(1)

            await asyncio.sleep(UPDATE_INTERVAL_SECONDS)