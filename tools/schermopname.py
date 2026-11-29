#!/usr/bin/env python3
"""Maak een staande 'schermopname' (volledige pagina, telefoonbreedte) van een pagina van Eriks sites.

Gebruik:
  python3 schermopname.py --map <gebouwde map, bv. Stroomwekker/public> /gids/saldering-stopt-2027/ uit.png
  python3 schermopname.py https://stroomwekker.eu/gids/saldering-stopt-2027/ uit.png

Met --map wordt de map lokaal geserveerd (werkt ook als de live site vanaf de server niet bereikbaar is).
Vaste knoppen en installeerbalken worden verborgen, zodat alleen de echte pagina in beeld is.
"""
import functools, http.server, os, sys, threading
from playwright.sync_api import sync_playwright

UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"
VERBERG = """for (const el of document.querySelectorAll('body *')) {
  const s = getComputedStyle(el);
  if (s.position === 'fixed' || s.position === 'sticky') el.style.setProperty('display', 'none', 'important');
}"""

def opname(url, uit, hoogte_max=6000):
    chrome = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome) if chrome else p.chromium.launch()
        pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2, user_agent=UA, service_workers="block")
        pg.goto(url, wait_until="networkidle"); pg.wait_for_timeout(800)
        pg.evaluate(VERBERG)
        h = min(hoogte_max, pg.evaluate("Math.max(document.body.scrollHeight, document.documentElement.scrollHeight)"))
        pg.set_viewport_size({"width": 390, "height": h}); pg.wait_for_timeout(300)
        pg.screenshot(path=uit)
        b.close()

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "--map":
        map_, pad, uit = a[1], a[2], a[3]
        class Stil(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *x): pass
        H = functools.partial(Stil, directory=map_)
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        opname(f"http://127.0.0.1:{srv.server_address[1]}{pad}", uit); srv.shutdown()
    else:
        opname(a[0], a[1])
    print(uit if a[0] == "--map" else a[1])
