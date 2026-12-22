"""
render_screenshots.py — exporta cada página do brandbook como PNG.

Uso:
    python scripts/render_screenshots.py projetos/nome-do-cliente

Saída:
    projetos/nome-do-cliente/output/screenshots/page-001.png, page-002.png, ...

Útil para: exportar páginas como slides individuais (PowerPoint, Keynote,
Google Slides) ou para revisão rápida antes/depois de iterações de CSS.

Requer: playwright (pip install playwright && playwright install chromium)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path


def main(project_path: Path) -> int:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print(
            "Erro: playwright não instalado.\n"
            "  pip install playwright && playwright install chromium",
            file=sys.stderr,
        )
        return 1

    index_html = project_path / "output" / "index.html"
    if not index_html.exists():
        print(
            f"Erro: {index_html} não encontrado.\n"
            "  Execute build_brandbook.py antes de render_screenshots.py.",
            file=sys.stderr,
        )
        return 2

    out_dir = project_path / "output" / "screenshots"
    out_dir.mkdir(parents=True, exist_ok=True)

    url = index_html.resolve().as_uri()

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        # viewport ligeiramente maior que o maior page (1600px) para garantir
        # que cqi seja calculado corretamente sem scrollbar
        page = browser.new_page(viewport={"width": 1680, "height": 945})
        page.goto(url, wait_until="networkidle")

        # aguarda fontes do Google Fonts (timeout generoso para redes lentas)
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(800)

        pages = page.query_selector_all(".page[data-page-number]")
        if not pages:
            print("Aviso: nenhuma página encontrada no HTML.", file=sys.stderr)
            browser.close()
            return 1

        total = len(pages)
        print(f"Renderizando {total} página(s)...")

        for el in pages:
            num = el.get_attribute("data-page-number")
            if num is None:
                continue
            n = int(num)
            dest = out_dir / f"page-{n:03d}.png"
            el.screenshot(path=str(dest))
            print(f"  → {dest.name}")

        browser.close()

    print(f"\n✓ {total} screenshots em: {out_dir}")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_path", type=Path)
    args = parser.parse_args()
    if not args.project_path.exists():
        print(f"Erro: {args.project_path} não existe.", file=sys.stderr)
        sys.exit(2)
    sys.exit(main(args.project_path))
