import logging
import random
from interattore import InterattoreAgent

logging.basicConfig(level=logging.INFO, format="%(asctime)s [ESPLORATORE] %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger(__name__)

MAX_REEL_VALIDI = 12

class EsploratoreAgent:
    def __init__(self):
        self._reel_validi = 0

    def avvia_scansione(self, page):
        logger.info("🔥 SCANSIONE SBLOCCATA. Nessuna pietà per i giorni.")
        
        logger.info("[NAVIGAZIONE] Forzo il focus (640, 400)...")
        try:
            page.mouse.click(640, 400)
        except: pass
        page.wait_for_timeout(2000)

        while self._reel_validi < MAX_REEL_VALIDI:
            logger.info("--------------------------------------------------")
            page.wait_for_timeout(3000)

            # 1. Apri i commenti
            logger.info("[SISTEMA] Cerco l'icona Commenti...")
            try:
                btn_commento = page.locator("svg[aria-label='Commenta'], svg[aria-label='Comment']").first
                btn_commento.click(timeout=3000)
                page.wait_for_timeout(2500)
            except Exception as e:
                logger.warning(f"[SISTEMA] Impossibile aprire i commenti. Scrollo oltre. {e}")
                self._scorri_al_prossimo(page)
                continue

            # 2. Leggi la data
            logger.info("[SISTEMA] Cerco il tag <time>...")
            try:
                tempo_elemento = page.locator("time").first
                tempo_testo = tempo_elemento.text_content(timeout=3000).lower()
                logger.info(f"[LETTURA] Data trovata: '{tempo_testo}'")

                if not tempo_testo.strip():
                    raise ValueError("Stringa tempo vuota")

                # REGOLE CAMBIATE: Scarta solo SETTIMANE (sett, w) e ANNI (y). 
                is_vecchio = any(x in tempo_testo for x in ["sett", "w", "y"])
                
                # Accetta ORE (h), MINUTI (min), SECONDI (s) e GIORNI (g, d)!!
                is_nuovo = any(x in tempo_testo for x in ["h", "min", "ora", "ore", "s", "g", "d", "istante"])

                if is_vecchio:
                    logger.info(f"[DECISIONE] ❌ Troppo vecchio (Settimane). Scarto.")
                    self._chiudi_modali_e_scrolla(page)
                elif is_nuovo:
                    logger.info(f"[DECISIONE] ✅ ACCETTATO! AVVIO ATTACCO SUI TASTI VERTICALI!")
                    InterattoreAgent().esegui_interazione(page)
                    self._reel_validi += 1
                    logger.info(f"[STATISTICA] 🏆 Completata {self._reel_validi}/{MAX_REEL_VALIDI}.")
                    self._chiudi_modali_e_scrolla(page)
                else:
                    logger.info(f"[DECISIONE] ❓ Data non decifrata ('{tempo_testo}'). Salto.")
                    self._chiudi_modali_e_scrolla(page)

            except Exception as e:
                logger.warning(f"[SISTEMA] Lettura data fallita (Instagram lagga o struttura cambiata). Scrollo.")
                self._chiudi_modali_e_scrolla(page)

        logger.info("🏁 MISSIONE COMPIUTA.")

    def _chiudi_modali_e_scrolla(self, page):
        logger.info("[PULIZIA] Chiudo pannelli...")
        for _ in range(2):
            page.keyboard.press("Escape")
            page.wait_for_timeout(1000)
        self._scorri_al_prossimo(page)

    def _scorri_al_prossimo(self, page):
        try:
            page.mouse.click(640, 400)
        except: pass
        logger.info("[NAVIGAZIONE] Scendo giù...")
        page.keyboard.press("ArrowDown")
        page.wait_for_timeout(random.randint(3000, 5000))