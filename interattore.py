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


# ---------------------------------------------------------------------------
# Helper di latenza umana — sincrona, zero asyncio
# ---------------------------------------------------------------------------

def _pausa(min_s: float, max_s: float) -> None:
    """Attende un intervallo casuale [min_s, max_s] secondi per simulare un umano."""
    attesa = random.uniform(min_s, max_s)
    logger.debug("[Interattore] Pausa umana: %.2fs", attesa)
    time.sleep(attesa)


# ---------------------------------------------------------------------------
# Classe principale
# ---------------------------------------------------------------------------

class InterattoreAgent:
    """
    Braccio operativo del sistema AutoInsta.

    Riceve una `page` Playwright (sync) già posizionata su un Reel valido
    e ne esegue l'intera sequenza di interazione umana:
        1. Like al Reel
        2. Repost
        3. Commento testuale
        4. Like ai commenti altrui (max 7)
        5. Chiusura del pannello commenti

    NON esegue scroll, validazione di rete o qualsiasi altro compito
    che appartiene agli altri Agenti.
    """

    # Testo del commento — immutabile per contratto architetturale
    _TESTO_COMMENTO: str = "u are so beautiful 😍❤️"

    # Limiti Like ai commenti
    _MAX_LIKE_COMMENTI: int = 7

    # ---------------------------------------------------------------------------
    # Entry point pubblico
    # ---------------------------------------------------------------------------

    def esegui_interazione(self, page) -> None:
        """
        Esegue l'intera sequenza di interazione umana sul Reel corrente.

        Args:
            page: Oggetto `playwright.sync_api.Page` già navigato sul Reel valido.

        Returns:
            None. Al termine restituisce il controllo all'Esploratore.

        Raises:
            Exception: Propaga qualsiasi errore Playwright affinché l'Esploratore
                       possa gestirlo (es. saltare il Reel e scrollare).
        """
        logger.info("[Interattore] --- Inizio sequenza interazione ---")

        self._like_reel(page)
        self._repost_reel(page)
        self._commenta_reel(page)
        self._like_commenti(page)
        self._chiudi_pannello_commenti(page)

        logger.info("[Interattore] --- Sequenza interazione completata ---")

    # ---------------------------------------------------------------------------
    # Passo 1: Like al Reel
    # ---------------------------------------------------------------------------

    def _like_reel(self, page) -> None:
        """
        Individua il tasto 'Mi piace' del video tramite ARIA e lo clicca.
        Usa esclusivamente locatori di accessibilità; zero CSS hardcoded.
        """
        logger.info("[Interattore] Step 1: Like al Reel")

        # Instagram espone il bottone Like del Reel con aria-label "Mi piace"
        # o la variante inglese "Like". Proviamo entrambi in sequenza.
        bottone_like = page.get_by_role("button", name="Mi piace").first
        if not bottone_like.is_visible():
            bottone_like = page.get_by_role("button", name="Like").first

        bottone_like.click()
        logger.debug("[Interattore] Like al Reel eseguito.")

        _pausa(1.0, 3.0)

    # ---------------------------------------------------------------------------
    # Passo 2: Repost
    # ---------------------------------------------------------------------------

    def _repost_reel(self, page) -> None:
        """
        Apre il menu Condividi tramite ARIA e seleziona l'opzione di Repost.
        """
        logger.info("[Interattore] Step 2: Repost")

        # Bottone 'Condividi' / 'Share'
        bottone_condividi = page.get_by_role("button", name="Condividi").first
        if not bottone_condividi.is_visible():
            bottone_condividi = page.get_by_role("button", name="Share").first

        bottone_condividi.click()
        logger.debug("[Interattore] Menu condividi aperto.")

        _pausa(1.0, 2.0)

        # Nel menu popup, cerca l'opzione Repost (ARIA role=menuitem o button)
        opzione_repost = page.get_by_role("menuitem", name="Repost").first
        if not opzione_repost.is_visible():
            opzione_repost = page.get_by_role("button", name="Repost").first
        if not opzione_repost.is_visible():
            opzione_repost = page.get_by_role(
                "menuitem", name="Aggiungi a un tuo post"
            ).first

        opzione_repost.click()
        logger.debug("[Interattore] Repost eseguito.")

        _pausa(2.0, 4.0)

    # ---------------------------------------------------------------------------
    # Passo 3: Commento
    # ---------------------------------------------------------------------------

    def _commenta_reel(self, page) -> None:
        """
        Apre il pannello commenti, digita il testo carattere per carattere
        simulando la velocità umana (delay 50-150 ms/car), e invia con Invio.
        """
        logger.info("[Interattore] Step 3: Commento")

        # Apri il pannello commenti
        bottone_commenta = page.get_by_role("button", name="Commenta").first
        if not bottone_commenta.is_visible():
            bottone_commenta = page.get_by_role("button", name="Comment").first

        bottone_commenta.click()
        logger.debug("[Interattore] Pannello commenti aperto.")

        _pausa(1.0, 2.0)

        # Individua la textarea del commento tramite placeholder/label ARIA
        box_commento = page.get_by_role("textbox", name="Aggiungi un commento…").first
        if not box_commento.is_visible():
            box_commento = page.get_by_role("textbox", name="Add a comment…").first

        box_commento.click()
        _pausa(0.3, 0.8)

        # Digitazione umana: delay casuale tra 50 e 150 ms per ogni carattere
        delay_ms = random.randint(50, 150)
        page.keyboard.type(self._TESTO_COMMENTO, delay=delay_ms)
        logger.debug(
            "[Interattore] Testo digitato con delay=%dms/car: '%s'",
            delay_ms, self._TESTO_COMMENTO,
        )

        _pausa(0.5, 1.2)

        # Invio
        page.keyboard.press("Enter")
        logger.debug("[Interattore] Commento inviato.")

        _pausa(2.0, 4.0)

    # ---------------------------------------------------------------------------
    # Passo 4: Like ai commenti altrui (max 7)
    # ---------------------------------------------------------------------------

    def _like_commenti(self, page) -> None:
        """
        Identifica i pulsanti 'Mi piace' sui commenti altrui già visibili
        nel pannello commenti e ne clicca fino a un massimo di 7,
        attendendo una pausa umana tra ogni like.
        """
        logger.info("[Interattore] Step 4: Like ai commenti (max 7)")

        pulsanti = page.get_by_role("button", name="Mi piace")
        if pulsanti.count() == 0:
            pulsanti = page.get_by_role("button", name="Like")

        contatore = 0
        totale = pulsanti.count()
        logger.debug("[Interattore] Trovati %d pulsanti Like nei commenti.", totale)

        for i in range(min(totale, self._MAX_LIKE_COMMENTI)):
            try:
                btn = pulsanti.nth(i)
                btn.scroll_into_view_if_needed()
                btn.click()
                contatore += 1
                logger.debug(
                    "[Interattore] Like commento %d/%d",
                    contatore, self._MAX_LIKE_COMMENTI,
                )
            except Exception as e:
                logger.warning("[Interattore] Like commento %d fallito: %s", i + 1, e)

            _pausa(1.5, 4.0)

        logger.info("[Interattore] Like dati a %d commenti.", contatore)

    # ---------------------------------------------------------------------------
    # Passo 5: Chiusura pannello commenti
    # ---------------------------------------------------------------------------

    def _chiudi_pannello_commenti(self, page) -> None:
        """
        Chiude il pannello dei commenti tramite il tasto ARIA 'Chiudi'
        e attende una breve pausa prima di restituire il controllo.
        """
        logger.info("[Interattore] Step 5: Chiusura pannello commenti")

        bottone_chiudi = page.get_by_role("button", name="Chiudi").first
        if not bottone_chiudi.is_visible():
            bottone_chiudi = page.get_by_role("button", name="Close").first

        bottone_chiudi.click()
        logger.debug("[Interattore] Pannello commenti chiuso.")

        _pausa(1.0, 2.0)

        logger.info("[Interattore] Controllo restituito all'Esploratore.")
