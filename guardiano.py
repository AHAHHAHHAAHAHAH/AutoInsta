import logging
import re
from pathlib import Path
from playwright.sync_api import sync_playwright
from playwright_stealth import stealth_sync
from esploratore import EsploratoreAgent

logging.basicConfig(level=logging.INFO, format="%(asctime)s [GUARDIANO] %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger("guardiano")

TARGET_URL: str = "https://www.instagram.com/reels/"
_BLOCKED_EXTENSIONS: re.Pattern = re.compile(r"\.(mp4|mp3|webm|ogg|jpg|jpeg|png|gif|webp|avif|svg|ico|bmp|tiff?)(\?.*)?$", re.IGNORECASE)
_BLOCKED_RESOURCE_TYPES: frozenset[str] = frozenset({"image", "media", "font"})
VIEWPORT_WIDTH: int = 1280
VIEWPORT_HEIGHT: int = 800

class GuardianoAgent:
    @staticmethod
    def _gestisci_route(route) -> None:
        if route.request.resource_type in _BLOCKED_RESOURCE_TYPES or _BLOCKED_EXTENSIONS.search(route.request.url):
            route.abort()
        else:
            route.continue_()

    def avvia_sessione(self) -> None:
        logger.info("Avvio sessione Guardiano...")
        with sync_playwright() as pw:
            # Avvio pulito
            browser = pw.chromium.launch(
                headless=False, # Manteniamo False per ora per sicurezza
                args=["--no-sandbox", "--disable-setuid-sandbox", "--disable-blink-features=AutomationControlled"]
            )

            # Carica l'identità universale
            state_file = "state.json" if Path("state.json").exists() else None
            
            context = browser.new_context(
                storage_state=state_file,
                viewport={"width": VIEWPORT_WIDTH, "height": VIEWPORT_HEIGHT},
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
                locale="it-IT",
                timezone_id="Europe/Rome",
            )

            try:
                page = context.new_page()
                stealth_sync(page)
                page.route("**/*", self._gestisci_route)
                
                logger.info("Navigazione verso %s", TARGET_URL)
                page.goto(TARGET_URL, wait_until="domcontentloaded", timeout=60_000)
                page.wait_for_timeout(3000)
                
                # 🛡️ DISTRUTTORE DI POPUP COOKIE
                try:
                    btn_cookie = page.locator("button:has-text('Consenti tutti i cookie')").first
                    if btn_cookie.is_visible():
                        btn_cookie.click()
                        logger.info("🍪 Popup Cookie distrutto!")
                        page.wait_for_timeout(1000)
                except Exception:
                    pass
                
                EsploratoreAgent().avvia_scansione(page)
            finally:
                context.close()
                browser.close()