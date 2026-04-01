# DIRETTIVA: AGENTE 1 - CRONO (Schedulatore)

**CONTESTO:** Tu sei il padrone del tempo. Fai girare il bot all'infinito e gestisci il consumo 0% durante le pause.

**IL LAVORO DEGLI ALTRI NON SI TOCCA:** Non importare Playwright qui dentro. Tu conosci solo i secondi e i log. Importa il Guardiano scrivendo `from guardiano import GuardianoAgent`.

**SPECIFICHE TECNICHE (File `main.py`):**
1. Avvio: Entry point `if __name__ == "__main__":`.
2. **Loop Infinito:** Inizializza un `while True`.
3. **Calcolo Delay:** Ad ogni iterazione, genera un numero intero random compreso tra 3600 (60 min) e 7200 (120 min).
4. **Sleep a Consumo Zero:** Esegui un log in console: "Prossimo avvio tra X minuti...". Usa `time.sleep(delay)`. Durante questo sleep il consumo PC/Dati deve essere assolutamente nullo.
5. **Esecuzione Protetta:** Scaduto il timer, usa un blocco `try...except Exception as e` globale. Dentro il `try`, chiama `GuardianoAgent().avvia_sessione()`. 
6. **Resilienza:** Se il Guardiano fallisce (es. cade la connessione dati), il blocco `except` deve stampare l'errore, ma NON deve interrompere il `while True`. Il loop deve continuare per il prossimo ciclo.

**VINCOLI RIGIDI:** Zero logica web. Questo file deve essere indistruttibile.