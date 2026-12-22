"""
html_composer.py — montagem do HTML final do brandbook.

Fluxo:
    compose_brandbook(project_data, template_name, output_dir)
      → decide quais páginas entram (planning.build_plan)
      → renderiza cada página (render_page)
      → copia assets (logos, mockups, fontes)
      → escreve tokens.css, styles.css, index.html

Placeholders: `{{UPPER_SNAKE_CASE}}`. Não-populados viram string vazia (fail safe).
"""
from __future__ import annotations

import html
import re
import shutil
from pathlib import Path
from typing import Any


TEMPLATE_VERSION_DEFAULT = "v1.0"
BRANDBOOK_YEAR_DEFAULT = 2026


# ---------------------------------------------------------------------------
# helpers de rendering
# ---------------------------------------------------------------------------

def render_page(template_content: str, variables: dict[str, Any]) -> str:
    """Substitui `{{VAR}}` em template_content usando variables.

    Variáveis não populadas viram string vazia. Valores `None` → vazio.
    """
    output = template_content
    for key, value in variables.items():
        output = output.replace(f"{{{{{key}}}}}", "" if value is None else str(value))
    return re.sub(r"\{\{[A-Z0-9_]+\}\}", "", output)


def calculate_contrast_ink(hex_color: str) -> str:
    """WCAG-style: retorna '#FAF9F6' (claro) se o fundo é escuro, '#0A0A0A' caso contrário."""
    hex_clean = hex_color.lstrip("#")
    r = int(hex_clean[0:2], 16) / 255
    g = int(hex_clean[2:4], 16) / 255
    b = int(hex_clean[4:6], 16) / 255

    def _linearize(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    luminance = 0.2126 * _linearize(r) + 0.7152 * _linearize(g) + 0.0722 * _linearize(b)
    return "#FAF9F6" if luminance < 0.5 else "#0A0A0A"


def _hex_to_rgb_str(hex_color: str) -> str:
    h = hex_color.lstrip("#")
    return f"{int(h[0:2], 16)} · {int(h[2:4], 16)} · {int(h[4:6], 16)}"


def _pad(n: int) -> str:
    return f"{n:03d}"


def _esc(s: str | None) -> str:
    return html.escape(s, quote=True) if s else ""


_STRONG_RE = re.compile(r"\*\*(.+?)\*\*", re.DOTALL)
_EM_RE = re.compile(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", re.DOTALL)


def _inline_markdown(text: str) -> str:
    """Converte **x** e *x* em <strong>/<em>, preservando escape do resto.

    Usa tokens-sentinela para sobreviver ao `html.escape`.
    """
    strong_slots: list[str] = []
    em_slots: list[str] = []

    def _stash_strong(m: re.Match[str]) -> str:
        strong_slots.append(m.group(1))
        return f"\x00STRONG{len(strong_slots) - 1}\x00"

    def _stash_em(m: re.Match[str]) -> str:
        em_slots.append(m.group(1))
        return f"\x00EM{len(em_slots) - 1}\x00"

    masked = _STRONG_RE.sub(_stash_strong, text)
    masked = _EM_RE.sub(_stash_em, masked)
    escaped = html.escape(masked)

    for i, content in enumerate(strong_slots):
        escaped = escaped.replace(f"\x00STRONG{i}\x00", f"<strong>{html.escape(content)}</strong>")
    for i, content in enumerate(em_slots):
        escaped = escaped.replace(f"\x00EM{i}\x00", f"<em>{html.escape(content)}</em>")
    return escaped


def _paragraphize(text: str) -> str:
    """Converte texto (blocos separados por linha em branco) em <p>s.

    Suporta **negrito** e *itálico* inline.
    """
    if not text:
        return ""
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text.strip()) if p.strip()]
    return "\n".join(f"<p>{_inline_markdown(p)}</p>" for p in paragraphs)


# ---------------------------------------------------------------------------
# planner — decide quais páginas entram
# ---------------------------------------------------------------------------

def _is_excluded(code: str, excludes: list[str]) -> bool:
    """Match tanto no código completo (ex: '3.4') quanto no macro ('5')."""
    if not excludes:
        return False
    if code in excludes:
        return True
    macro = code.split(".", 1)[0]
    return macro in excludes


