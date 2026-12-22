"""
build_brandbook.py — gera o brandbook HTML final.

Uso:
    python scripts/build_brandbook.py projetos/nome-do-cliente [--skip-validation]

Saída em projetos/nome-do-cliente/output/:
    index.html
    assets/
      styles.css
      tokens.css
      <logos>.svg/png
      <mockups>.png
      fonts/ (se aplicável)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from utils.asset_inspector import (  # noqa: E402
    inspect_fonts_folder,
    inspect_graphics_folder,
    inspect_logo_folder,
    inspect_mockups_folder,
)
from utils.briefing_parser import parse_briefing  # noqa: E402
from utils.html_composer import compose_brandbook  # noqa: E402


SCRIPT_DIR = Path(__file__).parent
SKILL_ROOT = SCRIPT_DIR.parent
TEMPLATES_ROOT = SKILL_ROOT / "assets" / "templates"


def main(project_path: Path) -> int:
    briefing = project_path / "briefing.md"
    template_file = project_path / "template.txt"
    if not briefing.exists():
        print(f"Erro: {briefing} não encontrado.", file=sys.stderr)
        return 2
    if not template_file.exists():
        print(f"Erro: {template_file} não encontrado.", file=sys.stderr)
        return 2

    template_name = template_file.read_text(encoding="utf-8").strip().lower() or "editorial"
    if template_name == "expressivo":
        print("Aviso: template 'expressivo' ainda não implementado. Usando 'editorial'.", file=sys.stderr)
        template_name = "editorial"

    template_dir = TEMPLATES_ROOT / template_name
    if not template_dir.is_dir():
        print(f"Erro: template '{template_name}' não existe em {TEMPLATES_ROOT}.", file=sys.stderr)
        return 2

    data = parse_briefing(briefing, project_path=project_path)
    logo_info = inspect_logo_folder(project_path / "logo")
    if not logo_info.get("principal"):
        print("Erro: logo/principal.svg (ou .png) é obrigatório.", file=sys.stderr)
        return 2

    mockups = inspect_mockups_folder(project_path / "mockups")
    fonts_files = inspect_fonts_folder(project_path / "tipografia")
    graphics = inspect_graphics_folder(project_path / "grafismos")

    output_dir = project_path / "output"
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"✓ Briefing aprovado. Gerando brandbook em...")
    print(f"  → {output_dir / 'index.html'}")
    print()

    index_path = compose_brandbook(
        project_data=data,
        template_name=template_name,
        output_dir=output_dir,
        project_path=project_path,
        logo_assets={k: v for k, v in logo_info.items() if k not in ("found", "missing")},
        mockups=mockups,
        fonts_files=fonts_files,
        graphics=graphics,
        template_dir=template_dir,
    )

    # conta páginas geradas (procura data-page-number, evita match em page-header/footer)
    html = index_path.read_text(encoding="utf-8")
    page_count = html.count("data-page-number=")

    print(f"✓ Brandbook gerado: {page_count} páginas")
    print(f"  → Abra: {index_path}")
    if data.get("overrides", {}).get("exclude"):
        print(f"  · Seções omitidas por override: {', '.join(data['overrides']['exclude'])}")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_path", type=Path, help="Caminho da pasta do projeto")
    args = parser.parse_args()

    if not args.project_path.exists():
        print(f"Erro: pasta {args.project_path} não existe.", file=sys.stderr)
        sys.exit(2)
    sys.exit(main(args.project_path))
