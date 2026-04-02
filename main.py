"""
╔══════════════════════════════════════════════════════════════════════╗
║  AGENTE 1 - CRONO (Schedulatore)                                     ║
║  File: main.py                                                       ║
║  Responsabilità: ESCLUSIVAMENTE gestione del tempo e del ciclo.      ║
║  Non tocca browser, rete, DOM. Delega tutto al GuardianoAgent.       ║
╚══════════════════════════════════════════════════════════════════════╝
"""

import time
import random
import logging
from guardiano import GuardianoAgent
print("CIAO MONDO! IL BOT E' ACCESO E NON E' BLOCCATO!", flush=True)
logging.basicConfig(level=logging.INFO, format="[%(asctime)s] [CRONO] %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
log = logging.getLogger("crono")

MIN_LETARGO_SECONDI: int = 3600
MAX_LETARGO_SECONDI: int = 7200

def calcola_letargo() -> int:
    return random.randint(MIN_LETARGO_SECONDI, MAX_LETARGO_SECONDI)

def esegui_sessione() -> None:
    try:
        log.info("Avvio il Guardiano...")
        GuardianoAgent().avvia_sessione()
        log.info("✅ Sessione completata.")
    except Exception as e:
        log.error("❌ Sessione fallita: %s", e)

if __name__ == "__main__":
    log.info("🚀 AutoInsta CRONO avviato.")
    
    while True:
        # ESEGUE PRIMA LA SESSIONE
        esegui_sessione()
        
        # POI VA IN PAUSA
        delay: int = calcola_letargo()
        minuti: float = delay / 60.0
        log.info("😴 Prossimo avvio tra %.1f minuti (%d secondi)...", minuti, delay)
        time.sleep(delay)