def build_plan(data: dict[str, Any], logo_assets: dict[str, Any],
               mockups: list[dict[str, Any]], graphics: list[Path]) -> list[dict[str, Any]]:
    """Devolve lista ordenada de especificações de página.

    Cada item: {'type': str, 'section': '01', 'section_title': 'A MARCA',
                'subsection': '1.3', 'subsection_title': 'Valores', ...dados}.
    """
    overrides = data.get("overrides", {"exclude": [], "include": []})
    excludes = overrides.get("exclude", [])
    pages: list[dict[str, Any]] = []

    # Capa + sumário são sempre inseridos; TOC é preenchido no final.
    pages.append({"type": "cover", "section": "00", "section_title": "CAPA"})
    pages.append({"type": "toc", "section": "00", "section_title": "SUMÁRIO"})

    # ---- 01 A Marca ------------------------------------------------------
    has_pmv = any(data.get(k) for k in ("purpose", "mission", "vision"))
    has_values = len(data.get("values") or []) >= 2
    has_voice = bool(data.get("voice"))
    has_manifesto = data.get("manifesto") and len(data["manifesto"].split()) > 50

    if any([data.get("about"), has_pmv, has_values, has_voice, has_manifesto]):
        pages.append({
            "type": "section-divider", "section": "01", "section_title": "A MARCA",
            "description": "Quem somos, no que acreditamos e como falamos.",
        })
        if data.get("about") and not _is_excluded("1.1", excludes):
            pages.append({
                "type": "content-text", "layout": "prose",
                "section": "01", "section_title": "A MARCA",
                "subsection": "1.1", "subsection_title": "Sobre a marca",
                "content_title": "Sobre a marca",
                "content_description": "Um retrato curto de quem somos e do que fazemos.",
                "body_text": data["about"],
            })
        if has_pmv and not _is_excluded("1.2", excludes):
            pmv_parts = []
            if data.get("purpose"):
                pmv_parts.append(f"**Propósito.** {data['purpose']}")
            if data.get("mission"):
                pmv_parts.append(f"**Missão.** {data['mission']}")
            if data.get("vision"):
                pmv_parts.append(f"**Visão.** {data['vision']}")
            pages.append({
                "type": "content-text", "layout": "prose",
                "section": "01", "section_title": "A MARCA",
                "subsection": "1.2", "subsection_title": "Propósito, Missão, Visão",
                "content_title": "Por que existimos",
                "content_description": "Propósito, missão e visão que orientam cada decisão da marca.",
                "body_text": "\n\n".join(pmv_parts),
            })
        if has_values and not _is_excluded("1.3", excludes):
            pages.append({
                "type": "content-text", "layout": "list",
                "section": "01", "section_title": "A MARCA",
                "subsection": "1.3", "subsection_title": "Valores",
                "content_title": "Valores",
                "content_description": "Princípios não-negociáveis que guiam o dia a dia.",
                "values": data["values"],
            })
        if has_voice and not _is_excluded("1.4", excludes):
            pages.append({
                "type": "content-text", "layout": "prose",
                "section": "01", "section_title": "A MARCA",
                "subsection": "1.4", "subsection_title": "Personalidade e tom de voz",
                "content_title": "Como falamos",
                "content_description": "A personalidade da marca traduzida em tom e atitude.",
                "body_text": data["voice"],
            })
        if has_manifesto and not _is_excluded("1.5", excludes):
            pages.append({
                "type": "content-text", "layout": "prose",
                "section": "01", "section_title": "A MARCA",
                "subsection": "1.5", "subsection_title": "Manifesto",
                "content_title": "Manifesto",
                "content_description": "Uma declaração sobre o que defendemos — e por quê.",
                "body_text": data["manifesto"],
            })

    # ---- 02 Logotipo -----------------------------------------------------
    if logo_assets.get("principal"):
        pages.append({
            "type": "section-divider", "section": "02", "section_title": "LOGOTIPO",
            "description": "As versões oficiais do logo e suas regras de uso.",
        })
        if data.get("logo", {}).get("concept") and not _is_excluded("2.1", excludes):
            pages.append({
                "type": "logo-presentation",
                "section": "02", "section_title": "LOGOTIPO",
                "subsection": "2.1", "subsection_title": "Conceito do logo",
                "logo_title": "Conceito",
                "logo_description": data["logo"]["concept"],
                "version_label": "Principal",
            })
        if not _is_excluded("2.2", excludes):
            pages.append({
                "type": "logo-presentation",
                "section": "02", "section_title": "LOGOTIPO",
                "subsection": "2.2", "subsection_title": "Versão principal",
                "logo_title": "Versão principal",
                "logo_description": "A versão oficial. Use esta em toda comunicação sempre que houver espaço e contraste adequados.",
                "version_label": "Principal",
            })
        variations = [slot for slot in ("principal", "horizontal", "vertical", "simbolo")
                      if logo_assets.get(slot)]
        if len(variations) >= 2 and not _is_excluded("2.3", excludes):
            pages.append({
                "type": "logo-variations",
                "section": "02", "section_title": "LOGOTIPO",
                "subsection": "2.3", "subsection_title": "Variações",
                "variations_list": variations,
            })
        if logo_assets.get("construcao") and not _is_excluded("2.4", excludes):
            pages.append({
                "type": "logo-construction",
                "section": "02", "section_title": "LOGOTIPO",
                "subsection": "2.4", "subsection_title": "Construção / grade",
                "logo_title": "Construção",
                "logo_description": "A malha de construção garante a proporção correta do logotipo em qualquer redesenho ou reprodução.",
            })
        if not _is_excluded("2.5", excludes):
            pages.append({
                "type": "logo-clearspace",
                "section": "02", "section_title": "LOGOTIPO",
                "subsection": "2.5", "subsection_title": "Área de proteção",
                "clearspace_description": data.get("logo", {}).get("clearspace")
                    or "Mantenha um espaço livre em torno do logotipo para preservar sua legibilidade e respiração visual.",
            })
        if not _is_excluded("2.6", excludes):
            pages.append({
                "type": "logo-min-size",
                "section": "02", "section_title": "LOGOTIPO",
                "subsection": "2.6", "subsection_title": "Redução mínima",
                "min_digital": data.get("logo", {}).get("min_size_digital") or "80px",
                "min_print": data.get("logo", {}).get("min_size_print") or "15mm",
            })
        if not _is_excluded("2.7", excludes):
            pages.append({
                "type": "logo-monochrome",
                "section": "02", "section_title": "LOGOTIPO",
                "subsection": "2.7", "subsection_title": "Monocromático",
            })
        if not _is_excluded("2.8", excludes):
            pages.append({
                "type": "logo-backgrounds",
                "section": "02", "section_title": "LOGOTIPO",
                "subsection": "2.8", "subsection_title": "Usos sobre fundos",
            })
        if not _is_excluded("2.10", excludes):
            pages.append({
                "type": "logo-misuse",
                "section": "02", "section_title": "LOGOTIPO",
                "subsection": "2.10", "subsection_title": "Usos incorretos",
            })

    # ---- 03 Cores --------------------------------------------------------
    colors = data.get("colors", {})
    has_colors = any(colors.get(k) for k in ("principal", "acento", "neutras"))
    if has_colors:
        pages.append({
            "type": "section-divider", "section": "03", "section_title": "CORES",
            "description": "A paleta que dá identidade cromática à marca e suas regras de uso.",
        })
        if not _is_excluded("3.1", excludes):
            pages.append({
                "type": "color-palette-unified",
                "section": "03", "section_title": "CORES",
                "subsection": "3.1", "subsection_title": "Paleta de cores",
                "palette_title": "Paleta de cores",
                "palette_description": "O sistema cromático da marca. Cada cor tem papel definido — use-as conforme a hierarquia indicada.",
                "colors_principal": colors.get("principal", []),
                "colors_acento": colors.get("acento", []),
                "colors_neutras": colors.get("neutras", []),
            })

    # ---- 04 Tipografia ---------------------------------------------------
    fonts = data.get("fonts", {})
    if fonts.get("principal"):
        pages.append({
            "type": "section-divider", "section": "04", "section_title": "TIPOGRAFIA",
            "description": "Hierarquia e personalidade da palavra escrita.",
        })
        if fonts.get("secundaria") and not _is_excluded("4.1", excludes):
            # Com duas fontes: página de comparação lado a lado como abertura
            pages.append({
                "type": "typography-pair",
                "section": "04", "section_title": "TIPOGRAFIA",
                "subsection": "4.1", "subsection_title": "Sistema tipográfico",
                "font_primary": fonts["principal"],
                "font_secondary": fonts["secundaria"],
            })
        if not _is_excluded("4.1" if not fonts.get("secundaria") else "4.2", excludes):
            sub = "4.1" if not fonts.get("secundaria") else "4.2"
            pages.append({
                "type": "typography-primary",
                "section": "04", "section_title": "TIPOGRAFIA",
                "subsection": sub, "subsection_title": "Tipografia principal",
                "font": fonts["principal"],
            })
        if fonts.get("secundaria") and not _is_excluded("4.3", excludes):
            pages.append({
                "type": "typography-primary",
                "section": "04", "section_title": "TIPOGRAFIA",
                "subsection": "4.3", "subsection_title": "Tipografia secundária",
                "font": fonts["secundaria"],
            })

    # ---- 05 Elementos Gráficos ------------------------------------------
    if graphics and not _is_excluded("5", excludes):
        pages.append({
            "type": "section-divider", "section": "05", "section_title": "ELEMENTOS GRÁFICOS",
            "description": "Padrões e grafismos que compõem o sistema visual da marca.",
        })
        pages.append({
            "type": "graphics-grid",
            "section": "05", "section_title": "ELEMENTOS GRÁFICOS",
            "subsection": "5.1", "subsection_title": "Padrões",
            "graphics_list": graphics,
        })

    # ---- 06 Aplicações ---------------------------------------------------
    if mockups and not _is_excluded("6", excludes):
        pages.append({
            "type": "section-divider", "section": "06", "section_title": "APLICAÇÕES",
            "description": "A marca em vida real: mockups e aplicações de referência.",
        })
        brand_kit = next((m for m in mockups if m.get("is_brand_kit")), None)
        regular = [m for m in mockups if not m.get("is_brand_kit")]

        if brand_kit and not _is_excluded("6.0", excludes):
            pages.append({
                "type": "brand-kit-hero",
                "section": "06", "section_title": "APLICAÇÕES",
                "subsection": "6.0", "subsection_title": "Brand Kit",
                "mockup_filename": brand_kit["filename"],
                "kit_title": "A marca em contexto",
            })

        by_cat: dict[str, list[dict[str, Any]]] = {}
        for mk in regular:
            by_cat.setdefault(mk["category"], []).append(mk)
        cat_order = [
            ("digital",       "6.1", "Digital"),
            ("papelaria",     "6.2", "Papelaria"),
            ("sinalizacao",   "6.3", "Sinalização"),
            ("merchandising", "6.4", "Merchandising"),
            ("outros",        "6.5", "Outras aplicações"),
        ]
        for key, sub, title in cat_order:
            items = by_cat.get(key)
            if not items or _is_excluded(sub, excludes):
                continue
            for mk in items:
                pages.append({
                    "type": "application-single",
                    "section": "06", "section_title": "APLICAÇÕES",
                    "subsection": sub, "subsection_title": title,
                    "mockup_filename": mk["filename"],
                    "mockup_label": mk["label"],
                    "mockup_context": mk.get("context") or title,
                })

    # ---- 07 Encerramento -------------------------------------------------
    pages.append({
        "type": "section-divider", "section": "07", "section_title": "ENCERRAMENTO",
        "description": "Obrigado. Este brandbook é vivo — evolui com a marca.",
    })
    pages.append({
        "type": "content-text", "layout": "prose",
        "section": "07", "section_title": "ENCERRAMENTO",
        "subsection": "7.1", "subsection_title": "Contato e créditos",
        "content_title": "Contato",
        "content_description": "Este manual é a referência oficial da identidade visual da marca.",
        "body_text": f"Brandbook {data.get('brand_name', '')} — produzido com a skill brandbook-creator.\n\nDúvidas ou atualizações de identidade: consulte a equipe responsável pela marca.",
    })

    # numera as páginas
    for idx, p in enumerate(pages, start=1):
        p["page_number"] = idx
    return pages


