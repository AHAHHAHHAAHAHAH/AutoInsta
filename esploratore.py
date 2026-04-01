"""
AGENTE 3 - ESPLORATORE (Analista Dati)
=======================================
Perimetro: intercettazione passiva delle risposte GraphQL di Meta per
           estrarre metadati dei Reel (timestamp, like, commenti) e
           decidere se il Reel è valido.
Dipendenze: InterattoreAgent (Agente 4) — invocato quando un Reel supera i filtri.
NON tocca il browser (apertura/chiusura) — lo fa il Guardiano.
NON esegue mai click di like/repost/commento — lo fa l'Interattore.
"""

import json
import logging
import random
import time
from datetime import datetime, timezone
from typing import Callable, Optional

from playwright.sync_api import Response

from interattore import InterattoreAgent

# ---------------------------------------------------------------------------
# Configurazione logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [ESPLORATORE] %(levelname)s — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Costanti operative (da 00_Architettura_Generale.md / 03_Agente_Esploratore.md)
# ---------------------------------------------------------------------------
MAX_REEL_VALIDI: int = 12          # Limite sessione esatto
ETA_MAX_ORE: int = 15              # Età massima pubblicazione in ore
LIKE_MIN: int = 20                 # Like strettamente > 20
COMMENTI_MIN: int = 5              # Commenti >= 5
SCROLL_SLEEP_MIN: float = 2.0      # Pausa minima dopo scroll negativo (s)
SCROLL_SLEEP_MAX: float = 5.0      # Pausa massima dopo scroll negativo (s)

# Frammenti di URL che identificano le risposte GraphQL contenenti dati Reel
GRAPHQL_URL_FRAGMENTS: tuple[str, ...] = (
    "graphql/query",
    "api/v1/clips/home",
    "api/v1/feed/reels_media",
    "api/graphql",
)


