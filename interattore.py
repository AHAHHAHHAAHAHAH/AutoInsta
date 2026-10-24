import random
import time
import logging

logger = logging.getLogger(__name__)

def _pausa(min_s, max_s, azione=""):
    attesa = random.uniform(min_s, max_s)
    if azione:
        logger.info(f"   -> {azione} ({attesa:.1f}s)")
    time.sleep(attesa)

class InterattoreAgent:
    _TESTO_COMMENTO = "u are so beautiful 😍❤️"

    def esegui_interazione(self, page):
        logger.info(">>> INIZIO SEQUENZA D'ATTACCO BASSO LIVELLO <<<")

        # 1. LIKE AL REEL
        logger.info("[1/4] LIKE AL REEL")
        try:
            # Trova l'icona SVG, ma clicca il suo contenitore "Genitore" (..) che è quello realmente cliccabile!
            btn_like = page.locator("svg[aria-label='Mi piace'], svg[aria-label='Like']").first
            if btn_like.is_visible(timeout=2000):
                btn_like.locator("..").click(timeout=2000)
                logger.info("✅ Cuore cliccato aggirando lo scudo invisibile!")
            else:
                logger.warning("❌ Cuore non visibile (forse già cliccato o in caricamento).")
        except Exception as e:
            logger.warning(f"❌ Errore Like Reel: {e}")
        _pausa(1.5, 2.5, "Attesa server IG")

        # 2. COMMENTO (Simulazione umana pura)
        logger.info("[2/4] COMMENTO")
        try:
            # get_by_role("textbox") è infallibile per aggirare le finte caselle di Instagram
            box = page.get_by_role("textbox").first
            box.click(timeout=3000)
            _pausa(0.5, 1.0, "Focus sulla casella acquisito")
            
            # Digita lettera per lettera come faresti tu sulla tastiera
            logger.info("Digito il testo...")
            box.press_sequentially(self._TESTO_COMMENTO, delay=150)
            _pausa(1.0, 1.5, "Testo inserito")
            
            # Preme fisicamente il tasto INVIO per spararlo
            box.press("Enter")
            logger.info("✅ Commento sparato con successo!")
        except Exception as e:
            logger.warning(f"❌ Errore Commento: {e}")
        _pausa(3.0, 4.0, "Tempo di rendering del commento a schermo")

        # 3. LIKE AI COMMENTI (Forzati dentro la modale aperta)
        logger.info("[3/4] LIKE AI COMMENTI")
        try:
            # Cerca i cuori SOLO all'interno della finestra di dialogo dei commenti
            cuori_commenti = page.locator("div[role='dialog'] svg[aria-label='Mi piace'], div[role='dialog'] svg[aria-label='Like']")
            
            totale = cuori_commenti.count()
            max_likes = min(totale, 4) 
            messi = 0
            
            for i in range(max_likes):
                # Come per il Reel, clicca il contenitore invisibile attorno all'SVG
                cuori_commenti.nth(i).locator("..").click(timeout=2000)
                messi += 1
                _pausa(1.5, 2.5, f"Like al commento {i+1} messo")
            logger.info(f"✅ Messi {messi} like ai commenti degli utenti!")
        except Exception as e:
            logger.warning(f"❌ Nessun like ai commenti messo: l'interfaccia si è nascosta.")

        # 4. REPOST (L'aeroplanino)
        logger.info("[4/4] REPOST")
        try:
            # Chiude la finestra dei commenti per evitare che il menu dell'aeroplanino finisca "sotto"
            logger.info("Chiudo i commenti premendo ESC...")
            page.keyboard.press("Escape")
            _pausa(1.0, 2.0, "Attesa animazione chiusura")

            # Cerca l'aeroplanino e clicca il suo contenitore
            btn_share = page.locator("svg[aria-label='Condividi'], svg[aria-label='Share']").first
            btn_share.locator("..").click(timeout=3000)
            logger.info("Menu aeroplanino aperto!")
            _pausa(2.0, 3.0, "Caricamento destinazioni")

            # Cerca il tasto del Repost in tutte le salse testuali possibili
            repost_options = ["storia", "story", "Aggiungi", "Repost"]
            repost_fatto = False
            
            for opt in repost_options:
                btn_repost = page.get_by_role("button").filter(has_text=opt).first
                if btn_repost.is_visible(timeout=1000):
                    btn_repost.click(timeout=2000)
                    logger.info(f"✅ Repost confermato usando il tasto che conteneva: '{opt}'!")
                    repost_fatto = True
                    break
            
            if not repost_fatto:
                logger.warning("❌ Tasto 'Aggiungi alla storia' / 'Repost' non trovato. Da PC a volte IG lo disabilita per certi audio.")
        except Exception as e:
            logger.warning(f"❌ Errore Repost: {e}")
        
        _pausa(2.0, 3.0, "Fine sequenza interattore")
        
        # Doppia passata di ESC per pulire tutto lo schermo e riprendere a scorrere
        page.keyboard.press("Escape")
        page.keyboard.press("Escape")