# ---------------------------------------------------------------------------
# rendering de cada tipo de página
# ---------------------------------------------------------------------------

class Composer:
    def __init__(self, template_dir: Path, data: dict[str, Any], logo_assets: dict[str, Any],
                 output_dir: Path, version: str = TEMPLATE_VERSION_DEFAULT,
                 year: int = BRANDBOOK_YEAR_DEFAULT):
        self.template_dir = template_dir
        self.data = data
        self.logo = logo_assets
        self.output_dir = output_dir
        self.brand_name = data.get("brand_name") or "MARCA"
        self.version = version
        self.year = year
        self._cache: dict[str, str] = {}

    # ---- I/O ----
    def _tpl(self, name: str) -> str:
        if name not in self._cache:
            raw = (self.template_dir / "pages" / f"{name}.html").read_text(encoding="utf-8")
            # Remove comentários-guia dos templates (documentam o formato, não são conteúdo)
            cleaned = re.sub(r"<!--[\s\S]*?-->\s*", "", raw)
            self._cache[name] = cleaned
        return self._cache[name]

    def _common(self, page: dict[str, Any]) -> dict[str, Any]:
        """Variáveis globais de chrome usadas em quase toda página."""
        return {
            "BRAND_NAME": self.brand_name,
            "YEAR": str(self.year),
            "VERSION": self.version,
            "LANG": "pt-BR",
            "PAGE_NUMBER": page["page_number"],
            "PAGE_NUMBER_PADDED": _pad(page["page_number"]),
            "SECTION_NUMBER": page.get("section", ""),
            "SECTION_TITLE": page.get("section_title", ""),
            "SUBSECTION_NUMBER": page.get("subsection", ""),
            "SUBSECTION_TITLE": page.get("subsection_title", ""),
        }

    def _logo_tag(self, slot: str, mono_color: str | None = None) -> str:
        """Retorna o logo do slot, já resolvido pelo fallback chain.

        - SVGs são SEMPRE inlinados — `<img src>` impede que `currentColor`
          herde da página; inline permite que o CSS do contexto controle a cor.
        - Com `mono_color`, normaliza fills/strokes para currentColor e fixa
          a cor via `style` (cobre fundo de marca, capa, monocromático, etc.).
        - Sem `mono_color`, o SVG é preservado como o designer entregou.
        - PNG/JPG continuam como `<img>`.
        """
        fallbacks = {
            "principal":     ["principal", "horizontal", "vertical", "simbolo"],
            "horizontal":    ["horizontal", "principal"],
            "vertical":      ["vertical", "principal"],
            "simbolo":       ["simbolo", "principal"],
            "monocromatica": ["monocromatica", "principal"],
            "branca":        ["monocromatica", "principal"],
            "construcao":    ["construcao", "principal"],
        }
        chain = fallbacks.get(slot, [slot])
        src_path = next((self.logo[c] for c in chain if self.logo.get(c)), None)
        if not src_path:
            return f'<span class="logo-placeholder">{self.brand_name}</span>'

        if src_path.suffix.lower() == ".svg":
            svg = src_path.read_text(encoding="utf-8")
            if mono_color:
                svg = _force_svg_color(svg, mono_color)
            # Garante que o SVG preencha o container pai
            svg = re.sub(r'\s+width="[^"]*"', '', svg, count=1)
            svg = re.sub(r'\s+height="[^"]*"', '', svg, count=1)
            svg = re.sub(r'(<svg\b)', r'\1 width="100%" height="100%"', svg, count=1)
            return svg

        asset_path = f"assets/{src_path.name}"
        return f'<img src="{asset_path}" alt="Logo {html.escape(self.brand_name)}">'

    # ---- por tipo de página ----
    def render(self, page: dict[str, Any]) -> str:
        typ = page["type"]
        method = getattr(self, f"_render_{typ.replace('-', '_')}")
        return method(page)

    def _render_cover(self, page: dict[str, Any]) -> str:
        return render_page(self._tpl("cover"), {
            **self._common(page),
            "LOGO_WHITE": self._logo_tag("principal", mono_color="#FFFFFF"),
            "TAGLINE": _esc(self.data.get("tagline") or ""),
        })

    def _render_toc(self, page: dict[str, Any]) -> str:
        return render_page(self._tpl("toc"), {
            **self._common(page),
            "TOC_DESCRIPTION": "Mapa das seções deste brandbook e onde cada uma começa.",
            "TOC_ENTRIES": self._toc_entries_html,
        })

    def _render_section_divider(self, page: dict[str, Any]) -> str:
        subs = [p for p in self._all_pages
                if p.get("section") == page["section"] and p["type"] != "section-divider"]
        sub_codes = sorted({p.get("subsection") for p in subs if p.get("subsection")})
        if sub_codes:
            section_range = f"{sub_codes[0]} → {sub_codes[-1]} · {len(subs)} página{'s' if len(subs) != 1 else ''}"
        else:
            section_range = f"{len(subs)} página{'s' if len(subs) != 1 else ''}"
        return render_page(self._tpl("section-divider"), {
            **self._common(page),
            "SECTION_DESCRIPTION": _esc(page.get("description", "")),
            "SECTION_RANGE": section_range,
        })

    def _render_content_text(self, page: dict[str, Any]) -> str:
        if page.get("layout") == "list":
            items = page.get("values", [])
            rows = "\n".join(
                f'<div class="text-list-item">'
                f'<span class="num">{_pad(i+1)[-2:]}</span>'
                f'<div><div class="name">{_esc(v["name"])}</div>'
                f'<div class="desc">{_esc(v["description"])}</div></div></div>'
                for i, v in enumerate(items)
            )
            body = f'<div class="text-list">{rows}</div>'
        else:
            body = f'<div class="text-prose">{_paragraphize(page.get("body_text") or "")}</div>'

        return render_page(self._tpl("content-text"), {
            **self._common(page),
            "CONTENT_TITLE": _esc(page.get("content_title")),
            "CONTENT_DESCRIPTION": _esc(page.get("content_description")),
            "CONTENT_BODY": body,
        })

    def _render_logo_presentation(self, page: dict[str, Any]) -> str:
        return render_page(self._tpl("logo-presentation"), {
            **self._common(page),
            "LOGO_TITLE": _esc(page.get("logo_title")),
            "LOGO_DESCRIPTION": _esc(page.get("logo_description")),
            "LOGO_VERSION_LABEL": _esc(page.get("version_label") or "Principal"),
            "LOGO_MAIN": self._logo_tag("principal"),
        })

    def _render_logo_construction(self, page: dict[str, Any]) -> str:
        return render_page(self._tpl("logo-construction"), {
            **self._common(page),
            "LOGO_TITLE": _esc(page.get("logo_title")),
            "LOGO_DESCRIPTION": _esc(page.get("logo_description")),
            "LOGO_CONSTRUCTION": self._logo_tag("construcao"),
        })

    def _render_logo_variations(self, page: dict[str, Any]) -> str:
        variations = page["variations_list"]
        grid_class = "cols-2" if len(variations) <= 4 else ("cols-3" if len(variations) <= 6 else "cols-4")
        label_map = {
            "principal":  "Principal",
            "horizontal": "Horizontal",
            "vertical":   "Vertical",
            "simbolo":    "Símbolo / Monograma",
        }
        cells = []
        for slot in variations:
            label = label_map.get(slot, slot.title())
            cells.append(
                f'<div class="logo-var-cell">'
                f'{self._logo_tag(slot)}'
                f'<span class="cell-label">{label}</span></div>'
            )
        return render_page(self._tpl("logo-variations"), {
            **self._common(page),
            "VARIATIONS_DESCRIPTION": "Versões aprovadas do logotipo. Escolha a que melhor se adapta ao formato e contexto.",
            "VARIATIONS_GRID_CLASS": grid_class,
            "VARIATION_CELLS": "\n".join(cells),
        })

    def _render_logo_clearspace(self, page: dict[str, Any]) -> str:
        logo_data = self.data.get("logo", {})
        return render_page(self._tpl("logo-clearspace"), {
            **self._common(page),
            "LOGO_MAIN": self._logo_tag("principal"),
            "CLEARSPACE_DESCRIPTION": _esc(
                page.get("clearspace_description")
                or logo_data.get("clearspace")
                or "Mantenha espaço livre em torno do logotipo equivalente à altura do símbolo (X) em todos os lados."
            ),
            "CLEARSPACE_UNIT": "X",
            "CLEARSPACE_REFERENCE": _esc(logo_data.get("clearspace_reference") or "Altura do símbolo"),
            "CLEARSPACE_DIGITAL": _esc(logo_data.get("clearspace_digital") or "20px mínimo"),
            "CLEARSPACE_PRINT": _esc(logo_data.get("clearspace_print") or "5mm mínimo"),
        })

    def _render_logo_min_size(self, page: dict[str, Any]) -> str:
        return render_page(self._tpl("logo-min-size"), {
            **self._common(page),
            "LOGO_MAIN": self._logo_tag("principal"),
            "MIN_SIZE_DESCRIPTION": "Abaixo destes valores, o logotipo perde legibilidade. Não reduza além do mínimo recomendado.",
            "MIN_SIZE_DIGITAL": _esc(page["min_digital"]),
            "MIN_SIZE_PRINT": _esc(page["min_print"]),
        })

    def _render_logo_monochrome(self, page: dict[str, Any]) -> str:
        return render_page(self._tpl("logo-monochrome"), {
            **self._common(page),
            "MONO_DESCRIPTION": "Versões monocromáticas para situações de uma só cor, contraste forte, ou aplicação sobre cores da marca.",
            "LOGO_BLACK": self._logo_tag("principal", mono_color="#0A0A0A"),
            "LOGO_WHITE": self._logo_tag("principal", mono_color="#FFFFFF"),
        })

    def _render_logo_backgrounds(self, page: dict[str, Any]) -> str:
        cells = [
            ('<div class="logo-bg-cell light">{logo}<span class="cell-label">Fundo claro</span></div>',
             self._logo_tag("principal")),
            ('<div class="logo-bg-cell muted">{logo}<span class="cell-label">Fundo neutro</span></div>',
             self._logo_tag("principal")),
            ('<div class="logo-bg-cell brand">{logo}<span class="cell-label on-dark">Sobre cor da marca</span></div>',
             self._logo_tag("principal", mono_color="#FFFFFF")),
            ('<div class="logo-bg-cell dark">{logo}<span class="cell-label on-dark">Fundo escuro</span></div>',
             self._logo_tag("principal", mono_color="#FFFFFF")),
        ]
        cells_html = "\n".join(tpl.format(logo=logo) for tpl, logo in cells)
        return render_page(self._tpl("logo-backgrounds"), {
            **self._common(page),
            "BACKGROUNDS_DESCRIPTION": "O logotipo deve manter contraste legível em qualquer contexto de fundo.",
            "BACKGROUNDS_GRID_CLASS": "cols-2",
            "BACKGROUND_CELLS": cells_html,
        })

    def _render_logo_misuse(self, page: dict[str, Any]) -> str:
        return render_page(self._tpl("logo-misuse"), {
            **self._common(page),
            "MISUSE_DESCRIPTION": "Evite estas aplicações. Elas comprometem a integridade visual e a legibilidade da marca.",
            "LOGO_MAIN": self._logo_tag("principal"),
            "LOGO_WHITE": self._logo_tag("principal", mono_color="#FFFFFF"),
        })

    def _render_color_palette(self, page: dict[str, Any]) -> str:
        colors = page["colors_list"]
        legend_rows = []
        swatch_blocks = []
        for c in colors:
            hex_ = c["hex"]
            ink = calculate_contrast_ink(hex_)
            light_class = " light" if ink == "#0A0A0A" else ""
            role = (page["subsection_title"] or "").upper()
            legend_rows.append(
                f'<div class="legend-row">'
                f'<span class="dot" style="background:{hex_}"></span>'
                f'<span class="name">{_esc(c["name"])} · {_esc(role)}</span>'
                f'<span class="hex">{hex_}</span></div>'
            )
            rgb = c.get("rgb") or _hex_to_rgb_str(hex_)
            cmyk = c.get("cmyk") or "—"
            pantone = c.get("pantone") or "—"
            large_class = " large" if len(colors) == 1 else ""
            swatch_blocks.append(
                f'<div class="swatch{large_class}{light_class}" style="background:{hex_}">'
                f'<div><div class="role">{_esc(role)}</div>'
                f'<div class="name">{_esc(c["name"])}</div></div>'
                f'<div class="codes">'
                f'<div class="row"><span class="k">HEX</span><span>{hex_}</span></div>'
                f'<div class="row"><span class="k">RGB</span><span>{_esc(rgb)}</span></div>'
                f'<div class="row"><span class="k">CMYK</span><span>{_esc(cmyk)}</span></div>'
                f'<div class="row"><span class="k">PANTONE</span><span>{_esc(pantone)}</span></div>'
                f'</div></div>'
            )
        return render_page(self._tpl("color-palette"), {
            **self._common(page),
            "PALETTE_TITLE": _esc(page["palette_title"]),
            "PALETTE_DESCRIPTION": _esc(page["palette_description"]),
            "LEGEND_ROWS": "\n".join(legend_rows),
            "SWATCH_BLOCKS": "\n".join(swatch_blocks),
        })

    def _render_color_palette_unified(self, page: dict[str, Any]) -> str:
        def _swatch(c: dict, extra_class: str, role_label: str) -> str:
            hex_ = c["hex"]
            ink = calculate_contrast_ink(hex_)
            light_cls = " light" if ink == "#0A0A0A" else ""
            rgb = c.get("rgb") or _hex_to_rgb_str(hex_)
            cmyk = c.get("cmyk") or "—"
            pantone = c.get("pantone") or "—"
            return (
                f'<div class="swatch {extra_class}{light_cls}" style="background:{hex_}">'
                f'<div><div class="role">{_esc(role_label)}</div>'
                f'<div class="name">{_esc(c["name"])}</div></div>'
                f'<div class="codes">'
                f'<div class="row"><span class="k">HEX</span><span>{hex_}</span></div>'
                f'<div class="row"><span class="k">RGB</span><span>{_esc(rgb)}</span></div>'
                f'<div class="row"><span class="k">CMYK</span><span>{_esc(cmyk)}</span></div>'
                f'<div class="row"><span class="k">PANTONE</span><span>{_esc(pantone)}</span></div>'
                f'</div></div>'
            )

        def _legend(c: dict, role_label: str) -> str:
            return (
                f'<div class="legend-row">'
                f'<span class="dot" style="background:{c["hex"]}"></span>'
                f'<span class="name">{_esc(c["name"])} · {_esc(role_label)}</span>'
                f'<span class="hex">{c["hex"]}</span></div>'
            )

        principals = page.get("colors_principal") or []
        acentos = page.get("colors_acento") or []
        neutras = page.get("colors_neutras") or []

        legend_rows = (
            [_legend(c, "Principal") for c in principals]
            + [_legend(c, "Acento") for c in acentos]
            + [_legend(c, "Neutro") for c in neutras]
        )

        swatch_principal = "\n".join(_swatch(c, "swatch-principal", "PRINCIPAL") for c in principals)
        swatch_acento = "\n".join(_swatch(c, "swatch-acento", "ACENTO") for c in acentos)
        swatches_neutras = "\n".join(_swatch(c, "swatch-neutro", "NEUTRO") for c in neutras)

        return render_page(self._tpl("color-palette-unified"), {
            **self._common(page),
            "PALETTE_TITLE": _esc(page.get("palette_title") or "Paleta de cores"),
            "PALETTE_DESCRIPTION": _esc(page.get("palette_description") or ""),
            "LEGEND_ROWS": "\n".join(legend_rows),
            "SWATCH_PRINCIPAL": swatch_principal,
            "SWATCH_ACENTO": swatch_acento,
            "SWATCHES_NEUTRAS": swatches_neutras,
        })

    def _render_typography_pair(self, page: dict[str, Any]) -> str:
        pf = page["font_primary"]
        sf = page["font_secondary"]
        p_family = pf.get("family") or "Inter"
        s_family = sf.get("family") or "Inter"
        p_stack = f"'{p_family}', system-ui, sans-serif"
        s_stack = f"'{s_family}', system-ui, sans-serif"
        return render_page(self._tpl("typography-pair"), {
            **self._common(page),
            "FONT_PRIMARY_ROLE": "Tipografia Principal",
            "FONT_PRIMARY_STACK": p_stack,
            "FONT_PRIMARY_FAMILY": _esc(p_family),
            "FONT_PRIMARY_USAGE": _esc(pf.get("usage") or "Títulos, display e hierarquia principal."),
            "FONT_PRIMARY_WEIGHTS": _esc(", ".join(pf.get("weights") or ["400", "700"])),
            "FONT_PRIMARY_LICENSE": _esc(pf.get("license") or "—"),
            "FONT_SECONDARY_ROLE": "Tipografia Secundária",
            "FONT_SECONDARY_STACK": s_stack,
            "FONT_SECONDARY_FAMILY": _esc(s_family),
            "FONT_SECONDARY_USAGE": _esc(sf.get("usage") or "Corpo de texto e leituras longas."),
            "FONT_SECONDARY_WEIGHTS": _esc(", ".join(sf.get("weights") or ["400", "700"])),
            "FONT_SECONDARY_LICENSE": _esc(sf.get("license") or "—"),
        })

    def _render_brand_kit_hero(self, page: dict[str, Any]) -> str:
        return render_page(self._tpl("brand-kit-hero"), {
            **self._common(page),
            "BRAND_KIT_FILENAME": _esc(page["mockup_filename"]),
            "BRAND_KIT_TITLE": _esc(page.get("kit_title") or "A marca em contexto"),
        })

    def _render_graphics_grid(self, page: dict[str, Any]) -> str:
        graphics = page.get("graphics_list", [])
        cells = []
        for i, g in enumerate(graphics[:8], start=1):
            label = g.stem.replace("-", " ").replace("_", " ").title()
            cells.append(
                f'<div class="graphics-cell">'
                f'<img src="assets/{g.name}" alt="{_esc(label)}">'
                f'<span class="graphics-cell-label">{_esc(label)}</span>'
                f'</div>'
            )
        return render_page(self._tpl("graphics-grid"), {
            **self._common(page),
            "GRAPHICS_TITLE": "Padrões",
            "GRAPHICS_DESCRIPTION": "Elementos gráficos que compõem o sistema visual da marca. Aplicáveis em fundos, materiais e comunicações.",
            "GRAPHICS_CELLS": "\n".join(cells),
        })

    def _render_typography_primary(self, page: dict[str, Any]) -> str:
        font = page["font"]
        family = font.get("family") or "Inter"
        weights = font.get("weights") or ["400", "700"]
        source = font.get("source") or "—"
        license_ = font.get("license") or "—"
        return render_page(self._tpl("typography-primary"), {
            **self._common(page),
            "FONT_FAMILY": _esc(family),
            "FONT_DESCRIPTION": _esc(font.get("usage") or "Fonte principal da marca. Use em todos os títulos, subtítulos e corpos de texto."),
            "FONT_WEIGHTS": _esc(", ".join(weights)),
            "FONT_LICENSE": _esc(license_),
            "FONT_SOURCE": _esc(source),
            "HIERARCHY_DISPLAY_SAMPLE": _esc(self.brand_name),
            "HIERARCHY_DISPLAY_META": f"Display · {weights[-1]} · 96/92",
            "HIERARCHY_H1_SAMPLE": "Título de página",
            "HIERARCHY_H1_META": f"H1 · {weights[-1]} · 48/52",
            "HIERARCHY_H2_SAMPLE": "Subtítulo de seção",
            "HIERARCHY_H2_META": f"H2 · {weights[min(1, len(weights)-1)]} · 32/38",
            "HIERARCHY_BODY_SAMPLE": "Corpo de texto em parágrafo longo, com ritmo adequado para leitura contínua.",
            "HIERARCHY_BODY_META": f"Body · {weights[0]} · 16/24",
        })

    def _render_application_single(self, page: dict[str, Any]) -> str:
        return render_page(self._tpl("application-single"), {
            **self._common(page),
            "MOCKUP_FILENAME": _esc(page["mockup_filename"]),
            "MOCKUP_LABEL": _esc(page["mockup_label"]),
            "MOCKUP_CONTEXT": _esc(page.get("mockup_context") or page.get("subsection_title") or ""),
        })

    def _render_applications_grid(self, page: dict[str, Any]) -> str:
        mockups = page["mockups"]
        has_hero = any(m.get("is_hero") for m in mockups)
        heroes = [m for m in mockups if m.get("is_hero")]
        regulars = [m for m in mockups if not m.get("is_hero")]
        ordered = heroes + regulars
        n = len(ordered)
        if has_hero:
            grid_class = "count-hero"
        else:
            grid_class = "count-4" if n <= 4 else ("count-6" if n <= 6 else "count-9")
        cells = []
        for mk in ordered:
            extra = " hero" if mk.get("is_hero") else ""
            cells.append(
                f'<div class="app-cell{extra}">'
                f'<img src="assets/{mk["filename"]}" alt="{_esc(mk["label"])}">'
                f'<span class="label">{_esc(mk["label"])}</span></div>'
            )
        return render_page(self._tpl("applications-grid"), {
            **self._common(page),
            "APPLICATIONS_DESCRIPTION": "Exemplos de aplicação da marca em diferentes contextos e formatos.",
            "APPS_GRID_CLASS": grid_class,
            "APPLICATION_CELLS": "\n".join(cells),
        })

    # ---- utilitário: TOC ----
    def _build_toc_html(self, pages: list[dict[str, Any]]) -> str:
        """Uma linha por seção (macro) + subseções indentadas, com page numbers."""
        rows = []
        seen_secs: set[str] = set()
        SECTION_LABELS = {
            "01": "A Marca",
            "02": "Logotipo",
            "03": "Cores",
            "04": "Tipografia",
            "05": "Elementos Gráficos",
            "06": "Aplicações",
            "07": "Encerramento",
        }
        # Indexa a primeira página de cada subseção por código
        sub_first: dict[str, dict[str, Any]] = {}
        for p in pages:
            sub = p.get("subsection", "")
            if sub and sub not in sub_first:
                sub_first[sub] = p

        for p in pages:
            sec = p.get("section", "")
            if sec in ("00",) or not sec:
                continue
            if p["type"] != "section-divider":
                continue
            if sec in seen_secs:
                continue
            seen_secs.add(sec)
            rows.append(
                f'<div class="toc-entry">'
                f'<span class="number">{sec}</span>'
                f'<span class="title">{SECTION_LABELS.get(sec, p["section_title"].title())}</span>'
                f'<span class="page">{_pad(p["page_number"])}</span>'
                f'</div>'
            )
            # subseções desta seção, em ordem de aparição
            for sp in pages:
                sub = sp.get("subsection", "")
                if not sub or sp.get("section") != sec:
                    continue
                if sub_first.get(sub) is not sp:
                    continue
                rows.append(
                    f'<div class="toc-sub-entry">'
                    f'<span class="number">{sub}</span>'
                    f'<span class="title">{sp.get("subsection_title", "")}</span>'
                    f'<span class="page">{_pad(sp["page_number"])}</span>'
                    f'</div>'
                )
        return "\n".join(rows)