class EsploratoreAgent:
    """
    Analizzatore passivo di Reel Instagram via intercettazione GraphQL.

    Workflow interno:
      1. Registra un listener su `page.on('response')` che filtra solo le
         risposte GraphQL di Meta contenenti dati Reel.
      2. Per ogni risposta intercettata estrae timestamp, like e commenti
         direttamente dal JSON grezzo (mai dall'HTML visivo).
      3. Valida il Reel contro i filtri di qualità.
      4. Se valido → chiama InterattoreAgent().esegui_interazione(page).
      5. Altrimenti → scrolla verso il basso e dorme 2-5 secondi.
      6. Si ferma esattamente a MAX_REEL_VALIDI Reel validi.
    """

    def __init__(self) -> None:
        self._reel_validi: int = 0
        self._stop: bool = False
        # Salviamo la reference al listener per poterlo rimuovere correttamente.
        # Una lambda anonima ha reference diversa ad ogni chiamata, quindi
        # remove_listener non troverebbe mai il listener da rimuovere.
        self._listener_fn: Optional[Callable] = None

    # ------------------------------------------------------------------
    # Metodo pubblico principale
    # ------------------------------------------------------------------

    def avvia_scansione(self, page) -> None:
        """
        Punto di ingresso. Riceve la `page` Playwright già aperta e
        autenticata dal Guardiano sulla sezione Reel di Instagram.

        Args:
            page: oggetto `playwright.sync_api.Page` già pronto.
        """
        logger.info("Scansione avviata — target: %d Reel validi.", MAX_REEL_VALIDI)
        self._reel_validi = 0
        self._stop = False

        # Salva il listener come callable bound (necessario per remove_listener)
        self._listener_fn = lambda response: self._on_response(response, page)
        page.on("response", self._listener_fn)

        # Loop di scroll: continua finché non si raggiunge il limite
        while not self._stop:
            # Attende che eventuali risposte di rete vengano processate dal
            # listener prima di scrollare al successivo contenuto.
            page.wait_for_timeout(800)

            if self._stop:
                break

            self._scorri_al_prossimo(page)

        # Pulizia: rimuove il listener usando lo stesso riferimento con cui è stato aggiunto
        page.remove_listener("response", self._listener_fn)
        self._listener_fn = None
        logger.info(
            "Scansione terminata — Reel validi processati: %d.", self._reel_validi
        )

    # ------------------------------------------------------------------
    # Listener di rete
    # ------------------------------------------------------------------

    def _on_response(self, response: Response, page) -> None:
        """
        Callback invocata da Playwright ad ogni risposta HTTP ricevuta.
        Filtra solo le risposte GraphQL rilevanti ed estrae i dati dei Reel.
        """
        if self._stop:
            return

        if not self._e_risposta_graphql_rilevante(response):
            return

        try:
            body = response.json()
        except Exception:
            # La risposta non è JSON valido oppure è già stata consumata
            return

        # Un payload GraphQL può contenere più Reel: li iteriamo tutti
        reel_items = self._estrai_reel_dal_payload(body)

        for item in reel_items:
            if self._stop:
                break
            self._processa_reel(item, page)

    # ------------------------------------------------------------------
    # Parsing e validazione
    # ------------------------------------------------------------------

    def _e_risposta_graphql_rilevante(self, response: Response) -> bool:
        """Ritorna True solo per le risposte GraphQL di Meta che ci interessano."""
        url = response.url
        if response.status != 200:
            return False
        content_type = response.headers.get("content-type", "")
        if "application/json" not in content_type:
            return False
        return any(fragment in url for fragment in GRAPHQL_URL_FRAGMENTS)

    def _estrai_reel_dal_payload(self, payload: dict) -> list[dict]:
        """
        Naviga la struttura JSON di Meta per estrarre la lista di item Reel.
        Meta cambia spesso la struttura; gestiamo i path più comuni.

        Ritorna una lista (anche vuota) di dict rappresentanti singoli Reel.
        """
        candidates: list[dict] = []

        # Path 1: struttura GraphQL classica con edge/node
        try:
            edges = (
                payload["data"]["xdt_api__v1__clips__home__connection_v2"]["edges"]
            )
            for edge in edges:
                node = edge.get("node", {})
                media = node.get("media", node)
                candidates.append(media)
            return candidates
        except (KeyError, TypeError):
            pass

        # Path 2: feed reels_media (array diretto)
        try:
            items = payload["reels_media"]
            for reel_obj in items:
                for item in reel_obj.get("items", []):
                    candidates.append(item)
            return candidates
        except (KeyError, TypeError):
            pass

        # Path 3: clips/home con items diretto
        try:
            for item in payload["items"]:
                candidates.append(item)
            return candidates
        except (KeyError, TypeError):
            pass

        # Path 4: struttura data.xdt_api__v1__feed__reels_media
        try:
            for reel_obj in payload["data"]["xdt_api__v1__feed__reels_media"]:
                for item in reel_obj.get("items", []):
                    candidates.append(item)
            return candidates
        except (KeyError, TypeError):
            pass

        return candidates

    def _estrai_metadati(self, item: dict) -> Optional[tuple[datetime, int, int]]:
        """
        Estrae (timestamp_pubblicazione, numero_like, numero_commenti) da un
        singolo item Reel grezzo.

        Ritorna None se i campi essenziali non sono presenti.
        """
        # --- Timestamp ---
        # Meta può usare `taken_at` (Unix epoch int) oppure `device_timestamp`
        ts_raw = item.get("taken_at") or item.get("device_timestamp")
        if ts_raw is None:
            return None
        try:
            pubblicato_il = datetime.fromtimestamp(int(ts_raw), tz=timezone.utc)
        except (ValueError, OSError):
            return None

        # --- Like ---
        # `like_count` è il campo canonico nel JSON grezzo
        like_count: Optional[int] = item.get("like_count")
        if like_count is None:
            # Alcuni endpoint nascondono il conteggio in un oggetto nidificato
            facets = item.get("facepile_top_likers_info", {})
            like_count = facets.get("like_count")
        if like_count is None:
            return None
        try:
            like_count = int(like_count)
        except (ValueError, TypeError):
            return None

        # --- Commenti ---
        commenti: Optional[int] = item.get("comment_count")
        if commenti is None:
            return None
        try:
            commenti = int(commenti)
        except (ValueError, TypeError):
            return None

        return pubblicato_il, like_count, commenti

    def _valida_reel(
        self, pubblicato_il: datetime, like: int, commenti: int
    ) -> bool:
        """
        Applica i tre filtri di qualità definiti nel contratto master.

        Returns:
            True se il Reel soddisfa TUTTI i requisiti, False altrimenti.
        """
        ora_utc = datetime.now(tz=timezone.utc)
        eta_ore = (ora_utc - pubblicato_il).total_seconds() / 3600

        if eta_ore > ETA_MAX_ORE:
            logger.debug(
                "Reel scartato — età %.1f h (max %d h).", eta_ore, ETA_MAX_ORE
            )
            return False

        if like <= LIKE_MIN:
            logger.debug(
                "Reel scartato — like %d (serve > %d).", like, LIKE_MIN
            )
            return False

        if commenti < COMMENTI_MIN:
            logger.debug(
                "Reel scartato — commenti %d (servono >= %d).", commenti, COMMENTI_MIN
            )
            return False

        return True

    # ------------------------------------------------------------------
    # Logica di decisione per singolo Reel
    # ------------------------------------------------------------------

    def _processa_reel(self, item: dict, page) -> None:
        """
        Per un singolo item grezzo: estrae, valida e dispatcha.
        Non scrolla qui: lo scroll è responsabilità del loop principale
        che gestisce i tempi di attesa tra Reel.
        """
        metadati = self._estrai_metadati(item)
        if metadati is None:
            logger.debug("Item ignorato — metadati incompleti o struttura non riconosciuta.")
            return

        pubblicato_il, like, commenti = metadati

        ora_utc = datetime.now(tz=timezone.utc)
        eta_ore = (ora_utc - pubblicato_il).total_seconds() / 3600

        logger.info(
            "Reel analizzato — età: %.1f h | like: %d | commenti: %d",
            eta_ore, like, commenti,
        )

        if self._valida_reel(pubblicato_il, like, commenti):
            logger.info(
                "✅ Reel VALIDO — passo all'Interattore (validi fin ora: %d).",
                self._reel_validi,
            )
            try:
                InterattoreAgent().esegui_interazione(page)  # sync, no await
                self._reel_validi += 1
                logger.info("Interazione completata. Reel validi: %d/%d.", self._reel_validi, MAX_REEL_VALIDI)
            except Exception as exc:
                # Se l'Interattore fallisce (Reel non interagibile, popup, ecc.)
                # logghiamo e NON incrementiamo il contatore: il Reel non vale.
                logger.warning("⚠️ Interazione fallita su questo Reel: %s — continuo.", exc)

            if self._reel_validi >= MAX_REEL_VALIDI:
                logger.info(
                    "🏁 Raggiunto il limite di %d Reel — stop scansione.",
                    MAX_REEL_VALIDI,
                )
                self._stop = True
        else:
            logger.info("❌ Reel NON valido — scroll al prossimo.")
            self._scorri_al_prossimo(page)

    # ------------------------------------------------------------------
    # Scroll
    # ------------------------------------------------------------------

    def _scorri_al_prossimo(self, page) -> None:
        """
        Simula uno scroll umano verso il basso per caricare il Reel successivo.
        Usa Page Down per un movimento naturale, seguito da una pausa random.
        """
        if self._stop:
            return
        page.keyboard.press("PageDown")
        pausa = random.uniform(SCROLL_SLEEP_MIN, SCROLL_SLEEP_MAX)
        logger.debug("Scroll eseguito — pausa %.2f s.", pausa)
        time.sleep(pausa)
