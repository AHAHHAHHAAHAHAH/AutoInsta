import os
from playwright.sync_api import sync_playwright

print("\n🚀 Avvio Chrome per il login...")
with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    page.goto("https://www.instagram.com/")
    
    print("---------------------------------------------------")
    input("👉 FAI IL LOGIN E ACCETTA I COOKIE.\n👉 QUANDO SEI NELLA HOME DI INSTAGRAM, PREMI INVIO QUI... ")
    print("---------------------------------------------------")
    
    # Salva SOLO i cookie e la sessione in un file universale
    context.storage_state(path="state.json")
    browser.close()
    print("✅ IDENTITA' SALVATA IN state.json! Il bot è pronto.")