# ---------------------------------------------------------------------------
# SVG recolor
# ---------------------------------------------------------------------------

_SHAPE_TAG_RE = re.compile(r'<(path|circle|rect|polygon|polyline|ellipse|line)\b([^/>]*)(/?)>')


def _force_svg_color(svg: str, color: str) -> str:
    """Força fills/strokes do SVG para `color` (monocromático em qualquer cor).

    Etapas:
      1. Substitui fill/stroke não-"none" por currentColor.
      2. Para shapes sem atributo fill: injeta fill="currentColor" (cobre o caso
         de elementos que dependem do default do browser, p.ex. paths simples).
      3. Para shapes com stroke-width mas sem stroke: injeta stroke="currentColor"
         (caso do logo NORTE — path tinha stroke-width sem stroke explícito).
      4. Seta color via `style=` no root (mais confiável que o attr `color=`).
    """
    svg = re.sub(r'fill="(?!none)[^"]*"', 'fill="currentColor"', svg)
    svg = re.sub(r'stroke="(?!none)[^"]*"', 'stroke="currentColor"', svg)

    def _inject(m: re.Match[str]) -> str:
        tag, attrs, self_close = m.group(1), m.group(2), m.group(3)
        if "fill=" not in attrs:
            attrs = ' fill="currentColor"' + attrs
        if "stroke=" not in attrs and "stroke-width" in attrs:
            attrs = ' stroke="currentColor"' + attrs
        return f"<{tag}{attrs}{self_close}>"

    svg = _SHAPE_TAG_RE.sub(_inject, svg)

    # style tem prioridade sobre attr e cobre mais navegadores
    if "<svg" in svg and 'style="color' not in svg[:240]:
        svg = svg.replace("<svg", f'<svg style="color:{color}"', 1)
    return svg


