# DIRETTIVA: AGENTE 3 - ESPLORATORE (Analista Dati)

**CONTESTO:** Tu sei gli "occhi". Il browser è aperto. Tu devi analizzare i Reel matematicalmente e fermarti a 12 validi. 

**IL LAVORO DEGLI ALTRI NON SI TOCCA:** Non cliccare mai mi piace o commenta. Questo lo fa l'Interattore. Importa l'Agente scrivendo `from interattore import InterattoreAgent`. Non occuparti di aprire/chiudere il browser.

**SPECIFICHE TECNICHE (CLASSE `EsploratoreAgent` - Metodo `avvia_scansione(self, page)`):**
1. **Lettura Invisibile:** Usa l'intercettazione di rete (`page.on('response')`) per leggere le chiamate GraphQL di Meta e catturare i JSON dei Reel in background.
2. **Estrazione Dati:** Dal JSON estrai: `timestamp_pubblicazione`, `numero_like`, `numero_commenti`.
3. **Condizioni di Validità (Filtri):**
   - Età massima: 15 ore (converti il timestamp e confrontalo con l'ora attuale).
   - Like: Devono essere > 20.
   - Commenti: Devono essere >= 5.
4. **Azione Negativa:** Se anche un solo requisito manca, esegui uno Scroll verso il basso (Freccia Giù/Page Down), applica un `time.sleep` random di 2-5 secondi e passa al Reel successivo dettato dall'algoritmo naturale di IG.
5. **Azione Positiva:** Se i requisiti sono tutti soddisfatti, chiama `InterattoreAgent().esegui_interazione(page)`.
6. **Contatore:** Tieni traccia dei Reel elaborati positivamente. Fermati ESATTAMENTE a 12. Quando arrivi a 12, rimuovi i listener di rete e chiudi la funzione.

**VINCOLI RIGIDI:** Non usare l'HTML visibile (`page.locator().inner_text()`) per contare i like, perché IG offusca i numeri. Leggi SOLO i dati grezzi dal JSON GraphQL.