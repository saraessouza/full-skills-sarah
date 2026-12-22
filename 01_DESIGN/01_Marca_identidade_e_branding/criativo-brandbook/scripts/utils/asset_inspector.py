"""
asset_inspector.py — catalogação de arquivos nas pastas do projeto.

Não faz juízo de valor — só reporta o que existe. As decisões de "seção opcional
entra ou não" ficam em outro lugar (composer/validator).
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any


LOGO_VARIANTS = {
    "principal":     ["principal"],
    "horizontal":    ["horizontal"],
    "vertical":      ["vertical"],
    "simbolo":       ["simbolo", "símbolo"],
    "monocromatica": ["monocromatica", "monocromática", "mono"],
    "construcao":    ["construcao", "construção", "grade", "grid"],
}
LOGO_EXTS = (".svg", ".png")
MOCKUP_EXTS = (".png", ".jpg", ".jpeg", ".webp")
FONT_EXTS = (".woff2", ".woff", ".ttf", ".otf")


def _strip_ext(name: str) -> str:
    return name.rsplit(".", 1)[0].lower()


def inspect_logo_folder(path: Path) -> dict[str, Any]:
    """Retorna dict com cada slot de logo (Path ou None) + listas found/missing."""
    found: dict[str, Path] = {}
    if path.exists() and path.is_dir():
        files = [f for f in path.iterdir() if f.is_file() and f.suffix.lower() in LOGO_EXTS]
        for slot, keywords in LOGO_VARIANTS.items():
            for f in files:
                stem = _strip_ext(f.name)
                if any(kw in stem for kw in keywords):
                    found.setdefault(slot, f)
                    break

    missing = [slot for slot in LOGO_VARIANTS if slot not in found]
    return {
        **{slot: found.get(slot) for slot in LOGO_VARIANTS},
        "found": sorted(found.keys()),
        "missing": missing,
    }


_BRAND_KIT_KEYWORDS = ("brand-kit", "brandkit", "brand_kit", "kit")


def is_brand_kit(stem: str) -> bool:
    """Detecta o mockup hero de brand kit pelo nome do arquivo.

    Convenção: arquivo nomeado '00-brand-kit.*' ou qualquer arquivo cujo stem
    comece com '00' E contenha 'kit' ou 'brand', OU contenha 'brand-kit'/'brandkit'.
    """
    s = stem.lower()
    if any(kw in s for kw in ("brand-kit", "brandkit", "brand_kit")):
        return True
    if re.match(r"^\d{2}[-_]", s):
        prefix_num = int(re.match(r"^(\d+)", s).group(1))
        if prefix_num == 0 and "kit" in s:
            return True
    return False


def is_hero_mockup(stem: str) -> bool:
    """Detecta mockup em modo fotográfico full-bleed para apps-grid.

    Convenção: arquivo contém 'hero' ou 'landscape' no nome (exceto brand-kit).
    Quando presente, o mockup recebe .app-cell.hero e ocupa toda a largura.
    """
    if is_brand_kit(stem):
        return False
    s = stem.lower()
    return "hero" in s or "landscape" in s or "fullbleed" in s or "full-bleed" in s


def categorize_mockup(name: str) -> str:
    """Inferência heurística da categoria de aplicação a partir do filename."""
    n = name.lower()
    digital_kw = ("social", "instagram", "facebook", "twitter", "linkedin", "youtube",
                  "email", "assinatura", "newsletter", "site", "home", "landing", "app",
                  "icone", "ícone", "mobile", "web", "banner")
    papelaria_kw = ("cartao", "cartão", "carta", "envelope", "papel", "timbrado",
                    "folder", "folheto", "pasta")
    sinalizacao_kw = ("placa", "fachada", "sinalizacao", "sinalização", "vitrine",
                      "letreiro", "totem")
    merch_kw = ("camiseta", "caneca", "brinde", "ecobag", "sacola", "boton", "uniforme",
                "boné", "bone", "chaveiro")

    if any(kw in n for kw in digital_kw):
        return "digital"
    if any(kw in n for kw in papelaria_kw):
        return "papelaria"
    if any(kw in n for kw in sinalizacao_kw):
        return "sinalizacao"
    if any(kw in n for kw in merch_kw):
        return "merchandising"
    return "outros"


def _derive_mockup_label(stem: str) -> str:
    """'01-social-instagram' → 'Social Instagram'."""
    s = re.sub(r"^\d+[-_]?", "", stem)
    s = s.replace("-", " ").replace("_", " ")
    return s.strip().title()


def inspect_mockups_folder(path: Path) -> list[dict[str, Any]]:
    """Lista ordenada de mockups com order, name, path, category."""
    if not (path.exists() and path.is_dir()):
        return []

    out: list[dict[str, Any]] = []
    for f in sorted(path.iterdir()):
        if not f.is_file() or f.suffix.lower() not in MOCKUP_EXTS:
            continue
        stem = _strip_ext(f.name)
        m = re.match(r"(\d+)", stem)
        order = int(m.group(1)) if m else 999
        out.append({
            "order": order,
            "filename": f.name,
            "label": _derive_mockup_label(stem),
            "path": f,
            "category": categorize_mockup(stem),
            "is_brand_kit": is_brand_kit(stem),
            "is_hero": is_hero_mockup(stem),
        })
    out.sort(key=lambda x: (x["order"], x["filename"]))
    return out


def inspect_fonts_folder(path: Path) -> list[Path]:
    """Arquivos de fonte encontrados na pasta."""
    if not (path.exists() and path.is_dir()):
        return []
    return sorted(f for f in path.iterdir() if f.is_file() and f.suffix.lower() in FONT_EXTS)


def inspect_graphics_folder(path: Path) -> list[Path]:
    """Assets de grafismos/elementos gráficos (seção 05)."""
    if not (path.exists() and path.is_dir()):
        return []
    return sorted(f for f in path.iterdir() if f.is_file() and f.suffix.lower() in (".svg", ".png"))