# ---------------------------------------------------------------------------
# validação de overrides
# ---------------------------------------------------------------------------

_INCLUDE_HINTS: dict[str, str] = {
    "1.1": "about (seção 'Sobre' no briefing)",
    "1.2": "purpose/mission/vision (seção 'Propósito' no briefing)",
    "1.3": "values (seção 'Valores' — mínimo 2 itens)",
    "1.4": "voice (seção 'Tom de voz' no briefing)",
    "1.5": "manifesto (seção 'Manifesto' — mínimo 50 palavras)",
    "2.1": "logo.concept (campo 'Conceito' na seção Logotipo do briefing)",
    "2.3": "logo/horizontal.*, logo/vertical.*, logo/simbolo.* (mínimo 2 variações)",
    "2.4": "logo/construcao.svg (arquivo SVG da malha de construção)",
    "3.1": "colors.principal (seção 'Cores' → 'Principal')",
    "3.2": "colors.acento (seção 'Cores' → 'Secundária' ou 'Acento')",
    "3.3": "colors.neutras (seção 'Cores' → 'Neutras' — mínimo 2 cores)",
    "4.1": "fonts.principal (seção 'Tipografia' → 'Principal')",
    "4.2": "fonts.secundaria (seção 'Tipografia' → 'Secundária')",
    "5":   "grafismos/ (pasta com arquivos de elementos gráficos)",
    "6":   "mockups/ (pasta com arquivos de mockup)",
    "6.0": "mockups/00-brand-kit.* (arquivo de brand kit nomeado com 'brand-kit')",
}


