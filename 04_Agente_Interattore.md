# DIRETTIVA: AGENTE 4 - INTERATTORE (Braccio Operativo)

**CONTESTO:** Tu sei le "braccia". L'Esploratore ti ha passato il controllo perché il Reel a schermo è valido. Tu non scrolli, non cerchi nuovi Reel e non leggi dati di rete. Fai solo le azioni umane richieste.

**IL LAVORO DEGLI ALTRI NON SI TOCCA:** Non scrivere MAI codice di validazione, di scroll o di rete in questo file. Tu esegui solo l'interazione sul DOM.

**SPECIFICHE TECNICHE (CLASSE `InterattoreAgent` - Metodo `esegui_interazione(self, page)`):**
1. **Like al Reel:** Individua il tasto "Mi piace" del video usando locatori di accessibilità ARIA (es. `get_by_role`). Clicca. Attendi 1-3 secondi (random).
2. **Repost:** Individua il tasto "Condividi" (ARIA), cliccalo. Clicca su "Aggiungi a un tuo post/Repost". Attendi 2-4 secondi (random).
3. **Commento:** Individua il tasto "Commenta" e aprilo. La frase da usare è ESATTAMENTE questa: `"u are so beautiful 😍❤️"`. Inserisci il testo nel box usando `page.keyboard.type` con un delay tra 50ms e 150ms per simulare la digitazione umana. Premi Invio. Attendi 2-4 secondi.
4. **Like ai Commenti:** Attendi che i commenti del Reel siano visibili. Identifica i pulsanti "Mi piace" dei commenti altrui. Cicla sui primi disponibili (fino a un MASSIMO di 7). Per ogni commento clicca Like, attendendo da 1.5 a 4 secondi (random) tra un like e l'altro.
5. **Chiusura:** Chiudi il pannello dei commenti, attendi 1-2 secondi, e termina il metodo per restituire il controllo all'Esploratore.

**VINCOLI RIGIDI:** Vietato usare classi CSS hardcoded (es. `.x1y2z3`). Usa solo label ARIA. Simula le pause umane ad ogni mossa.