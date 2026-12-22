"""Etapas 1-2: extração (PDF/EPUB) + limpeza determinística + revisar.json compacto."""
import collections
import re
import shutil
import unicodedata
import warnings
from pathlib import Path

from common import ROOT, log, norm_titulo, rj, wj

warnings.filterwarnings("ignore")

# ---------------------------------------------------------------- limpeza de texto
LIG = {"ﬁ": "fi", "ﬂ": "fl", "ﬀ": "ff", "ﬃ": "ffi", "ﬄ": "ffl", "ﬅ": "st", "ﬆ": "st"}
ZW = dict.fromkeys(map(ord, "­​‌‍﻿⁠"), None)
CLITICOS = {"me", "te", "se", "lhe", "lhes", "nos", "vos", "o", "a", "os", "as", "lo", "la",
            "los", "las", "no", "na", "nas", "mo", "ma", "to", "ta", "feira", "feiras"}
SUP = "¹²³⁴⁵⁶⁷⁸⁹⁰"
NAME = r"[A-ZÀ-Ý][\wÀ-ÿ'’\-]+"
AUTH = rf"{NAME}(?:\s+(?:et\s+al\.?|e|&|{NAME}))*"
ONE = rf"(?:(?:[Cc]f\.|[Vv]er|apud)\s+)?{AUTH},?\s+\d{{4}}[a-z]?(?:,\s*(?:p|pp)\.\s*[\d\-–]+)?"
CIT_RE = re.compile(
    rf"\s?\((?!(?:Em|No|Na|Nos|Nas|Desde|Até|Entre|De|Do|Da|Por|Ano|Século|Antes|Depois|Após)\b)"
    rf"{ONE}(?:\s*;\s*{ONE})*\)")
MARK_RE = re.compile(r"\s*(\[\[[FTCM]\d{3,}\]\])\s*")
MONO = re.compile(r"mono|courier|consol|menlo|inconsolata|source ?code|fira ?code|lucida ?console", re.I)
MATHF = re.compile(r"cmmi|cmsy|cmex|math|symbol|stix|euclid|mt ?extra|mtextra", re.I)
CAP_RX = re.compile(r"(?i)^(figura|fig\.|tabela|quadro|gr[aá]fico|imagem|ilustra[çc][ãa]o|esquema|diagrama|mapa|foto|"
                    r"listagem|c[oó]digo|equa[çc][ãa]o|f[oó]rmula|figure|table|chart|graph|listing|exhibit|"
                    r"box|equation|diagram|illustration)\s*([0-9]+(?:[.\-–][0-9]+)*|[A-Z](?:[.\-][0-9]+)?)?\s*[.:–—-]?\s*")
ROT_EN = {"figure": "Figura", "fig.": "Figura", "table": "Tabela", "chart": "Gráfico", "graph": "Gráfico",
          "listing": "Listagem", "exhibit": "Quadro", "box": "Quadro", "equation": "Equação", "diagram": "Diagrama",
          "illustration": "Ilustração"}
CAT = {"tabela": r"tabela|quadro|table|exhibit|box", "codigo": r"listagem|c[oó]digo|listing",
       "formula": r"equa|f[oó]rmula", "figura": r"fig|gr[aá]f|imagem|ilustra|esquema|diagrama|mapa|foto|chart|graph"}
TIPO_NOME = {"figura": "Figura", "tabela": "Tabela", "codigo": "Código", "formula": "Fórmula"}


def clean_chars(s):
    for k, v in LIG.items():
        s = s.replace(k, v)
    s = s.translate(ZW).replace(" ", " ").replace(" ", " ").replace("\t", " ")
    # PDFs com ligaduras mal codificadas: fi -> "H", fl -> "I" (ex.: "diHculdade", "conIito")
    s = re.sub(r"(?<=[a-zà-ÿ])(?<![Mm]c)H(?=[a-zà-ÿ])", "fi", s)
    s = re.sub(r"(?<=[a-zà-ÿ])I(?=[a-zà-ÿ])", "fl", s)
    s = re.sub(r"(?<![\wÀ-ÿ])H(?=[bcdfghjklmnpqrstvwxz][a-zà-ÿ])", "fi", s)
    s = re.sub(r"(?<![\wÀ-ÿ])I(?=u[a-zà-ÿ])", "fl", s)
    # variante: fi -> "&" e fl -> caractere de controle (ex.: "pro&ssional", "\x0euxo")
    s = re.sub(r"(?<=[a-zà-ÿ])&(?=[a-zà-ÿ])", "fi", s)
    s = re.sub(r"(?<![\wÀ-ÿ])&(?=[bcdfghjklmnpqrstvwxz][a-zà-ÿ])", "fi", s)
    s = re.sub(r"(?<![\wÀ-ÿ])&([mz])(?![\wÀ-ÿ])", r"fi\1", s)
    s = re.sub(r"[\x0e\x0f](?=[a-zà-ÿ])", "fl", s)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", s)
    return unicodedata.normalize("NFC", s)


