#!/usr/bin/env python3
"""Tira print de página inteira de uma LP: desktop 1440 e celular 375.

Uso:
  python3 print_lp.py URL [--saida pasta] [--nome slug] [--so desktop|celular]
                          [--estatico] [--primeira-tela]

Gera <nome>-desktop.png e <nome>-celular.png em --saida (padrão: ./prints).
--estatico       acrescenta ?estatico na URL (modo que desliga animações, se a LP tiver)
--primeira-tela  gera também <nome>-celular-1a-tela.png (375x812 @2x) e <nome>-desktop-1a-dobra.png

Requisitos: pip install playwright && playwright install chromium
(sem isso, o script tenta o Google Chrome instalado ou um Chromium do cache do Playwright).
Também imprime a largura de rolagem do celular: se for maior que 375, a página tem
overflow horizontal e precisa de conserto.
"""
import argparse, glob, os, re, sys
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

DESKTOP = {"width": 1440, "height": 900}
CELULAR = {"width": 375, "height": 812}


def abre_navegador(p):
    """Tenta o Chromium do Playwright, depois o Chrome do Mac, depois qualquer cache antigo."""
    erros = []
    try:
        return p.chromium.launch()
    except Exception as e:
        erros.append(str(e).splitlines()[0])
    try:
        return p.chromium.launch(channel="chrome")
    except Exception as e:
        erros.append(str(e).splitlines()[0])
    cache = os.path.expanduser("~/Library/Caches/ms-playwright") if sys.platform == "darwin" else os.path.expanduser("~/.cache/ms-playwright")
    achados = sorted(glob.glob(cache + "/chromium_headless_shell-*/*/chrome-headless-shell")) + \
              sorted(glob.glob(cache + "/chromium-*/*/Chromium.app/Contents/MacOS/Chromium"))
    for caminho in reversed(achados):
        try:
            return p.chromium.launch(executable_path=caminho)
        except Exception as e:
            erros.append(str(e).splitlines()[0])
    sys.exit("Nenhum Chrome/Chromium encontrado. Rode: playwright install chromium\n" + "\n".join(erros))


def rola_ate_o_fim(page):
    """Rola devagar até o fim para disparar lazy-load e revelações, e volta ao topo."""
    page.evaluate("""async () => {
      const espera = ms => new Promise(r => setTimeout(r, ms));
      let y = 0;
      for (let i = 0; i < 400; i++) {
        const h = document.documentElement.scrollHeight;
        if (y >= h) break;
        y += Math.round(innerHeight * 0.6);
        scrollTo(0, y);
        await espera(140);
      }
      await espera(500);
      scrollTo(0, 0);
      await espera(400);
    }""")
    try:
        page.wait_for_load_state("networkidle", timeout=10000)
    except Exception:
        pass
    # garante que imagens preguiçosas terminaram (no máximo 8 s, uma imagem travada não pode prender o script)
    page.evaluate("""async () => {
      const todas = Promise.all([...document.images].map(i => i.complete ? 1 : new Promise(r => { i.onload = i.onerror = r; })));
      await Promise.race([todas, new Promise(r => setTimeout(r, 8000))]);
    }""")


def tira(browser, url, viewport, mobile, saida, scale=1, **opts):
    ctx = browser.new_context(viewport=viewport, device_scale_factor=scale, is_mobile=mobile, has_touch=mobile, locale="pt-BR")
    page = ctx.new_page()
    page.goto(url, wait_until="load", timeout=60000)
    page.add_style_tag(content="html{scroll-behavior:auto!important}")  # rolagem suave atrapalha o scroll programático
    page.wait_for_timeout(1500)
    rola_ate_o_fim(page)
    largura = page.evaluate("document.documentElement.scrollWidth")
    altura = page.evaluate("document.documentElement.scrollHeight")
    page.screenshot(path=saida, full_page=True)
    ctx.close()
    extra = opts.get("primeira")
    if extra:
        # primeira tela em contexto novo: celular a 2x (nítido), desktop a 1x
        ctx = browser.new_context(viewport=viewport, device_scale_factor=2 if mobile else 1, is_mobile=mobile, has_touch=mobile, locale="pt-BR")
        page = ctx.new_page()
        page.goto(url, wait_until="load", timeout=60000)
        page.wait_for_timeout(2500)
        page.screenshot(path=extra, full_page=False)
        ctx.close()
    return largura, altura


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("--saida", default="prints")
    ap.add_argument("--nome")
    ap.add_argument("--so", choices=["desktop", "celular"])
    ap.add_argument("--estatico", action="store_true")
    ap.add_argument("--primeira-tela", action="store_true")
    a = ap.parse_args()

    url = a.url if re.match(r"^\w+://", a.url) else "https://" + a.url
    if a.estatico:
        url += ("&" if "?" in url else "?") + "estatico"
    nome = a.nome or re.sub(r"[^a-z0-9]+", "-", urlparse(url).netloc.lower()).strip("-")
    os.makedirs(a.saida, exist_ok=True)

    with sync_playwright() as p:
        b = abre_navegador(p)
        if a.so != "celular":
            d = os.path.join(a.saida, f"{nome}-desktop.png")
            pr = os.path.join(a.saida, f"{nome}-desktop-1a-dobra.png") if a.primeira_tela else None
            w, h = tira(b, url, DESKTOP, False, d, primeira=pr)
            print(f"desktop 1440: {d}  ({w}x{h})")
        if a.so != "desktop":
            c = os.path.join(a.saida, f"{nome}-celular.png")
            pr = os.path.join(a.saida, f"{nome}-celular-1a-tela.png") if a.primeira_tela else None
            w, h = tira(b, url, CELULAR, True, c, scale=1, primeira=pr)
            aviso = "" if w <= 375 else "  <-- ATENCAO: overflow horizontal"
            print(f"celular 375: {c}  (rolagem {w}x{h}){aviso}")
        b.close()


if __name__ == "__main__":
    main()