def _warn_unsatisfied_includes(data: dict[str, Any], plan: list[dict[str, Any]]) -> None:
    """Avisa quando override 'Incluir X' foi solicitado mas o dado está faltando."""
    includes = (data.get("overrides") or {}).get("include", [])
    if not includes:
        return
    plan_codes = {p.get("subsection", "") for p in plan} | {p.get("section", "") for p in plan}
    import sys as _sys
    for code in includes:
        macro = code.split(".", 1)[0]
        if code not in plan_codes and macro not in plan_codes:
            hint = _INCLUDE_HINTS.get(code, _INCLUDE_HINTS.get(macro, "dados necessários no briefing/ativos"))
            print(
                f"⚠  Override 'incluir {code}' ignorado — dado ausente.\n"
                f"   Forneça: {hint}",
                file=_sys.stderr,
            )


# ---------------------------------------------------------------------------
# orquestrador público
# ---------------------------------------------------------------------------

def compose_brandbook(project_data: dict[str, Any],
                      template_name: str,
                      output_dir: Path,
                      *,
                      project_path: Path,
                      logo_assets: dict[str, Any],
                      mockups: list[dict[str, Any]],
                      fonts_files: list[Path],
                      graphics: list[Path],
                      template_dir: Path,
                      version: str = TEMPLATE_VERSION_DEFAULT,
                      year: int = BRANDBOOK_YEAR_DEFAULT) -> Path:
    """Gera o brandbook completo em output_dir e retorna o Path do index.html."""
    assets_dir = output_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    # copiar logos (o composer referencia por filename)
    for slot, p in logo_assets.items():
        if isinstance(p, Path) and p.is_file():
            shutil.copy2(p, assets_dir / p.name)

    # copiar mockups
    for mk in mockups:
        shutil.copy2(mk["path"], assets_dir / mk["filename"])

    # copiar grafismos
    for g in graphics:
        shutil.copy2(g, assets_dir / g.name)

    # copiar fontes locais
    if fonts_files:
        fonts_out = assets_dir / "fonts"
        fonts_out.mkdir(exist_ok=True)
        for f in fonts_files:
            shutil.copy2(f, fonts_out / f.name)

    # copiar styles.css
    shutil.copy2(template_dir / "styles.css", assets_dir / "styles.css")

    # gerar tokens.css
    _write_tokens_css(project_data, template_dir, assets_dir / "tokens.css")

    # plano de páginas
    plan = build_plan(project_data, logo_assets, mockups, graphics)

    # avisos: include overrides que não puderam ser satisfeitos por falta de dados
    _warn_unsatisfied_includes(project_data, plan)

    # compor
    composer = Composer(template_dir, project_data, logo_assets, output_dir,
                        version=version, year=year)
    composer._all_pages = plan
    composer._toc_entries_html = composer._build_toc_html(plan)

    pages_html = [composer.render(p) for p in plan]

    # montar shell
    base_html = (template_dir / "base.html").read_text(encoding="utf-8")
    fonts_link, fonts_custom = _build_font_links(project_data.get("fonts", {}), fonts_files)
    final_html = render_page(base_html, {
        "LANG": "pt-BR",
        "BRAND_NAME": project_data.get("brand_name", ""),
        "FONTS_LINK": fonts_link,
        "FONTS_CUSTOM": fonts_custom,
        "PAGES": "\n".join(pages_html),
    })

    index_path = output_dir / "index.html"
    index_path.write_text(final_html, encoding="utf-8")
    return index_path


