"""
AGENTE 4 - INTERATTORE (Braccio Operativo)
===========================================
Responsabilità: Eseguire materialmente le azioni umane su un Reel di Instagram
già validato dall'Esploratore (Agente 3).

PERIMETRO RIGIDO:
- Questo file non contiene logica di scroll, validazione, rete o timing ciclico.
- Usa ESCLUSIVAMENTE locatori di accessibilità ARIA (get_by_role, get_by_label, ecc.).
- Nessuna classe CSS hardcoded.
- Ogni singola interazione è separata da una latenza umana randomizzata.
- Usa ESCLUSIVAMENTE la Sync API di Playwright (coerente con sync_playwright del Guardiano).
"""

import random
import time
import logging

logger = logging.getLogger(__name__)

def _pausa(min_s: float, max_s: float) -> None:
    time.sleep(random.uniform(min_s, max_s))

class InterattoreAgent:
    _TESTO_COMMENTO: str = "u are so beautiful 😍❤️"
    _MAX_LIKE_COMMENTI: int = 7

    def esegui_interazione(self, page) -> None:
        logger.info("[Interattore] Inizio interazione...")
        # Clicca sul centro dello schermo per attivare/fermare il video
        page.mouse.click(640, 400) 
        _pausa(0.5, 1.0)
        
        self._like_reel(page)
        self._repost_reel(page)
        self._commenta_reel(page)
        self._like_commenti(page)
        self._chiudi_pannello_commenti(page)

    def _like_reel(self, page) -> None:
        try:
            # CORREZIONE: Usa un selettore universale per aria-label
            bottone = page.locator("[aria-label='Mi piace'], [aria-label='Like']").first
            bottone.wait_for(state="visible", timeout=3000)
            bottone.click()
            logger.info("Like al Reel eseguito.")
        except Exception:
            logger.warning("Impossibile mettere like (già messo o non trovato).")
        _pausa(1.5, 3.0)

    def _repost_reel(self, page) -> None:
        try:
            condividi = page.locator("[aria-label='Condividi'], [aria-label='Share']").first
            condividi.wait_for(state="visible", timeout=3000)
            condividi.click()
            _pausa(1.5, 2.5)
            
            # Instagram ha diversi testi per il repost
            repost = page.locator("text='Repost', text='Aggiungi a un tuo post', text='Add to story'").first
            repost.wait_for(state="visible", timeout=3000)
            repost.click()
            logger.info("Repost eseguito.")
        except Exception as e:
            logger.warning("Impossibile fare repost.")
        _pausa(2.0, 4.0)

    def _commenta_reel(self, page) -> None:
        try:
            commenta = page.locator("[aria-label='Commenta'], [aria-label='Comment']").first
            commenta.wait_for(state="visible", timeout=3000)
            commenta.click()
            _pausa(1.5, 2.5)

            # Il box testo è una textarea
            box = page.locator("textarea").first
            box.wait_for(state="visible", timeout=3000)
            box.click()
            _pausa(0.5, 1.0)
            
            page.keyboard.type(self._TESTO_COMMENTO, delay=random.randint(50, 150))
            _pausa(0.5, 1.0)
            page.keyboard.press("Enter")
            logger.info("Commento inserito.")
        except Exception:
            logger.warning("Impossibile commentare.")
        _pausa(2.0, 3.5)

    def _like_commenti(self, page) -> None:
        try:
            cuori = page.locator("[aria-label='Mi piace'], [aria-label='Like']")
            totale = min(cuori.count(), self._MAX_LIKE_COMMENTI)
            
            # Partiamo da 1 perché l'indice 0 di solito è il Like del Reel principale
            for i in range(1, totale + 1):
                btn = cuori.nth(i)
                if btn.is_visible():
                    btn.click()
                    _pausa(1.5, 3.0)
            logger.info("Like aggiunti a %d commenti.", totale)
        except Exception:
            logger.warning("Errore nei like ai commenti.")

    def _chiudi_pannello_commenti(self, page) -> None:
        try:
            chiudi = page.locator("[aria-label='Chiudi'], [aria-label='Close']").first
            chiudi.click()
        except Exception:
            # Fallback sicuro: premi Esc
            page.keyboard.press("Escape")
        _pausa(1.0, 2.0)