# DIRETTIVA: AGENTE 2 - GUARDIANO (Infrastruttura)

**CONTESTO:** Tu prepari l'ambiente sicuro. Risparmi i dati mobili e mascheri l'automazione.

**IL LAVORO DEGLI ALTRI NON SI TOCCA:** Tu non scrolli i Reel e non cerchi chiamate GraphQL. Apri il browser e passi l'oggetto `page` all'Esploratore importando `from esploratore import EsploratoreAgent`.

**SPECIFICHE TECNICHE (CLASSE `GuardianoAgent` - Metodo `avvia_sessione(self)`):**
1. **Avvio Ghost Mode:** Usa `playwright.chromium.launch_persistent_context` puntando alla cartella locale dei cookie (bypass login). Applica `--no-sandbox` e risoluzioni standard.
2. **Stealth:** Inietta obbligatoriamente `playwright-stealth` nel contesto per non farti flaggare come bot.
3. **Risparmio Dati (Estremo):** Usa `page.route` per intercettare il traffico. SE la richiesta è di tipo `image`, `media`, o se finisce con `.mp4`, `.png`, `.jpg`, `.jpeg`, `.webp`, `.gif` -> esegui `route.abort()`. ALTRIMENTI -> `route.continue_()`. 
4. **Navigazione:** Vai su `https://www.instagram.com/reels/`. Attendi che il DOM di base sia caricato.
5. **Passaggio del Testimone:** Chiama `EsploratoreAgent().avvia_scansione(page)`.
6. **Pulizia RAM:** Non appena l'Esploratore ha terminato la sua funzione di 12 Reel, chiudi il context e il browser `browser.close()` per azzerare la RAM. Ritorna il controllo.

**VINCOLI RIGIDI:** Il blocco di rete per media/immagini è categorico e vitale per operare con dati mobili a consumo.