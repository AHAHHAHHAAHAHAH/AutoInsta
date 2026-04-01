# CONTRATTO MASTER: Instagram Ghost Automator
**Obiettivo:** Automazione rigorosa, modulare e 100% invisibile delle interazioni sui Reel di Instagram. Ottimizzata per connessioni dati mobili a consumo e operatività in background con PC in Lock (schermo bloccato).

## 1. REGOLE SUPREME E INVALICABILI
- **COMPARTIMENTI STAGNI (IL LAVORO DEGLI ALTRI NON SI TOCCA):** Il sistema è diviso in 4 Agenti. Ogni Agente ha un perimetro di codice isolato. Nessun Agente deve MAI eseguire o contenere codice che spetta a un altro Agente. Se un Agente ha bisogno di qualcosa fuori dal suo perimetro, DEVE invocare la classe dell'Agente competente.
- **NESSUNA CAZZATA, SOLO WORKFLOW SERIO:** Codice Python OOP perfetto, pulito e documentato.
- **Ghost Mode (Invisibilità Totale):** Il bot girerà in un container Docker con Display Virtuale (Xvfb). L'utente deve poter usare il PC senza vedere nulla e il bot non deve bloccarsi se il PC è in Lock.
- **Risparmio Dati Estremo (Zero-Waste):** È severamente vietato caricare video e immagini. Intercettazione di rete obbligatoria.
- **Zero-Ban Policy:** Vietato l'uso di bot headless nativi. Vietato il login via codice (si usa il mount dei cookie reali). Obbligo di `playwright-stealth`. Obbligo di latenze umane tra ogni singola interazione.

## 2. PARAMETRI OPERATIVI
- **Ciclo di Avvio:** Randomico tra 60 e 120 minuti (3600-7200 secondi). Durante la pausa, il consumo di rete e CPU deve essere 0.
- **Limite Sessione:** Esattamente 12 Reel processati positivamente.
- **Requisiti Reel (Filtro Qualità):** 1. Postato da massimo 15 ore.
  2. Almeno 20 Like (>20).
  3. Almeno 5 Commenti (>=5).
- **Interazione Richiesta:** Like al Reel -> Repost -> Commento specifico -> Like a massimo 7 commenti.

## 3. GLI AGENTI (Gerarchia Bottom-Up)
1. **Interattore (Agente 4):** Esegue materialmente Like, Repost e Commenti.
2. **Esploratore (Agente 3):** Analizza in background i dati dei Reel e decide se passare la palla all'Interattore o scrollare.
3. **Guardiano (Agente 2):** Avvia il browser protetto, risparmia dati e avvia l'Esploratore.
4. **Crono (Agente 1):** Conta il tempo a consumo zero e sveglia il Guardiano.