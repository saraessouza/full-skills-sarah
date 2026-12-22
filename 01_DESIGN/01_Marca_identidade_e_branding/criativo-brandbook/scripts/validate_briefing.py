"""
validate_briefing.py — inspeciona uma pasta de projeto e reporta estado do briefing.

Uso:
    python scripts/validate_briefing.py projetos/nome-do-cliente

Saída:
    Relatório estruturado no stdout seguindo briefing-review-flow.md.
    Exit code:
      0 = briefing pronto para gerar
      1 = há warnings não-bloqueantes (gerável, mas revisar)
      2 = campos obrigatórios faltando (não gerar)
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


MACRO_TITLES = {
    "01": "A Marca",
    "02": "Logotipo",
    "03": "Cores",
    "04": "Tipografia",
    "05": "Elementos Gráficos",
    "06": "Aplicações",
    "07": "Encerramento",
}


def _ok(msg: str) -> str:  return f"  ✓ {msg}"
def _warn(msg: str) -> str: return f"  ⚠ {msg}"
def _miss(msg: str) -> str: return f"  ✗ {msg}"


def validate(project_path: Path) -> tuple[int, str]:
    """Retorna (exit_code, report_text)."""
    briefing = project_path / "briefing.md"
    template_file = project_path / "template.txt"

    hard_errors: list[str] = []
    if not briefing.exists():
        hard_errors.append(f"Arquivo obrigatório ausente: {briefing}")
    if not template_file.exists():
        hard_errors.append(f"Arquivo obrigatório ausente: {template_file}")
    if hard_errors:
        return 2, "\n".join(hard_errors)

    data = parse_briefing(briefing, project_path=project_path)
    template_name = template_file.read_text(encoding="utf-8").strip().lower()

    logo_info = inspect_logo_folder(project_path / "logo")
    mockups = inspect_mockups_folder(project_path / "mockups")
    fonts_files = inspect_fonts_folder(project_path / "tipografia")
    graphics = inspect_graphics_folder(project_path / "grafismos")

    brand = data.get("brand_name") or "(sem nome)"

    lines: list[str] = []
    lines.append(f"\U0001F4CB RELATÓRIO DE BRIEFING — {brand}\n")
    lines.append(f"Projeto: {project_path}")
    if template_name == "expressivo":
        lines.append(f"Template selecionado: expressivo ⚠ (não implementado — usando editorial)")
    else:
        lines.append(f"Template selecionado: {template_name}")
    lines.append("")

    # ---- Conteúdo conceitual ------------------------------------------------
    lines.append("Conteúdo conceitual (fornecido pelo designer):")
    lines.append(_ok(f"Nome da marca: {brand}") if data.get("brand_name")
                 else _miss("Nome da marca: não encontrado em `# Projeto: ...`"))
    if data.get("tagline"):
        lines.append(_ok(f'Tagline: "{data["tagline"]}"'))
    else:
        lines.append(_miss("Tagline: não fornecida (capa usará só o nome)"))
    if data.get("about"):
        wc = len(data["about"].split())
        lines.append(_ok(f"Sobre a marca: encontrado ({wc} palavras)"))
    else:
        lines.append(_miss("Sobre a marca: não encontrada → seção 1.1 será OMITIDA"))

    for key, sub, label in (("purpose", "1.2", "Propósito"),
                            ("mission", "1.2", "Missão"),
                            ("vision",  "1.2", "Visão")):
        if data.get(key):
            lines.append(_ok(f"{label}: encontrada"))
    if not any(data.get(k) for k in ("purpose", "mission", "vision")):
        lines.append(_miss("Propósito/Missão/Visão: nenhum dos três fornecidos → seção 1.2 será OMITIDA"))

    values = data.get("values") or []
    if values:
        lines.append(_ok(f"Valores: {len(values)} identificados ({', '.join(v['name'] for v in values)})"))
    else:
        lines.append(_miss("Valores: não identificados → seção 1.3 será OMITIDA"))

    if data.get("voice"):
        lines.append(_ok("Tom de voz: encontrado"))
    else:
        lines.append(_miss("Tom de voz: não fornecido → seção 1.4 será OMITIDA"))

    if data.get("manifesto"):
        wc = len(data["manifesto"].split())
        tag = _ok if wc >= 50 else _warn
        lines.append(tag(f"Manifesto: encontrado ({wc} palavras)" + (" — curto, pode ser incorporado ao sobre" if wc < 50 else "")))
    else:
        lines.append(_miss("Manifesto: não fornecido → seção 1.5 será OMITIDA"))
    lines.append("")

    # ---- Logo ---------------------------------------------------------------
    lines.append("Logo:")
    for slot in ("principal", "horizontal", "vertical", "simbolo", "monocromatica", "construcao"):
        f = logo_info.get(slot)
        if f:
            size_kb = f.stat().st_size / 1024
            lines.append(_ok(f"{slot.capitalize()} ({f.relative_to(project_path)}) — {size_kb:.1f} KB"))
        elif slot == "principal":
            lines.append(_miss("Principal: NÃO ENCONTRADA — logo/principal.{svg,png} é obrigatório"))
        elif slot == "construcao":
            lines.append(_miss("Construção/grade: não fornecida → seção 2.4 será OMITIDA"))
        else:
            lines.append(_miss(f"{slot.capitalize()}: não fornecida (usará fallback da principal quando necessário)"))

    logo_meta = data.get("logo", {})
    lines.append("")
    lines.append("  Tamanhos e regras:")
    for key, label in (("min_size_digital", "Redução mínima digital"),
                       ("min_size_print",   "Redução mínima print"),
                       ("clearspace",       "Área de proteção")):
        val = logo_meta.get(key)
        if val:
            lines.append(_ok(f"{label}: {val[:80]}"))
        else:
            lines.append(_warn(f"{label}: não especificada (template usará default)"))
    lines.append("")

    # ---- Cores --------------------------------------------------------------
    colors = data.get("colors", {})
    principals = colors.get("principal") or []
    accents = colors.get("acento") or []
    neutrals = colors.get("neutras") or []
    cores_txt = project_path / "cores.txt"
    lines.append("Cores:" + (" (lidas de cores.txt)" if cores_txt.exists() else ""))
    if principals:
        names = ", ".join(f"{c['name']} {c['hex']}" for c in principals)
        lines.append(_ok(f"Paleta principal: {len(principals)} cor(es) ({names})"))
    else:
        lines.append(_miss("Paleta principal: nenhuma → seção 3.1 será OMITIDA"))
    if accents:
        names = ", ".join(f"{c['name']} {c['hex']}" for c in accents)
        lines.append(_ok(f"Acento: {len(accents)} cor(es) ({names})"))
    else:
        lines.append(_miss("Acento: nenhuma → seção 3.2 será OMITIDA"))
    if neutrals:
        names = ", ".join(f"{c['name']} {c['hex']}" for c in neutrals)
        lines.append(_ok(f"Neutras: {len(neutrals)} cor(es) ({names})"))
    else:
        lines.append(_miss("Neutras: nenhuma → seção 3.3 será OMITIDA"))
    pantone_count = sum(1 for c in principals + accents + neutrals if c.get("pantone"))
    lines.append(_ok(f"Valores Pantone fornecidos: {pantone_count}"))
    lines.append("")

    # ---- Tipografia ---------------------------------------------------------
    fonts = data.get("fonts", {})
    lines.append("Tipografia:")
    prim = fonts.get("principal")
    if prim:
        lines.append(_ok(f"Principal: {prim.get('family')} ({prim.get('source') or 'fonte local'})"))
        if prim.get("weights"):
            lines.append(_ok(f"Pesos: {', '.join(prim['weights'])}"))
    else:
        lines.append(_miss("Principal: não especificada → seção 4.1 será OMITIDA"))
    sec = fonts.get("secundaria")
    if sec:
        lines.append(_ok(f"Secundária: {sec.get('family')}"))
    else:
        lines.append(_miss("Secundária: não fornecida → seção 4.2 será OMITIDA"))
    if fonts_files:
        lines.append(_ok(f"Arquivos de fonte locais: {len(fonts_files)} ({', '.join(f.name for f in fonts_files)})"))
    lines.append("")

    # ---- Aplicações ---------------------------------------------------------
    lines.append("Aplicações:")
    if mockups:
        lines.append(_ok(f"{len(mockups)} mockups detectados na pasta mockups/:"))
        for mk in mockups:
            lines.append(f"     {mk['order']:02d}. {mk['label']} ({mk['filename']}) · [{mk['category']}]")
        cats: dict[str, list[int]] = {}
        for mk in mockups:
            cats.setdefault(mk["category"], []).append(mk["order"])
        lines.append("")
        lines.append("  Categorização automática:")
        cat_map = {"digital": "Digital (6.1)", "papelaria": "Papelaria (6.2)",
                   "sinalizacao": "Sinalização (6.3)", "merchandising": "Merchandising (6.4)",
                   "outros": "Outros (6.5)"}
        for cat, orders in cats.items():
            lines.append(f"     - {cat_map.get(cat, cat)}: {', '.join(str(o) for o in orders)}")
    else:
        lines.append(_miss("Nenhum mockup → seção 06 inteira será OMITIDA"))
    lines.append("")

    # ---- Seções opcionais ---------------------------------------------------
    overrides = data.get("overrides", {"exclude": [], "include": []})
    if overrides["exclude"]:
        lines.append(f"Overrides do briefing (Observações extras):")
        lines.append(f"  Exclusões solicitadas: {', '.join(overrides['exclude'])}")
    if overrides["include"]:
        lines.append(f"  Inclusões solicitadas: {', '.join(overrides['include'])}")
    lines.append("")

    # ---- Estimativa ---------------------------------------------------------
    est_pages = 2  # capa + sumário
    est_pages += 1 + sum(1 for k in ("about",) if data.get(k))  # divisor 01 + 1.1
    est_pages += 1 if any(data.get(k) for k in ("purpose", "mission", "vision")) else 0
    est_pages += 1 if values else 0
    est_pages += 1 if data.get("voice") else 0
    est_pages += 1 if data.get("manifesto") and len(data["manifesto"].split()) > 50 else 0
    if logo_info.get("principal"):
        est_pages += 1 + 7  # divisor + 2.2, 2.3, 2.5, 2.6, 2.7, 2.8, 2.10
        if logo_meta.get("concept"):
            est_pages += 1
        if logo_info.get("construcao"):
            est_pages += 1
    if principals or accents or neutrals:
        est_pages += 1 + sum(1 for lst in (principals, accents, neutrals) if lst)
    if prim:
        est_pages += 1 + (1 if prim else 0) + (1 if sec else 0)
    if mockups:
        cats_set = {mk["category"] for mk in mockups}
        est_pages += 1 + len(cats_set)
    est_pages += 1 + 1  # encerramento

    read_time = max(5, est_pages // 3)
    lines.append(f"\U0001F4D0 Brandbook estimado: {est_pages} páginas (~{read_time} minutos para ler).")
    lines.append("")

    # ---- Warnings do parser -------------------------------------------------
    parser_warnings = data.get("warnings") or []
    if parser_warnings:
        lines.append("Atenção — itens para revisar:")
        for w in parser_warnings:
            lines.append(_warn(w))
        lines.append("")

    # ---- CTA final ----------------------------------------------------------
    lines.append("Confirma e prossigo com a geração? (s/n)")
    lines.append("")
    if overrides["exclude"]:
        lines.append("Ajustes já aplicados a partir do briefing:")
        for ex in overrides["exclude"]:
            lines.append(f"  → Exclusão de seção {ex} (por ordem explícita em Observações extras)")
        lines.append("")

    exit_code = 0 if not data.get("warnings") and logo_info.get("principal") else (2 if not logo_info.get("principal") else 1)
    return exit_code, "\n".join(lines)


def main(project_path: Path) -> int:
    code, report = validate(project_path)
    print(report)
    return code


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_path", type=Path, help="Caminho da pasta do projeto")
    args = parser.parse_args()

    if not args.project_path.exists():
        print(f"Erro: pasta {args.project_path} não existe.", file=sys.stderr)
        sys.exit(2)

    sys.exit(main(args.project_path))
