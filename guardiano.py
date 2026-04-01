"""
AGENTE 2 - GUARDIANO (Infrastruttura)
======================================
Responsabilità ESCLUSIVA: preparare l'ambiente browser sicuro, mascherare
l'automazione, bloccare il traffico media/immagini e passare l'oggetto `page`
all'EsploratoreAgent.

FUORI PERIMETRO (NON TOCCARE):
  - Scrolling dei Reel
  - Analisi dei dati (GraphQL / metriche)
  - Qualsiasi interazione (Like, Commento, Repost)
"""

import logging
import re
from pathlib import Path

from playwright.sync_api import sync_playwright, BrowserContext, Page
from playwright_stealth import stealth_sync

from esploratore import EsploratoreAgent

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [GUARDIANO] %(levelname)s – %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("guardiano")

# ---------------------------------------------------------------------------
# Costanti di configurazione
# ---------------------------------------------------------------------------
# Cartella dove Chromium salva i cookie/sessione reale (montata via Docker volume)
USER_DATA_DIR: Path = Path("./chrome_profile")

# URL di partenza
TARGET_URL: str = "https://www.instagram.com/reels/"

# Pattern URL e tipi di risorsa da bloccare categoricamente (Zero-Waste)
_BLOCKED_EXTENSIONS: re.Pattern = re.compile(
    r"\.(mp4|mp3|webm|ogg|jpg|jpeg|png|gif|webp|avif|svg|ico|bmp|tiff?)(\?.*)?$",
    re.IGNORECASE,
)
_BLOCKED_RESOURCE_TYPES: frozenset[str] = frozenset({"image", "media", "font"})

# Risoluzione standard anti-fingerprint
VIEWPORT_WIDTH: int = 1280
VIEWPORT_HEIGHT: int = 800


# ---------------------------------------------------------------------------
# Classe principale
# ---------------------------------------------------------------------------
class GuardianoAgent:
    """
    Avvia il browser in modalità persistente (Ghost Mode), inietta stealth,
    blocca il traffico pesante e cede il controllo all'EsploratoreAgent.
    """

    # ------------------------------------------------------------------
    # Handler intercettazione rete
    # ------------------------------------------------------------------
    @staticmethod
    def _gestisci_route(route) -> None:
        """
        Regola di rete categorica (Zero-Waste):
        - Tipo risorsa image / media / font  →  abort
        - URL che termina con estensione media →  abort
        - Tutto il resto                      →  continue
        """
        resource_type: str = route.request.resource_type
        url: str = route.request.url

        if resource_type in _BLOCKED_RESOURCE_TYPES or _BLOCKED_EXTENSIONS.search(url):
            logger.debug("BLOCCATO [%s] %s", resource_type.upper(), url[:80])
            route.abort()
        else:
            route.continue_()

    # ------------------------------------------------------------------
    # Metodo pubblico principale
    # ------------------------------------------------------------------
    def avvia_sessione(self) -> None:
        """
        Pipeline completa del Guardiano:
          1. Avvio Ghost Mode (launch_persistent_context)
          2. Iniezione playwright-stealth
          3. Attivazione blocco rete media/immagini
          4. Navigazione su Instagram Reels
          5. Passaggio del testimone all'EsploratoreAgent
          6. Pulizia RAM (chiusura context)
        """
        logger.info("Avvio sessione Guardiano...")

        with sync_playwright() as pw:
            # 1. ── Ghost Mode ──────────────────────────────────────────────
            # launch_persistent_context usa il profilo con i cookie reali:
            # nessun login via codice (Zero-Ban Policy).
            USER_DATA_DIR.mkdir(parents=True, exist_ok=True)

            context: BrowserContext = pw.chromium.launch_persistent_context(
                user_data_dir=str(USER_DATA_DIR),
                headless=True,           # headless=True → compatibile con Xvfb/Docker
                args=[
                    "--no-sandbox",
                    "--disable-setuid-sandbox",
                    "--disable-dev-shm-usage",
                    "--disable-blink-features=AutomationControlled",
                    "--disable-infobars",
                    f"--window-size={VIEWPORT_WIDTH},{VIEWPORT_HEIGHT}",
                ],
                viewport={"width": VIEWPORT_WIDTH, "height": VIEWPORT_HEIGHT},
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/124.0.0.0 Safari/537.36"
                ),
                locale="it-IT",
                timezone_id="Europe/Rome",
            )

            try:
                page: Page = context.new_page()

                # 2. ── Stealth ─────────────────────────────────────────────
                # playwright-stealth nasconde le firme tipiche di Playwright
                # (navigator.webdriver, chrome runtime ecc.)
                stealth_sync(page)
                logger.info("Stealth iniettato correttamente.")

                # 3. ── Blocco rete (Zero-Waste) ────────────────────────────
                # "**/*" intercetta ogni singola richiesta della pagina.
                page.route("**/*", self._gestisci_route)
                logger.info("Intercettazione rete attiva: media/immagini bloccati.")

                # 4. ── Navigazione ─────────────────────────────────────────
                logger.info("Navigazione verso %s ...", TARGET_URL)
                page.goto(TARGET_URL, wait_until="domcontentloaded", timeout=60_000)
                logger.info("DOM caricato. Pagina pronta.")

                # 5. ── Passaggio del Testimone ─────────────────────────────
                # Da qui in poi è territorio dell'Esploratore.
                # Il Guardiano non sa (né deve sapere) cosa succede dentro.
                logger.info("Passo la page all'EsploratoreAgent. Il Guardiano attende.")
                EsploratoreAgent().avvia_scansione(page)
                logger.info("EsploratoreAgent ha completato la sessione (12 Reel).")

            finally:
                # 6. ── Pulizia RAM ─────────────────────────────────────────
                # Il finally garantisce la chiusura anche in caso di eccezione.
                logger.info("Chiusura context e rilascio RAM...")
                context.close()
                logger.info("Sessione Guardiano terminata. RAM liberata.")