def _write_tokens_css(data: dict[str, Any], template_dir: Path, out_path: Path) -> None:
    template = (template_dir / "tokens.css.template").read_text(encoding="utf-8")
    colors = data.get("colors", {})
    principal = (colors.get("principal") or [{}])[0]
    accent = (colors.get("acento") or [{}])[0]
    primary_hex = principal.get("hex") or "#1B4332"
    accent_hex = accent.get("hex") or "#BC6C25"
    ink = calculate_contrast_ink(primary_hex)

    fonts = data.get("fonts", {})
    primary_font = (fonts.get("principal") or {}).get("family") or "Inter"
    secondary_font = (fonts.get("secundaria") or {}).get("family")
    display_stack = f"'{primary_font}', system-ui, -apple-system, sans-serif"
    # --font-narrow: fonte condensada para chrome/labels. Usa a secundária do cliente
    # se houver; caso contrário, Barlow Condensed como utilidade editorial.
    if secondary_font:
        narrow_stack = f"'{secondary_font}', 'Barlow Condensed', 'Arial Narrow', sans-serif"
    else:
        narrow_stack = "'Barlow Condensed', 'Arial Narrow', sans-serif"

    rendered = render_page(template, {
        "BRAND_PRIMARY_HEX": primary_hex,
        "BRAND_PRIMARY_INK": ink,
        "BRAND_ACCENT_HEX": accent_hex,
        "FONT_DISPLAY_STACK": display_stack,
        "FONT_BODY_STACK": display_stack,
        "FONT_NARROW_STACK": narrow_stack,
    })
    out_path.write_text(rendered, encoding="utf-8")