def clean_text(s):
    s = clean_chars(s)
    s = re.sub(rf"(?<=[\wÀ-ÿ.,;:!?\"'”’)])[{SUP}]+", "", s)
    s = re.sub(r"\[\d+(?:\s*[-–,]\s*\d+)*\]", "", s)
    s = re.sub(r"(?:\b(?:[Vv]eja|[Aa]cesse|[Vv]isite|[Cc]onsulte|[Vv]er)\b(?:\s+(?:em|o site|no site))?\s*:?\s*)?"
               r"(?:https?://\S+|www\.\S+)", "", s)
    s = re.sub(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b", "", s)
    s = CIT_RE.sub("", s)
    s = re.sub(r"\s?\(\s*(?:p|pp|pág|págs)\.\s*[\d\-–, ]+\)", "", s)
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\s+([,.;:!?])", r"\1", s)
    s = re.sub(r"\(\s*\)", "", s)
    return s.strip()


def join_lines(lines):
    out = ""
    for ln in lines:
        ln = ln.strip()
        if not ln:
            continue
        if not out:
            out = ln
        elif out.endswith("-") and not out.endswith("--") and ln[:1].islower():
            m = re.match(r"[\wÀ-ÿ]+", ln)
            w = m.group(0).lower() if m else ""
            out = out + ln if w in CLITICOS else out[:-1] + ln
        else:
            out = out + " " + ln
    return out


def norm_key(s):
    s = unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


ENDS_SENT = re.compile(r"[.!?…:;\"”»’)\]]$")

# ---------------------------------------------------------------- PDF


def extract_pdf(src, wd):
    import pymupdf
    doc = pymupdf.open(src)
    n = doc.page_count
    total = sum(len(p.get_text("text").strip()) for p in doc)
    if n == 0 or total / n < 100:
        raise SystemExit("ESCANEADO: este PDF parece ser imagem (escaneado). OCR não está incluído; "
                         "procure a versão EPUB ou um PDF digital do livro.")
    meta = doc.metadata or {}

    pages, sizes = [], collections.Counter()
    for pno, page in enumerate(doc):
        W, H = page.rect.width, page.rect.height
        tables = []
        try:
            for t in page.find_tables().tables:
                rows = [[clean_chars((c or "").replace("\n", " ")).strip() for c in r] for r in t.extract()]
                if len(rows) >= 2 and max(len(r) for r in rows) >= 2:
                    tables.append((pymupdf.Rect(t.bbox), rows))
        except Exception:
            pass
        blocks = []
        dct = page.get_text("dict")["blocks"]
        digest = {}
        try:
            for ii in page.get_image_info(hashes=True):
                digest[tuple(round(v) for v in ii["bbox"])] = ii.get("digest")
        except Exception:
            pass
        vets = []   # gráficos vetoriais: muitos traços, só rótulos curtos dentro (caixas de texto ficam de fora)
        try:
            draws = page.get_drawings()
            for r in page.cluster_drawings(drawings=draws):
                if r.get_area() < 0.06 * W * H or any((r & tr).get_area() > 0.3 * r.get_area() for tr, _ in tables):
                    continue
                if sum(len(d["items"]) for d in draws if d["rect"].intersects(r)) < 8:
                    continue
                perto = [b for b in dct if b["type"] == 0 and pymupdf.Rect(b["bbox"]) in r + (-40, -25, 40, 25)]
                txts = ["".join(s["text"] for l in b["lines"] for s in l["spans"]).strip() for b in perto]
                if any(len(t) > 60 and pymupdf.Rect(b["bbox"]) in r + (-2, -2, 2, 2) for b, t in zip(perto, txts)):
                    continue   # caixa de texto/quadro com parágrafos: não é gráfico
                for b, t in zip(perto, txts):
                    if len(t) <= 60 and not CAP_RX.match(t):
                        r = r | pymupdf.Rect(b["bbox"])   # rótulos de eixo entram no recorte
                vets.append(r)
        except Exception:
            pass
        for b in dct:
            bb = pymupdf.Rect(b["bbox"])
            if b["type"] == 1:
                if bb.get_area() > 0.04 * W * H and not any(bb.intersects(v) for v in vets):
                    blocks.append({"kind": "img", "y": bb.y0, "bbox": bb,
                                   "digest": digest.get(tuple(round(v) for v in b["bbox"]))})
                continue
            if any((bb & tr).get_area() > 0.5 * max(bb.get_area(), 1) for tr, _ in tables):
                continue
            if any((bb & v).get_area() > 0.6 * max(bb.get_area(), 1) for v in vets):
                continue   # rótulos de eixo/legenda do gráfico: vão no guia, não na narração
            spans = [s for l in b["lines"] for s in l["spans"] if s["text"].strip()]
            nch = sum(len(s["text"].strip()) for s in spans) or 1
            mono = sum(len(s["text"].strip()) for s in spans if MONO.search(s["font"])) / nch
            mat = sum(len(s["text"].strip()) for s in spans if MATHF.search(s["font"])) / nch
            plano = "".join(s["text"] for s in spans)
            if mat > 0.5 and (len(plano.strip()) < 3 or not re.search(r"[=+−×÷∑∫√∂≤≥^±]", plano)):
                mat = 0   # marcadores ✔ • em fonte de símbolos não são fórmulas
            if spans and (mono > 0.8 or mat > 0.5):
                txt = "\n".join("".join(s["text"] for s in l["spans"]).rstrip() for l in b["lines"])
                kind = "code" if mono > 0.8 else "formula"
                if kind == "code" and txt.count("\n") < 2 and len(txt) <= 80:
                    pass   # código curtinho: segue como texto normal
                else:
                    blocks.append({"kind": kind, "y": bb.y0, "bbox": bb, "text": clean_chars(txt)})
                    continue
            lines = []
            for l in b["lines"]:
                txt = "".join(s["text"] for s in l["spans"])
                if not txt.strip():
                    continue
                lines.append({"t": txt, "size": max(s["size"] for s in l["spans"]),
                              "y0": l["bbox"][1], "y1": l["bbox"][3]})
                for s in l["spans"]:
                    sizes[round(s["size"], 1)] += len(s["text"].strip())
            if lines:
                blocks.append({"kind": "text", "lines": lines, "y": bb.y0})
        for tr, rows in tables:  # insere tabela na posição vertical, sem reordenar o resto
            i = next((k for k, bl in enumerate(blocks) if bl["y"] > tr.y0), len(blocks))
            blocks.insert(i, {"kind": "table", "rows": rows, "y": tr.y0, "bbox": tr})
        for v in vets:
            i = next((k for k, bl in enumerate(blocks) if bl["y"] > v.y0), len(blocks))
            blocks.insert(i, {"kind": "img", "y": v.y0, "bbox": v})
        pages.append({"H": H, "blocks": blocks})

    body = sizes.most_common(1)[0][0] if sizes else 10.0

    # cabeçalhos/rodapés repetidos
    zone_count = collections.Counter()
    for pg in pages:
        keys = set()
        for bl in pg["blocks"]:
            if bl["kind"] != "text":
                continue
            for ln in bl["lines"]:
                if ln["y1"] < 0.1 * pg["H"] or ln["y0"] > 0.9 * pg["H"]:
                    keys.add(re.sub(r"\d+", "#", ln["t"].strip().lower()))
        zone_count.update(keys)
    rep = {k for k, c in zone_count.items() if c >= max(3, 0.3 * n)}

    rep_img = collections.Counter(bl.get("digest") for pg in pages for bl in pg["blocks"]
                                  if bl["kind"] == "img" and bl.get("digest"))
    vdir = wd / "visuais"
    shutil.rmtree(vdir, ignore_errors=True)
    vdir.mkdir()
    nv = [0]

    def crop(pno, bbox):
        nv[0] += 1
        f = vdir / f"v{nv[0]:04d}.png"
        try:
            r = (bbox + (-6, -6, 6, 6)) & doc[pno].rect
            doc[pno].get_pixmap(matrix=pymupdf.Matrix(2.5, 2.5), clip=r).save(str(f))
            return str(f)
        except Exception:
            return None

    items, notas = [], 0
    for pno, pg in enumerate(pages):
        H = pg["H"]
        for bl in pg["blocks"]:
            if bl["kind"] == "img":
                if bl.get("digest") and rep_img[bl["digest"]] >= 3:
                    continue   # ornamento/logo repetido
                items.append({"type": "fig", "page": pno, "img": crop(pno, bl["bbox"])})
                continue
            if bl["kind"] == "table":
                items.append({"type": "tab", "page": pno, "rows": bl["rows"], "img": crop(pno, bl["bbox"])})
                continue
            if bl["kind"] in ("code", "formula"):
                items.append({"type": bl["kind"], "page": pno, "text": bl["text"], "img": crop(pno, bl["bbox"])})
                continue
            lines = []
            for ln in bl["lines"]:
                t = ln["t"].strip()
                inzone = ln["y1"] < 0.1 * H or ln["y0"] > 0.9 * H
                if inzone and (re.sub(r"\d+", "#", t.lower()) in rep
                               or re.fullmatch(r"[\divxlcIVXLC\s\-–—.|]+", t)):
                    continue
                lines.append(ln)
            if not lines:
                continue
            first = lines[0]["t"].strip()
            maxsz = max(l["size"] for l in lines)
            if (first and lines[0]["y0"] > 0.7 * H and maxsz < 0.88 * body
                    and re.match(r"^[\d*†‡" + SUP + "]", first)):
                notas += 1
                continue
            text = clean_chars(join_lines([l["t"] for l in lines]))
            if not text.strip():
                continue
            heading = min(l["size"] for l in lines) >= 1.25 * body and len(text) < 150
            items.append({"type": "p", "page": pno, "text": text, "heading": heading})

    # junta parágrafos quebrados por página/bloco
    merged = []
    for it in items:
        prev = merged[-1] if merged else None
        if (it["type"] == "p" and not it["heading"] and prev and prev["type"] == "p"
                and not prev["heading"] and not ENDS_SENT.search(prev["text"])
                and it["text"][:1].islower()):
            prev["text"] = join_lines([prev["text"], it["text"]])
        else:
            merged.append(it)
    items = merged

    # seções
    toc = [t for t in doc.get_toc(simple=True) if t[2] >= 1]
    l1 = [t for t in toc if t[0] == 1]
    use = l1
    if len(l1) < 8 and any(t[0] == 2 for t in toc):
        use = [t for t in toc if t[0] <= 2]
    if len(use) > 150:
        use = l1
    sections = []
    if len(use) >= 2:
        cuts, pos = [], 0
        for _, title, page in use:
            pg0 = page - 1
            idx = None
            tk = norm_key(title)[:40]
            for k in range(pos, len(items)):
                if items[k]["page"] < pg0:
                    continue
                if items[k]["page"] > pg0 + 1:
                    break
                if items[k]["type"] == "p" and tk and (
                        tk in norm_key(items[k]["text"])[:200] or norm_key(items[k]["text"]) in tk):
                    idx = k
                    break
            if idx is None:
                idx = next((k for k in range(pos, len(items)) if items[k]["page"] >= pg0), len(items))
            cuts.append((idx, title.strip()))
            pos = idx
        if cuts and cuts[0][0] > 0:
            sections.append({"title": "Abertura", "items": items[:cuts[0][0]]})
        for j, (idx, title) in enumerate(cuts):
            end = cuts[j + 1][0] if j + 1 < len(cuts) else len(items)
            sec = items[idx:end]
            if sec and sec[0]["type"] == "p" and norm_key(sec[0]["text"])[:40] == norm_key(title)[:40]:
                sec = sec[1:]
            sections.append({"title": title, "items": sec})
    else:
        cur = {"title": "Abertura", "items": []}
        for it in items:
            if it["type"] == "p" and it["heading"]:
                if not cur["items"] and cur["title"] != "Abertura" and len(cur["title"]) < 150:
                    cur["title"] += ": " + it["text"]  # título em duas linhas
                    continue
                if cur["items"]:
                    sections.append(cur)
                cur = {"title": it["text"], "items": []}
            else:
                cur["items"].append(it)
        sections.append(cur)
        # funde seções muito curtas na seguinte
        out = []
        for s in sections:
            size = sum(len(i.get("text", "")) for i in s["items"])
            if out and out[-1].get("_short"):
                prev = out.pop()
                s = {"title": prev["title"],
                     "items": prev["items"] + [{"type": "p", "text": s["title"], "heading": True, "page": 0}] + s["items"]}
                size = sum(len(i.get("text", "")) for i in s["items"])
            s["_short"] = size < 800
            out.append(s)
        sections = out
        if len(sections) <= 1:  # sem títulos detectáveis: blocos de 15 páginas
            sections = []
            for k in range(0, n, 15):
                sec = [i for i in items if k <= i["page"] < k + 15]
                if sec:
                    sections.append({"title": f"Parte {k // 15 + 1}", "items": sec})

    # capa
    cover = wd / "capa.png"
    try:
        doc[0].get_pixmap(matrix=pymupdf.Matrix(1.5, 1.5)).save(str(cover))
    except Exception:
        cover = None
    return {"titulo": (meta.get("title") or "").strip(), "autor": (meta.get("author") or "").strip(),
            "sections": sections, "notas_omitidas": notas, "capa": str(cover) if cover else None}

# ---------------------------------------------------------------- EPUB

BLOCK_TAGS = ["h1", "h2", "h3", "h4", "h5", "h6", "p", "li", "blockquote", "pre", "dt", "dd",
              "figcaption", "caption", "td"]


def extract_epub(src, wd):
    import ebooklib
    from ebooklib import epub
    from bs4 import BeautifulSoup, NavigableString

    try:
        book = epub.read_epub(str(src), options={"ignore_ncx": True})
    except TypeError:
        book = epub.read_epub(str(src))

    def md(ns, name):
        try:
            v = book.get_metadata(ns, name)
            return v[0][0].strip() if v else ""
        except Exception:
            return ""

    tocmap = {}

    def walk(entries):
        for e in entries:
            if isinstance(e, tuple):
                sec, kids = e
                href = getattr(sec, "href", None)
                if href:
                    tocmap.setdefault(href.split("#")[0].split("/")[-1], sec.title)
                walk(kids)
            elif hasattr(e, "href"):
                tocmap.setdefault(e.href.split("#")[0].split("/")[-1], e.title)
    walk(book.toc)

    items_all, sections, notas, fig_n = [], [], 0, 0
    vdir = wd / "visuais"
    shutil.rmtree(vdir, ignore_errors=True)
    vdir.mkdir()
    imgs = {Path(i.get_name()).name: i for i in book.get_items_of_type(ebooklib.ITEM_IMAGE)}
    usos = collections.Counter()
    for idref, _ in book.spine:
        it = book.get_item_with_id(idref)
        if it and it.get_type() == ebooklib.ITEM_DOCUMENT:
            html = it.get_content().decode("utf-8", "ignore")
            for nm in re.findall(r'(?:src|href)="([^"]+\.(?:png|jpe?g|gif|svg|webp))"', html, re.I):
                usos[Path(nm).name] += 1
    for idref, _ in book.spine:
        item = book.get_item_with_id(idref)
        if not item or item.get_type() != ebooklib.ITEM_DOCUMENT:
            continue
        soup = BeautifulSoup(item.get_content(), "html.parser")
        for t in soup.find_all(["script", "style"]):
            t.decompose()
        note_re = re.compile(r"footnote|endnote|rearnote|noteref|doc-footnote|doc-endnote|doc-noteref")
        for t in soup.find_all(attrs={"epub:type": note_re}) + soup.find_all(attrs={"role": note_re}):
            try:
                t.decompose()
                notas += 1
            except Exception:
                pass
        for sup in soup.find_all("sup"):
            if sup.find("a") or re.fullmatch(r"\s*[\d*†]+\s*", sup.get_text()):
                sup.decompose()
        body = soup.body or soup

        def place(tag, marker):
            if tag.find_parent(BLOCK_TAGS):
                tag.replace_with(NavigableString(f" {marker} "))
            else:
                p = soup.new_tag("p")
                p.string = marker
                tag.replace_with(p)

        for tb in list(body.find_all("table")):
            if tb.find_parent("table"):
                continue
            rows = [[c.get_text(" ", strip=True) for c in tr.find_all(["td", "th"])] for tr in tb.find_all("tr")]
            fig_n += 1
            mk = f"[[T{fig_n:03d}]]"
            items_all.append({"id": f"T{fig_n:03d}", "rows": rows})
            place(tb, mk)
        for im in list(body.find_all(["img", "image", "svg"])):
            if im.name == "svg" and im.find("image"):
                continue
            src = im.get("src") or im.get("xlink:href") or im.get("href") or ""
            nm = Path(src.split("#")[0]).name
            data_img = imgs[nm].get_content() if nm in imgs else b""
            if nm and (usos[nm] >= 3 or len(data_img) < 6000 or "cover" in nm.lower() or "capa" in nm.lower()):
                im.decompose()   # ornamento, logo ou capa: fora da narração e do guia
                continue
            fig_n += 1
            mk = f"[[F{fig_n:03d}]]"
            f = None
            if data_img and Path(nm).suffix.lower() in (".png", ".jpg", ".jpeg"):
                f = vdir / f"F{fig_n:03d}{Path(nm).suffix.lower()}"
                f.write_bytes(data_img)
            items_all.append({"id": f"F{fig_n:03d}", "alt": (im.get("alt") or "").strip(),
                              "img": str(f) if f else None})
            try:
                place(im, mk)
            except Exception:
                pass
        for pre in list(body.find_all("pre")):
            txt = pre.get_text().strip("\n")
            if txt.count("\n") < 2 and len(txt) <= 80:
                continue
            fig_n += 1
            items_all.append({"id": f"C{fig_n:03d}", "code": txt})
            place(pre, f"[[C{fig_n:03d}]]")
        for mt in list(body.find_all("math")):
            fig_n += 1
            items_all.append({"id": f"M{fig_n:03d}",
                              "math": (mt.get("alttext") or mt.get_text(" ", strip=True)).strip()})
            place(mt, f"[[M{fig_n:03d}]]")

        els = [e for e in body.find_all(BLOCK_TAGS) if not e.find(BLOCK_TAGS)]
        paras = []
        for e in els:
            if e.name == "td":
                continue
            txt = clean_chars(e.get_text(" ", strip=True))
            if txt.strip():
                paras.append({"type": "p", "text": txt, "heading": e.name in ("h1", "h2", "h3"),
                              "split": e.name in ("h1", "h2")})
        if not paras:
            txt = body.get_text("\n", strip=True)
            paras = [{"type": "p", "text": clean_chars(t), "heading": False, "split": False}
                     for t in txt.split("\n") if t.strip()]
        if not paras:
            continue
        fname = item.get_name().split("/")[-1]
        nsplit = sum(1 for p in paras if p["split"])
        if nsplit >= 2:
            cur = None
            for p in paras:
                if p["split"]:
                    if cur:
                        sections.append(cur)
                    cur = {"title": p["text"], "items": []}
                elif cur is None:
                    cur = {"title": tocmap.get(fname) or "Abertura", "items": [p]}
                else:
                    cur["items"].append(p)
            if cur:
                sections.append(cur)
        else:
            title = tocmap.get(fname)
            first_h = next((p for p in paras if p["heading"]), None)
            if not title:
                title = first_h["text"] if first_h else f"Seção {len(sections) + 1}"
            if paras[0]["heading"]:
                paras = paras[1:]
            sections.append({"title": title, "items": paras})

    # capa
    cover = None
    try:
        cand = list(book.get_items_of_type(ebooklib.ITEM_COVER))
        if not cand:
            cid = book.get_metadata("OPF", "cover")
            if cid:
                c = book.get_item_with_id(cid[0][1].get("content"))
                cand = [c] if c else []
        if not cand:
            cand = [i for i in book.get_items_of_type(ebooklib.ITEM_IMAGE) if "cover" in i.get_name().lower()
                    or "capa" in i.get_name().lower()]
        if cand:
            ext = Path(cand[0].get_name()).suffix or ".jpg"
            cover = wd / f"capa{ext}"
            cover.write_bytes(cand[0].get_content())
    except Exception:
        cover = None

    blocks_meta = {b["id"]: b for b in items_all}
    return {"titulo": md("DC", "title"), "autor": md("DC", "creator"), "sections": sections,
            "notas_omitidas": notas, "capa": str(cover) if cover else None, "_epub_blocks": blocks_meta}

# ---------------------------------------------------------------- saída comum


CREDIT_RE = re.compile(
    r"copyright|©|\bisbn\b|\bcdu\b|\bcdd\b|\bcrb\b|catalogaç|todos os direitos|direitos reservados|"
    r"produção digital|editoração|preparação de original|leitura final|gerente editorial|"
    r"coordenador[a]? editorial|\bsac \d|versão impressa|dados internacionais|^e-?pub\.?$|^tradução:|"
    r"revisão técnica|projeto gráfico|^capa\b|^aviso!|obra, agora em versão digital|reprodução total ou parcial",
    re.I)
AUTO_SKIP_RE = re.compile(
    r"^(sum[áa]rio|[íi]ndice|bibliografia|refer[êe]ncias|cr[ée]ditos|ficha catalogr|copyright|"
    r"sobre (o|a|os|as) (autor|autora|autores|autoras|grupo|editora)|conhe[çc]a tamb[ée]m|do mesmo autor|"
    r"outros livros|colof[ãa]o|folha de rosto|capa|contracapa|rosto|recursos|leituras recomendadas|"
    r"lista de (figuras|tabelas|abreviaturas|siglas|ilustra))", re.I)


def tidy(paras, title):
    """Remove lixo gráfico e títulos repetidos no começo da seção."""
    parts = ({norm_key(p) for p in re.split(r"[|:–—]", title)} | {norm_key(p) for p in title.split("|")}
             | {norm_key(title)})
    parts.discard("")
    out = []
    for i, x in enumerate(paras):
        if re.fullmatch(r"\[\[[FTCM]\d+\]\]", x):
            out.append(x)
            continue
        if not re.search(r"[\wÀ-ÿ]", x):
            continue
        if i < 15 and norm_key(x) in parts:
            continue
        out.append(x)
    return out


def run(src, wd):
    src = Path(src)
    wd.mkdir(parents=True, exist_ok=True)
    for d in ("02_limpo", "03_narracao"):
        shutil.rmtree(wd / d, ignore_errors=True)
        (wd / d).mkdir()
    ext = src.suffix.lower()
    if ext == ".pdf":
        data = extract_pdf(src, wd)
    elif ext == ".epub":
        data = extract_epub(src, wd)
    else:
        raise SystemExit(f"ERRO: formato não suportado: {ext} (use .pdf ou .epub)")

    titulo = data["titulo"] or src.stem
    if re.fullmatch(r"(?i)(untitled|microsoft word.*|documento\d*|sem t[ií]tulo)", titulo):
        titulo = src.stem
    blocos, revisar_secoes, alltext = {}, [], []
    epub_blocks = data.get("_epub_blocks", {})
    bcount = 0
    for si, sec in enumerate(data["sections"], 1):
        sid = f"{si:03d}"
        paras = []
        for k, it in enumerate(sec["items"]):
            if it["type"] in ("fig", "tab", "code", "formula"):
                bcount += 1
                k4 = ("fig", "tab", "code", "formula").index(it["type"])
                bid = f"{'FTCM'[k4]}{bcount:03d}"
                b = {"tipo": ("figura", "tabela", "codigo", "formula")[k4], "img": it.get("img"),
                     "texto": it.get("text", "")}
                if it.get("rows"):
                    b["rows"] = it["rows"]
                    b["texto"] = "\n".join(" | ".join(r) for r in it["rows"])
                blocos[bid] = b
                paras.append(f"[[{bid}]]")
            else:
                t = clean_text(it["text"])
                for part in MARK_RE.split(t):
                    part = part.strip()
                    if not part:
                        continue
                    m = re.fullmatch(r"\[\[([FTCM]\d+)\]\]", part)
                    if m and m.group(1) in epub_blocks:
                        eb = epub_blocks[m.group(1)]
                        if "rows" in eb:
                            blocos[m.group(1)] = {"tipo": "tabela", "rows": eb["rows"],
                                                  "texto": "\n".join(" | ".join(r) for r in eb["rows"])}
                        elif "code" in eb:
                            blocos[m.group(1)] = {"tipo": "codigo", "texto": eb["code"]}
                        elif "math" in eb:
                            blocos[m.group(1)] = {"tipo": "formula", "texto": eb["math"]}
                        else:
                            alt = eb.get("alt", "")
                            blocos[m.group(1)] = {"tipo": "figura", "img": eb.get("img"), "texto": "",
                                                  "legenda": alt if len(alt) > 12 else ""}
                    paras.append(part)
        title = clean_text(sec["title"]) or f"Seção {si}"
        paras = tidy(paras, title)
        if si <= 2:  # miolo de créditos/ficha catalográfica nas primeiras seções
            paras = [p for p in paras if p.startswith("[[") or not CREDIT_RE.search(p)]
        # legendas: parágrafo vizinho "Figura 3.2 ..." vira rótulo + legenda do item (e sai da narração corrida)
        usados = set()
        for k, p in enumerate(paras):
            m = re.fullmatch(r"\[\[([FTCM]\d+)\]\]", p)
            if not m or m.group(1) not in blocos:
                continue
            b = blocos[m.group(1)]
            ordem = (k - 1, k + 1, k - 2) if b["tipo"] == "tabela" else (k + 1, k - 1, k + 2)
            cands = []
            for j in ordem:
                if 0 <= j < len(paras) and j not in usados and not paras[j].startswith("[["):
                    mc = CAP_RX.match(paras[j])
                    if mc and len(paras[j]) <= 400 and (mc.group(2) or len(paras[j]) < 200):
                        cands.append((not re.match(CAT[b["tipo"]], mc.group(1), re.I), j, mc))
            for _, j, mc in sorted(cands, key=lambda c: c[0])[:1]:
                if True:
                        pal = mc.group(1).lower()
                        nome = ROT_EN.get(pal) or mc.group(1)[:1].upper() + mc.group(1)[1:].lower()
                        nome = "Figura" if nome == "Fig." else nome
                        b["rotulo"] = f"{nome} {mc.group(2)}" if mc.group(2) else nome
                        b["legenda"] = paras[j][mc.end():].strip()
                        usados.add(j)
                        break
        paras = [p for j, p in enumerate(paras) if j not in usados]
        # contexto dos blocos
        for k, p in enumerate(paras):
            m = re.fullmatch(r"\[\[([FTCM]\d+)\]\]", p)
            if m and m.group(1) in blocos:
                prev = next((x for x in reversed(paras[:k]) if not x.startswith("[[")), "")
                blocos[m.group(1)]["contexto"] = prev[-160:]
                blocos[m.group(1)]["secao"] = sid
        (wd / "02_limpo" / f"{sid}.md").write_text(f"# {title}\n\n" + "\n\n".join(paras), encoding="utf-8")
        body = " ".join(p for p in paras if not p.startswith("[["))
        alltext.append(body)
        subs = [p for p in paras if 3 <= len(p) <= 45 and not p.startswith("[[") and not re.search(r"[.!?,;]$", p)
                and (p.isupper() or p.istitle())][:10]
        revisar_secoes.append({"id": sid, "titulo": title[:80], "chars": len(body), "inicio": body[:70],
                               "subtitulos": subs if len(body) < 15000 else []})

    # seções óbvias: puladas automaticamente (Claude só confirma/veta com "manter")
    # + títulos que o Claude pulou em livros anteriores (aprendido por run.aprender)
    aprend = set(rj(ROOT / "pular_global.json", []) or [])
    auto_pular = [s["id"] for s in revisar_secoes if s["chars"] < 40 or AUTO_SKIP_RE.search(s["titulo"].strip())
                  or norm_titulo(s["titulo"]) in aprend]
    skip_ids = set(auto_pular)
    full_all = " ".join(alltext)
    full = " ".join(b for s, b in zip(revisar_secoes, alltext) if s["id"] not in skip_ids)
    lower_words = set(re.findall(r"[a-zà-ÿ]{2,}", full_all))
    gpron = rj(ROOT / "pronuncias_global.json", {}) or {}
    siglas = collections.Counter(w for w in re.findall(r"(?<![\wÀ-ÿ])[A-Z]{2,6}s?(?![\wÀ-ÿ])", full)
                                 if not re.fullmatch(r"[IVXLCDM]+", w) and w not in gpron
                                 and w not in ("NT", "NE", "TOC", "OK") and w.lower() not in lower_words)
    foreign = re.compile(r"[kwyKWY]|th|sh|ck|oo|ee|gh|ph|tz|sch|[^aeiouáéíóúãõâêôçsmrlzx]$")
    caps = collections.Counter(re.findall(r"(?<=[a-zà-ÿ,;] )[A-ZÀ-Ý][\wÀ-ÿ'’\-]{2,}", full))
    nok = set(rj(ROOT / "nomes_ok.json", []) or [])   # já revisados em livros anteriores: a voz lê bem
    nomes = [(w, c) for w, c in caps.most_common() if c >= 2 and foreign.search(w) and not w.isupper()
             and w not in gpron and w not in nok and w.lower() not in lower_words][:25]
    suspeitas = collections.Counter(re.findall(r"[\wÀ-ÿ]*[a-zà-ÿ][HI&][a-zà-ÿ][\wÀ-ÿ]*", full)).most_common(5)

    cont = collections.Counter()
    for v in blocos.values():
        if not v.get("rotulo"):
            cont[v["tipo"]] += 1
            v["rotulo"] = f"{TIPO_NOME[v['tipo']]} {cont[v['tipo']]}"
    rev_blocos = [{"id": b, "secao": v.get("secao"), "linhas": v["texto"].count("\n") + 1,
                   "cols": max((len(r) for r in v.get("rows") or [[]]), default=0),
                   "contexto": v.get("contexto", "")[-50:], "texto": v["texto"][:220]}
                  for b, v in blocos.items() if v["tipo"] == "tabela" and v.get("secao") not in skip_ids]
    from translate import detect_lang
    idioma = detect_lang(full)
    revisar = {
        "livro": titulo, "autor": data["autor"], "idioma": idioma,
        "secoes": [s for s in revisar_secoes if s["id"] not in skip_ids],
        "auto_puladas": [f"{s['id']}:{s['titulo'][:30]}" for s in revisar_secoes if s["id"] in skip_ids],
        "siglas": [f"{s}×{c}" for s, c in siglas.most_common(40) if c >= 2],
        "nomes_candidatos": [f"{w}×{c}" for w, c in nomes],
        "blocos_tabelas": rev_blocos,
        "suspeitas_de_texto": [w for w, _ in suspeitas],
        "visuais": dict(collections.Counter(v["tipo"] for v in blocos.values() if v.get("secao") not in skip_ids)),
    }
    wj(wd / "revisar.json", revisar, compact=True)
    wj(wd / "blocos.json", blocos)
    info = {"fonte": str(src), "titulo": titulo, "autor": data["autor"], "capa": data["capa"],
            "notas_omitidas": data["notas_omitidas"], "secoes": len(data["sections"]), "chars": len(full),
            "auto_pular": auto_pular, "idioma": idioma}
    wj(wd / "info.json", info)
    log(wd, f"Extraído: '{titulo}' — {len(data['sections'])} seções, {len(full):,} caracteres, "
            f"{len(blocos)} tabelas/figuras, {data['notas_omitidas']} notas de rodapé omitidas, "
            f"~{len(full) / 15 / 3600:.1f}h de áudio estimadas")
    return info
