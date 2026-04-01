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

# Unico import esterno consentito: il Guardiano (Agente 2)
from guardiano import GuardianoAgent

# ---------------------------------------------------------------------------
# Configurazione logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [CRONO] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger("crono")

# ---------------------------------------------------------------------------
# Costanti operative (da 00_Architettura_Generale.md)
# ---------------------------------------------------------------------------
MIN_LETARGO_SECONDI: int = 3600   # 60 minuti
MAX_LETARGO_SECONDI: int = 7200   # 120 minuti


def calcola_letargo() -> int:
    """Genera un intervallo di letargo randomico tra 60 e 120 minuti.

    Returns:
        int: Numero intero di secondi di pausa.
    """
    return random.randint(MIN_LETARGO_SECONDI, MAX_LETARGO_SECONDI)


def esegui_sessione() -> None:
    """Istanzia il Guardiano e avvia una sessione protetta.

    Qualsiasi eccezione viene catturata e loggata senza interrompere
    il loop principale. Il Crono è indistruttibile.
    """
    try:
        log.info("⏰  Timer scaduto. Sveglio il Guardiano...")
        GuardianoAgent().avvia_sessione()
        log.info("✅  Sessione completata con successo.")
    except Exception as e:
        # Resilienza totale: logghiamo e torniamo al ciclo.
        log.error("❌  Sessione fallita: %s", e, exc_info=True)
        log.warning("🔄  Il loop continua. Prossimo ciclo in arrivo...")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    log.info("🚀  AutoInsta CRONO avviato. Loop infinito inizializzato.")

    while True:
        # 1. Calcola il letargo per questo ciclo
        delay: int = calcola_letargo()
        minuti: float = int(delay / 60 * 10) / 10  # floor a 1 decimale senza round()

        # 2. Log e sleep a consumo zero (CPU+rete = 0 durante la pausa)
        log.info("😴  Prossimo avvio tra %.1f minuti (%d secondi)...", minuti, delay)
        time.sleep(delay)

        # 3. Esecuzione protetta: il Guardiano viene svegliato
        esegui_sessione()
