import logging
import random
from datetime import datetime, timezone
from typing import Optional, Callable
from playwright.sync_api import Response
from interattore import InterattoreAgent

logging.basicConfig(level=logging.INFO, format="%(asctime)s [ESPLORATORE] %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger(__name__)

MAX_REEL_VALIDI: int = 12
ETA_MAX_ORE: int = 15
LIKE_MIN: int = 20
COMMENTI_MIN: int = 5
# Aggiunte altre varianti di URL che usa Meta
GRAPHQL_URL_FRAGMENTS = ("graphql/query", "api/v1/clips/home", "api/v1/feed/reels_media", "api/graphql", "clips/home")

class EsploratoreAgent:
    def __init__(self) -> None:
        self._reel_validi: int = 0
        self._stop: bool = False
        self._reel_a_schermo_valido: bool = False
        self._listener_fn: Optional[Callable] = None

    def avvia_scansione(self, page) -> None:
        logger.info("Scansione avviata. In attesa della rete...")
        self._reel_validi = 0
        self._stop = False
        self._reel_a_schermo_valido = False

        # CLICCA LA PAGINA PER DARE IL FOCUS AL VIDEO
        page.mouse.click(10, 10)
        page.wait_for_timeout(1000)
        # 📸 AGGIUNGI QUESTE DUE RIGHE QUI:
        page.screenshot(path="debug_instagram.png")
        logger.info("📸 Screenshot salvato! Controlla il file debug_instagram.png")

        self._listener_fn = lambda response: self._on_response(response, page)
        page.on("response", self._listener_fn)

        while not self._stop:
            page.wait_for_timeout(2500) # Usa wait_for_timeout invece di time.sleep per non bloccare la rete!

            if self._reel_a_schermo_valido:
                logger.info("✅ Reel a schermo VALIDO. Invoco Interattore.")
                try:
                    InterattoreAgent().esegui_interazione(page)
                    self._reel_validi += 1
                    logger.info("Interazione n.%d completata su %d.", self._reel_validi, MAX_REEL_VALIDI)
                except Exception as e:
                    logger.warning("⚠️ Interazione fallita, passo oltre: %s", e)
                
                self._reel_a_schermo_valido = False
                
                if self._reel_validi >= MAX_REEL_VALIDI:
                    self._stop = True
                    break
                self._scorri_al_prossimo(page)
            else:
                self._scorri_al_prossimo(page)

        page.remove_listener("response", self._listener_fn)
        logger.info("Scansione terminata.")

    def _on_response(self, response: Response, page) -> None:
        if self._stop or self._reel_a_schermo_valido:
            return
        
        try:
            if response.status != 200:
                return
            if not any(f in response.url for f in GRAPHQL_URL_FRAGMENTS):
                return
            
            body = response.json()
            items = self._estrai_reel_dal_payload(body)
            
            for item in items:
                metadati = self._estrai_metadati(item)
                if metadati:
                    pubblicato_il, like, commenti = metadati
                    eta_ore = (datetime.now(tz=timezone.utc) - pubblicato_il).total_seconds() / 3600
                    
                    # LOG ECCEZIONALE: Ci dice esattamente i dati del Reel che ha appena scansionato!
                    logger.info("📊 Trovato Reel! Età: %.1fh | Like: %d | Commenti: %d", eta_ore, like, commenti)
                    
                    if eta_ore <= ETA_MAX_ORE and like > LIKE_MIN and commenti >= COMMENTI_MIN:
                        self._reel_a_schermo_valido = True
                        break
        except Exception:
            pass

    def _estrai_reel_dal_payload(self, payload: dict) -> list[dict]:
        candidates = []
        try:
            for edge in payload.get("data", {}).get("xdt_api__v1__clips__home__connection_v2", {}).get("edges", []):
                candidates.append(edge.get("node", {}).get("media", edge.get("node", {})))
        except Exception: pass
        try:
            for reel_obj in payload.get("reels_media", []):
                candidates.extend(reel_obj.get("items", []))
        except Exception: pass
        try:
            candidates.extend(payload.get("items", []))
        except Exception: pass
        return candidates

    def _estrai_metadati(self, item: dict):
        ts_raw = item.get("taken_at") or item.get("device_timestamp")
        like_count = item.get("like_count") or item.get("facepile_top_likers_info", {}).get("like_count")
        comment_count = item.get("comment_count")
        
        if ts_raw is None or like_count is None or comment_count is None:
            return None
            
        try:
            return datetime.fromtimestamp(int(ts_raw), tz=timezone.utc), int(like_count), int(comment_count)
        except Exception:
            return None

    def _scorri_al_prossimo(self, page) -> None:
        if self._stop: return
        
        logger.info("⬇️ Scrollo giù per caricare un nuovo Reel...")
        page.mouse.click(300, 300) # Clicca di nuovo per sicurezza
        page.wait_for_timeout(500)
        page.keyboard.press("PageDown") # PageDown è molto più aggressivo di Freccia Giù
        
        pausa = random.randint(3000, 5000)
        page.wait_for_timeout(pausa)