def _build_font_links(fonts: dict[str, Any], font_files: list[Path]) -> tuple[str, str]:
    """Retorna (google_fonts_link, custom_font_face_block)."""
    primary = fonts.get("principal") or {}
    secondary = fonts.get("secundaria") or {}

    gf_links = []
    for f in (primary, secondary):
        family = f.get("family")
        source = (f.get("source") or "").lower()
        if family and "google" in source:
            weights = f.get("weights") or ["400", "700"]
            axis = ";".join(sorted(set(weights)))
            gf_family = family.replace(" ", "+")
            gf_links.append(
                f'<link rel="preconnect" href="https://fonts.googleapis.com">\n'
                f'<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
                f'<link href="https://fonts.googleapis.com/css2?family={gf_family}:wght@{axis}&display=swap" rel="stylesheet">'
            )

    # Barlow Condensed como fonte condensada editorial quando o cliente não tem secundária
    if not secondary.get("family"):
        gf_links.append(
            '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
            '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
            '<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@400;500;700&display=swap" rel="stylesheet">'
        )

    custom = ""
    if font_files:
        custom_parts = ["<style>"]
        for f in font_files:
            fmt = {"ttf": "truetype", "otf": "opentype", "woff": "woff", "woff2": "woff2"}.get(f.suffix[1:].lower(), "woff2")
            # usa o nome do arquivo (sem peso) como family provisório
            fam = f.stem.split("-")[0].replace("_", " ")
            custom_parts.append(
                f'@font-face {{\n'
                f'  font-family: "{fam}";\n'
                f'  src: url("assets/fonts/{f.name}") format("{fmt}");\n'
                f'  font-display: swap;\n'
                f'}}'
            )
        custom_parts.append("</style>")
        custom = "\n".join(custom_parts)

    return "\n".join(gf_links), custom
