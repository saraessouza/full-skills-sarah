"""
briefing_parser.py — parse do briefing.md em linguagem natural.

Converte o markdown do briefing em uma estrutura de dados tipada. Fail-safe:
campos faltantes viram None ou [], nunca quebram o build. Ambiguidades são
coletadas em `warnings` para serem reportadas na etapa de revisão.

API pública:
    parse_briefing(path: Path) -> dict

Estrutura retornada:
    {
        'brand_name': str | None,
        'tagline': str | None,
        'about': str | None,
        'purpose': str | None,
        'mission': str | None,
        'vision': str | None,
        'values': [{'name': str, 'description': str}],
        'voice': str | None,
        'manifesto': str | None,
        'colors': {
            'principal': [{'name', 'hex', 'rgb', 'cmyk', 'pantone'}],
            'acento':    [...],
            'neutras':   [...],
        },
        'fonts': {
            'principal': {'family', 'weights', 'source', 'license', 'usage'} | None,
            'secundaria': {...} | None,
        },
        'logo': {
            'concept': str | None,
            'variations_mentioned': [str],
            'min_size_digital': str | None,
            'min_size_print': str | None,
            'clearspace': str | None,
        },
        'applications': [{'file': str, 'name': str}],
        'extras': str | None,
        'overrides': {'exclude': [str], 'include': [str]},
        'warnings': [str],
    }
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any


# ----- utilidades internas ----------------------------------------------------

def _split_sections(text: str, level: int) -> list[tuple[str, str]]:
    """Quebra um markdown em blocos [(heading, body)] para o nível informado.

    level=2 → separa por `## `, level=3 → por `### `.
    Heading é retornado sem o prefixo nem o trailing newline.
    """
    prefix = "#" * level + " "
    lines = text.splitlines()
    blocks: list[tuple[str, str]] = []
    current_head: str | None = None
    current_body: list[str] = []
    for line in lines:
        if line.startswith(prefix) and not line.startswith("#" * (level + 1) + " "):
            if current_head is not None:
                blocks.append((current_head, "\n".join(current_body).strip()))
            current_head = line[len(prefix):].strip()
            current_body = []
        else:
            if current_head is not None:
                current_body.append(line)
    if current_head is not None:
        blocks.append((current_head, "\n".join(current_body).strip()))
    return blocks


def _find_section(sections: list[tuple[str, str]], *needles: str) -> str | None:
    """Retorna o body da primeira seção cujo heading (lowercase) contém qualquer needle."""
    for head, body in sections:
        h = head.lower()
        if any(n.lower() in h for n in needles):
            return body
    return None


def _parse_list_items(body: str) -> list[str]:
    """Extrai itens de lista (linhas começando com `- ` ou `* `)."""
    items = []
    for line in body.splitlines():
        s = line.strip()
        if s.startswith("- ") or s.startswith("* "):
            items.append(s[2:].strip())
    return items


def _parse_kv_list(body: str) -> dict[str, str]:
    """Extrai pares `- **Chave**: valor` OU `- Chave: valor` em dict (chave lowercase)."""
    out: dict[str, str] = {}
    for item in _parse_list_items(body):
        m = re.match(r"\*\*([^*]+)\*\*\s*:\s*(.+)", item) or re.match(r"([^:*]+?)\s*:\s*(.+)", item)
        if m:
            key = m.group(1).strip().lower()
            out[key] = m.group(2).strip()
    return out


def _parse_values_list(body: str) -> list[dict[str, str]]:
    """Extrai `- **Nome**: descrição` para a seção de valores."""
    out = []
    for item in _parse_list_items(body):
        m = re.match(r"\*\*([^*]+)\*\*\s*:\s*(.+)", item)
        if m:
            out.append({"name": m.group(1).strip(), "description": m.group(2).strip()})
    return out


def _normalize_hex(raw: str) -> str | None:
    """Normaliza HEX em '#XXXXXX' uppercase. Retorna None se não reconhecer."""
    m = re.search(r"#?([0-9a-fA-F]{6})", raw)
    return "#" + m.group(1).upper() if m else None


def _parse_color_block(name_hint: str, body: str,
                       warnings: list[str] | None = None) -> list[dict[str, Any]]:
    """Interpreta um bloco de cor. Suporta 3 formatos:

    1. Bloco de cor única com atributos separados:
       - **Nome**: Verde
       - **HEX**: #1B4332
       - **RGB**: 27, 67, 50

    2. Lista de múltiplas cores (palette):
       - **Verde escuro**: #1B4332
       - **Verde médio**: #52B788

    3. Formato misto — qualquer item `- Rótulo` que não seja atributo (hex/rgb/cmyk)
       com HEX na mesma linha é capturado como cor separada.

    Quando encontra uma entrada que parece cor mas sem HEX, adiciona aviso.
    """
    kv = _parse_kv_list(body)

    # Atributos reservados de cor única
    RESERVED = {"hex", "rgb", "cmyk", "pantone", "nome", "name"}

    # Detecta se está no formato "cor única com atributos"
    has_explicit_hex = "hex" in kv and _normalize_hex(kv.get("hex", "")) is not None
    non_reserved = {k: v for k, v in kv.items() if k not in RESERVED}

    # Se tem `hex` explícito E os demais campos são todos atributos, é uma única cor
    all_non_reserved_are_hex = all(_normalize_hex(v) for v in non_reserved.values())

    if has_explicit_hex and not (non_reserved and not all_non_reserved_are_hex):
        hex_value = _normalize_hex(kv["hex"])
        if hex_value:
            return [{
                "name": kv.get("nome") or kv.get("name") or name_hint,
                "hex": hex_value,
                "rgb": kv.get("rgb"),
                "cmyk": kv.get("cmyk"),
                "pantone": kv.get("pantone"),
            }]

    # Formato lista: cada item com HEX → cor separada
    colors: list[dict[str, Any]] = []
    for k, v in kv.items():
        if k in RESERVED:
            continue
        hv = _normalize_hex(v)
        if hv:
            colors.append({"name": k.title(), "hex": hv, "rgb": None, "cmyk": None, "pantone": None})
        else:
            # Parece um nome de cor mas sem HEX
            if warnings is not None and v.strip() and len(k) > 2:
                warnings.append(
                    f"Cor '{k.title()}' em '{name_hint}' sem código HEX — "
                    f"adicione o valor hex (ex: - **{k.title()}**: #RRGGBB)."
                )
    return colors


def _parse_colors(body: str | None,
                  warnings: list[str] | None = None) -> dict[str, list[dict[str, Any]]]:
    result: dict[str, list[dict[str, Any]]] = {"principal": [], "acento": [], "neutras": []}
    if not body:
        return result
    subs = _split_sections(body, 3)
    for head, sub_body in subs:
        h = head.lower()
        if "princip" in h:
            result["principal"].extend(_parse_color_block("Principal", sub_body, warnings))
        elif any(k in h for k in ("acento", "secund")):
            result["acento"].extend(_parse_color_block("Acento", sub_body, warnings))
        elif "neutr" in h:
            result["neutras"].extend(_parse_color_block("Neutra", sub_body, warnings))
    return result


def _parse_cores_txt(path: Path, warnings: list[str] | None = None) -> dict[str, list[dict[str, Any]]]:
    """Parseia arquivo alternativo `cores.txt` com formato simplificado.

    Formato aceito (linhas começando com `#` são comentários):
        ## Principal         → inicia categoria
        #1B4332 Verde escuro → cor por HEX + nome opcional
        Verde escuro: #1B4332 → cor por nome + HEX

    Também aceita o mesmo formato Markdown da seção ## Cores do briefing,
    pois usa `_parse_colors` internamente.
    """
    text = path.read_text(encoding="utf-8")
    # Formato linha a linha (aceita `## Principal`, `#HEX Nome` e `Nome: #HEX`)
    result: dict[str, list[dict[str, Any]]] = {"principal": [], "acento": [], "neutras": []}
    current: str = "principal"
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        # cabeçalho de categoria (## Principal / ## Acento / ## Neutras)
        # — verificar ANTES do filtro de comentário, pois começa com '#'
        m_cat = re.match(r"^##\s*(.+)$", line)
        if m_cat:
            cat = m_cat.group(1).strip().lower()
            if "princip" in cat:
                current = "principal"
            elif "acento" in cat or "secund" in cat:
                current = "acento"
            elif "neutr" in cat:
                current = "neutras"
            continue
        # comentário de arquivo (# palavra) — ignorar agora que os ## já foram capturados
        if line.startswith("#") and not re.match(r"^#[0-9A-Fa-f]{3,6}", line):
            continue
        # #HEX [Nome opcional]
        m_hex_first = re.match(r"^(#[0-9A-Fa-f]{6})\s*(.*)", line)
        if m_hex_first:
            h = _normalize_hex(m_hex_first.group(1))
            name = m_hex_first.group(2).strip() or current.title()
            if h:
                result[current].append({"name": name, "hex": h, "rgb": None, "cmyk": None, "pantone": None})
            continue
        # Nome: #HEX
        m_name_hex = re.match(r"^([^:]+):\s*(#?[0-9A-Fa-f]{6})", line)
        if m_name_hex:
            name = m_name_hex.group(1).strip()
            h = _normalize_hex(m_name_hex.group(2))
            if h:
                result[current].append({"name": name, "hex": h, "rgb": None, "cmyk": None, "pantone": None})
            continue
        # linha que parece cor mas sem HEX
        if warnings is not None and len(line) > 2:
            warnings.append(
                f"cores.txt: linha não reconhecida — '{line[:60]}'. "
                "Use o formato '#HEX Nome' ou 'Nome: #HEX'."
            )
    return result


def _parse_fonts(body: str | None) -> dict[str, Any]:
    result: dict[str, Any] = {"principal": None, "secundaria": None}
    if not body:
        return result
    subs = _split_sections(body, 3)
    for head, sub_body in subs:
        h = head.lower()
        kv = _parse_kv_list(sub_body)
        if not kv:
            continue
        weights_raw = kv.get("pesos", "")
        weights = [w.strip() for w in re.split(r"[,\s]+", weights_raw) if w.strip().isdigit()]
        font = {
            "family": kv.get("família") or kv.get("familia"),
            "weights": weights or None,
            "source": kv.get("fonte"),
            "license": kv.get("licença") or kv.get("licenca"),
            "usage": kv.get("uso"),
        }
        if "princip" in h:
            result["principal"] = font
        elif "secund" in h:
            result["secundaria"] = font
    return result


def _parse_logo(body: str | None) -> dict[str, Any]:
    result: dict[str, Any] = {
        "concept": None,
        "variations_mentioned": [],
        "min_size_digital": None,
        "min_size_print": None,
        "clearspace": None,
    }
    if not body:
        return result

    subs = _split_sections(body, 3)
    # tudo antes do primeiro H3 é o conceito
    first_h3_idx = body.find("\n### ")
    concept = body[:first_h3_idx] if first_h3_idx > -1 else body
    concept = concept.strip()
    result["concept"] = concept or None

    for head, sub_body in subs:
        h = head.lower()
        if "varia" in h:
            # "- Principal: logo/principal.svg" → extrai label
            result["variations_mentioned"] = [
                line.split(":", 1)[0].strip()
                for line in _parse_list_items(sub_body) if ":" in line
            ]
        elif "redu" in h:
            kv = _parse_kv_list(sub_body)
            for k, v in kv.items():
                if "digital" in k:
                    result["min_size_digital"] = v
                elif "print" in k or "impress" in k:
                    result["min_size_print"] = v
        elif "prote" in h or "margem" in h:
            result["clearspace"] = sub_body.strip() or None
    return result


def _parse_applications(body: str | None) -> list[dict[str, str]]:
    if not body:
        return []
    items = []
    for item in _parse_list_items(body):
        m = re.match(r"([^:]+?\.(?:png|jpg|jpeg|webp))\s*:\s*(.+)", item, re.IGNORECASE)
        if m:
            items.append({"file": m.group(1).strip(), "name": m.group(2).strip()})
    return items


def _parse_overrides(body: str | None) -> dict[str, list[str]]:
    """Detecta instruções em 'Observações extras' para incluir/excluir seções.

    Exemplos que reconhece:
        "Não incluir seção de gradientes (3.4)" → exclude: ['3.4']
        "A seção 4.2 (...) deve ser omitida" → exclude: ['4.2']
        "Incluir seção 2.9" → include: ['2.9']
        "A seção 5 (...) deve ser omitida" → exclude: ['5']
    """
    out: dict[str, list[str]] = {"exclude": [], "include": []}
    if not body:
        return out
    low = body.lower()
    # padrões de exclusão
    exclude_kw = ("não incluir", "nao incluir", "omitir", "omitida", "excluir", "não usa", "nao usa")
    for line in body.splitlines():
        ll = line.lower()
        # qualquer número de seção tipo 3.4 ou 5
        nums = re.findall(r"\b(\d+(?:\.\d+)?)\b", line)
        if not nums:
            continue
        if any(kw in ll for kw in exclude_kw):
            out["exclude"].extend(nums)
        elif "incluir" in ll or "forçar" in ll or "forcar" in ll:
            out["include"].extend(nums)
    # dedup preservando ordem
    out["exclude"] = list(dict.fromkeys(out["exclude"]))
    out["include"] = list(dict.fromkeys(out["include"]))
    return out


# ----- API pública ------------------------------------------------------------

def parse_briefing(path: Path, project_path: Path | None = None) -> dict[str, Any]:
    """Parseia briefing.md e retorna estrutura canônica.

    project_path: pasta raiz do projeto. Quando fornecido, o parser procura por
    `cores.txt` nessa pasta e usa seus valores para complementar ou sobrescrever
    as cores do briefing.md.
    """
    text = path.read_text(encoding="utf-8")

    # Nome do projeto está em `# Projeto: NOME`
    brand_name = None
    m = re.search(r"^#\s+Projeto:\s*(.+)$", text, re.MULTILINE)
    if m:
        brand_name = m.group(1).strip()

    sections = _split_sections(text, 2)
    warnings: list[str] = []

    colors = _parse_colors(_find_section(sections, "Cores"), warnings)

    # cores.txt sobrescreve/complementa cores do briefing quando existir
    cores_txt = (project_path / "cores.txt") if project_path else None
    if cores_txt and cores_txt.exists():
        override_colors = _parse_cores_txt(cores_txt, warnings)
        for key in ("principal", "acento", "neutras"):
            if override_colors[key]:
                colors[key] = override_colors[key]

    data: dict[str, Any] = {
        "brand_name": brand_name,
        "tagline": (_find_section(sections, "Tagline") or "").strip() or None,
        "about": (_find_section(sections, "Sobre a marca") or "").strip() or None,
        "purpose": (_find_section(sections, "Propósito", "Proposito") or "").strip() or None,
        "mission": (_find_section(sections, "Missão", "Missao") or "").strip() or None,
        "vision": (_find_section(sections, "Visão", "Visao") or "").strip() or None,
        "values": _parse_values_list(_find_section(sections, "Valores") or ""),
        "voice": (_find_section(sections, "Personalidade", "Tom de voz") or "").strip() or None,
        "manifesto": (_find_section(sections, "Manifesto") or "").strip() or None,
        "colors": colors,
        "fonts": _parse_fonts(_find_section(sections, "Tipografia")),
        "logo": _parse_logo(_find_section(sections, "Logo")),
        "applications": _parse_applications(_find_section(sections, "Aplicações", "Aplicacoes", "Mockups")),
        "extras": (_find_section(sections, "Observações", "Observacoes") or "").strip() or None,
        "overrides": _parse_overrides(_find_section(sections, "Observações", "Observacoes")),
        "warnings": warnings,
    }

    # Sanity checks → warnings
    if not data["brand_name"]:
        data["warnings"].append("Nome da marca não encontrado no cabeçalho `# Projeto: ...`")
    if not data["colors"]["principal"]:
        data["warnings"].append(
            "Nenhuma cor principal identificada. "
            "Adicione a seção `## Cores` → `### Principal` no briefing.md "
            "ou crie um arquivo `cores.txt` na pasta do projeto."
        )
    if not data["fonts"]["principal"]:
        data["warnings"].append("Nenhuma tipografia principal identificada na seção ## Tipografia.")

    return data


if __name__ == "__main__":
    import json
    import sys
    p = Path(sys.argv[1])
    print(json.dumps(parse_briefing(p), indent=2, ensure_ascii=False))
