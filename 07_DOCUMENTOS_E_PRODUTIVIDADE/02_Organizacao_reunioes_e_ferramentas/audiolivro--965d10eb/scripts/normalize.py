"""Etapa 3: aplica decisoes.json (do Claude) + normalização pt-BR determinística -> 03_narracao."""
import re
import shutil

from num2words import num2words

import collections

from common import ROOT, desmojibake, log, rj, wj

L = r"[\wÀ-ÿ]"
NB = rf"(?<!{L})"   # sem letra/dígito antes
NA = rf"(?!{L})"    # sem letra/dígito depois
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro",
         "outubro", "novembro", "dezembro"]

ABREV = [
    (r"\bp\.\s?ex\.", "por exemplo"), (r"\be\.g\.", "por exemplo"), (r"\bi\.e\.", "isto é"),
    (r"\bSrta\.", "Senhorita"), (r"\bSra\.", "Senhora"), (r"\bSr\.", "Senhor"),
    (r"\bDra\.", "Doutora"), (r"\bDr\.", "Doutor"), (r"\bProfa\.", "Professora"), (r"\bProf\.", "Professor"),
    (r"\bSto\.", "Santo"), (r"\bSta\.", "Santa"), (r"\bExmo\.", "Excelentíssimo"),
    (r"\bn\.?\s?º\s?", "número "), (r"\bN\.?\s?º\s?", "Número "), (r"\bnúm\.", "número"),
    (r"\bpágs\.\s?", "páginas "), (r"\bpág\.\s?", "página "), (r"\bpp\.\s?(?=\d)", "páginas "),
    (r"(?<![\wÀ-ÿ])p\.\s?(?=\d)", "página "),
    (r"\bvols\.", "volumes"), (r"\bvol\.", "volume"), (r"\bcaps\.", "capítulos"), (r"\bcap\.", "capítulo"),
    (r"\bsécs\.", "séculos"), (r"\bséc\.", "século"), (r"\baprox\.", "aproximadamente"),
    (r"\bobs\.", "observação"), (r"\bObs\.", "Observação"), (r"\bfig\.", "figura"), (r"\bFig\.", "Figura"),
    (r"\btab\.", "tabela"), (r"\bvs\.?(?=\s)", "versus"),
    (r"\ba\.\s?C\.", "antes de Cristo"), (r"\bd\.\s?C\.", "depois de Cristo"),
    (r"\bLtda\.?", "Limitada"), (r"\bS\.A\.", "S.A"), (r"\bCia\.", "Companhia"),
    (r"\bex\.:", "exemplo:"), (r"\bEx\.:", "Exemplo:"), (r"\bAv\.", "Avenida"),
    (r"\betc\.(?=\s*$|\s+[A-ZÀ-Ý])", "etcétera."), (r"\betc\.", "etcétera"),
    (r"\be/ou\b", "e ou"),
]
ABREV = [(re.compile(a), b) for a, b in ABREV]

SIMB = [("&", " e "), ("§§", " parágrafos "), ("§", " parágrafo "), ("→", ", "), ("←", ", "), ("⇒", ", "),
        ("×", " vezes "), ("±", " mais ou menos "), ("≈", " aproximadamente "), ("≠", " diferente de "),
        ("≤", " menor ou igual a "), ("≥", " maior ou igual a "), ("•", ""), ("▪", ""), ("■", ""), ("●", ""),
        ("◦", ""), ("✔", ""), ("✓", ""), ("▲", ""), ("▼", ""), ("©", ""), ("*", ""), ("#", ""), ("_", " "), ("|", ", "), ("~", ""), ("^", ""), ("[", ""), ("]", ""),
        ("{", ""), ("}", ""), ("<", ""), (">", ""), ("‘", ""), ("´", ""), ("`", ""), ("%", " por cento"),
        ("=", " igual a "), ("°", " graus"), ("†", ""), ("‡", ""), ("¶", "")]

UNIDADES = {"km²": "quilômetros quadrados", "m²": "metros quadrados", "km": "quilômetros", "kg": "quilos",
            "cm": "centímetros", "mm": "milímetros", "ml": "mililitros", "mg": "miligramas",
            "kWh": "quilowatts-hora", "GB": "gigabytes", "MB": "megabytes", "TB": "terabytes",
            "km/h": "quilômetros por hora"}

FEM_END = re.compile(r"(?:as?|ção|ções|dade|dades|agem|agens|ãs?)$")
FEM_NOT = re.compile(r"(?:mas?|dias?|planetas?|mapas?|idiomas?|clima|pijamas?|cometas?)$")
FEM_WORDS = {"vezes", "horas", "mulheres", "pessoas", "imagens", "mães", "redes", "vozes", "fases",
             "classes", "partes", "noites", "tardes", "cidades", "unidades", "fontes", "chaves", "artes",
             "leis", "nações", "decisões", "funções", "razões", "versões", "opções", "edições", "aulas"}


def is_fem(word):
    w = word.lower()
    return w in FEM_WORDS or (FEM_END.search(w) is not None and not FEM_NOT.search(w))


def feminize(words):
    toks = words.split()
    last_scale = max((i for i, t in enumerate(toks) if t.startswith(("milh", "bilh", "trilh"))), default=-1)
    out = []
    for i, t in enumerate(toks):
        if i > last_scale:
            t = {"um": "uma", "dois": "duas"}.get(t, t)
            t = re.sub(r"entos$", "entas", t)
        out.append(t)
    return " ".join(out)


def card(n, after=""):
    w = num2words(int(n), lang="pt_BR").replace(",", "")
    m = re.match(r"\s*([\wÀ-ÿ]+)", after or "")
    if m and is_fem(m.group(1)):
        w = feminize(w)
    return w


def ordinal(n, fem=False):
    w = num2words(int(n), to="ordinal", lang="pt_BR").replace(",", "")
    if fem:
        w = " ".join(re.sub(r"o$", "a", t) for t in w.split())
    return w


def decimal(intpart, dec):
    ip = card(intpart.replace(".", ""))
    if dec.startswith("0") or len(dec) > 3:
        dp = " ".join(num2words(int(d), lang="pt_BR") for d in dec)
    else:
        dp = num2words(int(dec), lang="pt_BR")
    return f"{ip} vírgula {dp}"


def numstr(s, after=""):
    s = s.strip()
    if "," in s:
        a, b = s.split(",", 1)
        return decimal(a, b)
    return card(s.replace(".", ""), after)


ROM = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}


def roman(s):
    tot, prev = 0, 0
    for ch in reversed(s):
        v = ROM[ch]
        tot = tot - v if v < prev else tot + v
        prev = max(prev, v)
    return tot


NUM = r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?"
MOEDA = {"R$": ("real", "reais"), "US$": ("dólar", "dólares"), "U$": ("dólar", "dólares"),
         "$": ("dólar", "dólares"), "€": ("euro", "euros"), "£": ("libra", "libras")}
ESCALA = r"mil|milhão|milhões|bilhão|bilhões|trilhão|trilhões"


def money(m):
    sym, val, esc = m.group(1), m.group(2), m.group(3)
    sing, plur = MOEDA[sym]
    if esc:
        esc = esc.strip()
        n = numstr(val)
        if sing == "libra" or sing == "libras":
            n = feminize(n)
        return f"{n} {esc} {'de ' if esc != 'mil' else ''}{plur}"
    ip, _, cents = val.partition(",")
    ipn = int(ip.replace(".", "") or 0)
    words = card(ipn, plur)
    out = f"{words} {sing if ipn == 1 else plur}" if ipn else ""
    if ipn and ipn % 1000000 == 0 and ipn >= 1000000:
        out = f"{words} de {plur}"
    if cents and int(cents):
        c = int(cents.ljust(2, "0")[:2])
        cw = f"{card(c)} {'centavo' if c == 1 else 'centavos'}"
        out = f"{out} e {cw}" if out else cw
    return out or f"zero {plur}"


def normalize_numbers(t):
    # datas 12/03/2020
    def data(m):
        d, mo, y = int(m.group(1)), int(m.group(2)), m.group(3)
        if not (1 <= d <= 31 and 1 <= mo <= 12):
            return m.group(0)
        y = int(y) + (2000 if len(y) == 2 and int(y) < 50 else 1900 if len(y) == 2 else 0)
        dd = "primeiro" if d == 1 else card(d)
        return f"{dd} de {MESES[mo - 1]} de {card(y)}"
    t = re.sub(rf"{NB}(\d{{1,2}})/(\d{{1,2}})/(\d{{4}}|\d{{2}}){NA}", data, t)
    # horas 14h30 / 14h
    def hora(m):
        h, mi = int(m.group(1)), m.group(2)
        hs = f"{feminize(card(h))} {'hora' if h == 1 else 'horas'}"
        return f"{hs} e {card(int(mi))}" if mi and int(mi) else hs
    t = re.sub(rf"{NB}(\d{{1,2}})h(\d{{2}})?{NA}", hora, t)
    # moedas
    t = re.sub(rf"(R\$|US\$|U\$|€|£|\$)\s?({NUM})(\s(?:{ESCALA}))?{NA}", money, t)
    # temperatura e porcentagem
    t = re.sub(rf"{NB}({NUM})\s?°\s?C{NA}", lambda m: f"{numstr(m.group(1))} graus Celsius", t)
    t = re.sub(rf"{NB}({NUM})\s?%", lambda m: f"{numstr(m.group(1))} por cento", t)
    # ordinais 1º 2ª 3°
    t = re.sub(rf"{NB}(\d+)(?:\s?[º°]|o)(?![\wÀ-ÿ])", lambda m: ordinal(m.group(1)), t)
    t = re.sub(rf"{NB}(\d+)(?:\s?ª|a)(?![\wÀ-ÿ])", lambda m: ordinal(m.group(1), fem=True), t)
    # romanos
    t = re.sub(r"\b(século|séculos|Século|capítulo|Capítulo|parte|Parte|volume|Volume|tomo|Tomo|livro|Livro|"
               r"ato|Ato|cena|Cena|lição|Lição)\s+([IVXLC]+)\b",
               lambda m: f"{m.group(1)} {card(roman(m.group(2)), m.group(1))}", t)
    def rei(m):
        v = roman(m.group(2))
        return f"{m.group(1)} {ordinal(v) if v <= 10 else card(v)}"
    t = re.sub(r"\b([A-ZÀ-Ý][a-zà-ÿ]{2,})\s+(X{0,2}(?:IX|IV|V?I{0,3}))\b(?=[\s,.;:!?)]|$)",
               lambda m: rei(m) if len(m.group(2)) >= 2 else m.group(0), t)
    # unidades
    for u in sorted(UNIDADES, key=len, reverse=True):
        t = re.sub(rf"{NB}({NUM})\s?{re.escape(u)}{NA}", lambda m, u=u: f"{numstr(m.group(1))} {UNIDADES[u]}", t)
    # multiplicador 3x
    t = re.sub(rf"{NB}(\d+)\s?x{NA}", lambda m: f"{card(m.group(1), 'vezes')} vezes", t)
    # intervalos 1990-2000
    t = re.sub(rf"{NB}(\d+)\s?[–-]\s?(\d+){NA}", lambda m: f"{card(m.group(1))} a {card(m.group(2))}", t)
    # sinais entre números
    t = re.sub(r"(?<=\d)\s?\+\s?(?=\d)", " mais ", t)
    t = re.sub(r"(?<=\d)\s?=\s?(?=\d)", " igual a ", t)
    # números restantes (longos demais: dígito a dígito)
    def resto(m):
        s = m.group(1)
        if len(s.replace(".", "").replace(",", "")) > 12:
            return " ".join(num2words(int(d), lang="pt_BR") for d in re.sub(r"\D", "", s))
        return numstr(s, m.string[m.end():m.end() + 30])
    t = re.sub(rf"{NB}({NUM}){NA}", resto, t)
    return t


def build_pron(pron):
    if not pron:
        return None
    keys = sorted(pron, key=len, reverse=True)
    rx = re.compile(rf"{NB}(" + "|".join(re.escape(k) for k in keys) + rf"){NA}")
    return lambda t: rx.sub(lambda m: pron[m.group(1)], t)


URL_NUA = re.compile(r"(?:\b(?:[Aa]cesse|[Vv]isite|[Cc]onsulte|[Vv]eja)\s+(?:o\s+site\s+)?)?(?<![@\w])"
                     r"(?:[\w-]+\.)+(?:com|org|net|gov|edu|info|io|br)(?:\.br)?(?:/[^\s,;)]*)?(?![\w])")
CAPS = re.compile(r"(?<![\wÀ-ÿ])[A-ZÀ-Ý]+(?![\wÀ-ÿ])")
CAP_INT = re.compile(r"cap[ií]tulo\s*(\d{1,3}|[ivxlc]{1,7}|[a-zà-ÿ]{2,12})?\.?", re.I)
ORFAO = re.compile(r"\s*(?:\d{1,3}|[IVXivx]{1,5})[.)]?\s*")


LETRAS = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "á bê cê dê é éfe gê agá i jota cá éle ême êne ó pê quê érre ésse tê u "
                                                 "vê dáblio xis ípsilon zê".split()))
SIGLA_PALAVRA = {"ONU", "SUS", "PIB", "FIFA", "OTAN", "NASA", "UNESCO", "UNICEF", "AIDS", "OMS", "INSS", "DETRAN",
                 "ENEM", "IBOPE", "IBAMA", "PETROBRAS", "MERCOSUL", "CEP"}


def spell_needed(w):
    """Sigla curta ou impronunciável -> soletrar. Siglas que se leem como palavra ficam com a voz."""
    if w in SIGLA_PALAVRA:
        return False
    return len(w) <= 3 or not re.search(r"[AEIOU]", w) or re.search(r"[^AEIOU]{2}", w) is not None


def soletrar(w):
    return " ".join(LETRAS.get(c, c) for c in w)


def is_head(p):
    """Parágrafo curto quase todo em maiúsculas = subtítulo."""
    let = re.findall(r"[A-Za-zÀ-ÿ]", p)
    return len(p) <= 200 and len(let) >= 3 and sum(c.isupper() for c in let) / len(let) >= 0.7


def decap(p, low, head=False):
    """CAIXA ALTA -> normal. low = (contagem minúsculas, contagem maiúsculas no corpo, chaves de pronúncia).
    Siglas reais (no glossário ou mais frequentes em maiúsculas no corpo) ficam."""
    lowc, capc, keep = low
    def f(m):
        w = m.group(0)
        if w in keep or capc.get(w, 0) > lowc.get(w.lower(), 0):
            return w
        if head:
            return w.lower()
        return w.lower() if len(w) >= 3 and lowc.get(w.lower(), 0) >= 1 else w
    q = CAPS.sub(f, p)
    if q == p:
        return p
    return re.sub(r"(^|[.!?…]\s+)([\"“(]?)([a-zà-ÿ])", lambda m: m.group(1) + m.group(2) + m.group(3).upper(), q)


def fix_split(p, voc):
    """Junta palavras partidas por ligadura perdida ('veri que' -> 'verifique') usando o vocabulário do próprio livro."""
    toks = p.split(" ")
    out, i = [], 0
    while i < len(toks):
        if i + 1 < len(toks):
            ma = re.fullmatch(r"([^\wÀ-ÿ]*)([A-Za-zÀ-ÿ]{1,10})", toks[i])
            mb = re.fullmatch(r"([a-zà-ÿ]{1,12})(.*)", toks[i + 1])
            if ma and mb:
                a, b = ma.group(2), mb.group(1)
                al = a.lower()
                for lg in ("fi", "fl"):
                    w = al + lg + b
                    if voc.get(w, 0) >= 1 and (voc.get(al, 0) <= 5 or voc.get(b, 0) <= 5):
                        out.append(ma.group(1) + a + lg + b + mb.group(2))
                        i += 2
                        break
                    if len(b) >= 3 and voc.get(lg + b, 0) >= 1 and voc.get(b, 0) <= 3 and voc.get(al, 0) > 5:
                        out += [toks[i], lg + b + mb.group(2)]
                        i += 2
                        break
                else:
                    out.append(toks[i])
                    i += 1
                continue
        out.append(toks[i])
        i += 1
    return " ".join(out)


# siglas com dígitos (B2B, MP3, 3D, 4K): letras soletradas, números por extenso
ALNUM = re.compile(rf"{NB}(?=[A-Z0-9]*\d)(?=[0-9]*[A-Z])([A-Z0-9]{{2,8}})(s?){NA}")


def alnum(t):
    def f(m):
        partes = re.findall(r"\d+|[A-Z]+", m.group(1))
        return " ".join(card(int(p)) if p.isdigit() else soletrar(p) for p in partes) + m.group(2)
    return ALNUM.sub(f, t)


def speak(t, pron_fn):
    if URL_NUA.search(t):   # frase curta que só aponta um site sai inteira; nas longas, só o endereço
        t = " ".join(s for s in re.split(r"(?<=[.!?])\s+", t) if not (URL_NUA.search(s) and len(s) < 120))
        t = URL_NUA.sub("", t)
    t = re.sub(r"\s?\[(?:NT|NA|N\.\s?do\s?T\.|N\.\s?da\s?T\.|NE|N\.\s?do\s?E\.)\]", "", t)
    t = re.sub(r"\bN\.\s?d[aeo]\s?T\.\s?:?", "Nota da tradução:", t)
    if pron_fn:
        t = pron_fn(t)
    t = alnum(t)
    for rx, rep in ABREV:
        t = rx.sub(rep, t)
    t = normalize_numbers(t)
    t = re.sub(r"(?<=[a-zà-ÿ])/(?=(?:ano|mês|dia|semana|hora|pessoa)s?\b)", " por ", t)
    t = re.sub(r"(?<=[a-zà-ÿ])/(?=[a-zà-ÿ])", " ou ", t)
    for a, b in SIMB:
        t = t.replace(a, b)
    t = re.sub(r"\s+", " ", t)
    t = re.sub(r"\s+([,.;:!?])", r"\1", t)
    t = re.sub(r"([,;:])\s*(?=[,;:.])", "", t)
    t = re.sub(r"\(\s*\)", "", t).strip(" ,;")
    if t and re.search(r"[\wÀ-ÿ)\"”’]$", t):
        t += "."
    return t


def formula_falada(t):
    """Fórmula curta e simples vira fala; as complexas ficam só no guia visual."""
    t = t.strip()
    if not t or len(t) > 40 or re.search(r"[^\w\s=+\-−×*/·^²³().,<>≤≥%]", t):
        return ""
    for a, b in (("≤", " menor ou igual a "), ("≥", " maior ou igual a "), ("=", " igual a "), ("+", " mais "),
                 ("−", " menos "), (" - ", " menos "), ("×", " vezes "), ("·", " vezes "), ("*", " vezes "),
                 ("/", " dividido por "), ("²", " ao quadrado"), ("³", " ao cubo"), ("<", " menor que "),
                 (">", " maior que ")):
        t = t.replace(a, b)
    return re.sub(r"\^(\d+)", r" elevado a \1", t)


def tabela_falada(rows):
    """Tabela pequena (até 5 linhas x 4 colunas) lida inteira: 'Linha, coluna: valor; ...'."""
    rows = [r for r in rows if any(c.strip() for c in r)]
    if not (2 <= len(rows) <= 5 and max(len(r) for r in rows) <= 4 and all(len(c) <= 60 for r in rows for c in r))             or any(re.search(r"[A-Za-zÀ-ÿ]{25,}", c) for r in rows for c in r):   # células com palavras grudadas
        return ""
    un = (("ms", "milissegundos"), ("s", "segundos"), ("min", "minutos"), ("h", "horas"), ("kb", "kilobytes"),
          ("mb", "megabytes"), ("gb", "gigabytes"), ("tb", "terabytes"), ("km", "quilômetros"),
          ("kg", "quilos"), ("cm", "centímetros"), ("mm", "milímetros"), ("m", "metros"), ("g", "gramas"))
    for a, b in un:
        rows = [[re.sub(rf"(?<=\d)\s*{a}\b", f" {b}", c, flags=re.I) for c in r] for r in rows]
    h, out = rows[0], []
    for r in rows[1:]:
        pares = [f"{hh}: {v}" if hh else v for hh, v in zip(h[1:], r[1:]) if v]
        out.append((f"{r[0]}, " if r[0] else "") + "; ".join(pares))
    return ". ".join(out)


def run(wd):
    dec = rj(wd / "decisoes.json", {}) or {}
    blocos_dec = dec.get("blocos", {}) or {}
    info = rj(wd / "info.json", {}) or {}
    pular = (set(dec.get("pular", []) or []) | set(info.get("auto_pular", []) or [])) \
        - set(dec.get("manter", []) or [])
    cortar = dec.get("cortar", {}) or {}   # {"002": [["AUTORES", "NOTA DO AUTOR"]]}: remove de A até antes de B
    titulos = dec.get("titulos", {}) or {}
    gpron = rj(ROOT / "pronuncias_global.json", {}) or {}   # aprendido de livros anteriores (run.aprender)
    bpron = {k: desmojibake(v) for k, v in (dec.get("pronuncias", {}) or {}).items()}
    pron = {**gpron, **bpron}
    pron_fn = build_pron(pron)

    out = wd / "03_narracao"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir()
    fontes = [f for f in sorted((wd / "02_limpo").glob("*.md")) if f.stem not in pular]
    alltxt = "\n".join(f.read_text(encoding="utf-8") for f in fontes)
    lowc, capc = {}, {}
    for w in re.findall(r"(?<![\wÀ-ÿ])[a-zà-ÿ]+(?![\wÀ-ÿ])", alltxt):
        lowc[w] = lowc.get(w, 0) + 1
    for par in alltxt.split("\n\n"):
        if not is_head(par):
            for w in CAPS.findall(par) + re.findall(r"(?<![\wÀ-ÿ])([A-Z]{2,6})s(?![\wÀ-ÿ])", par):
                if len(w) >= 2:
                    capc[w] = capc.get(w, 0) + 1
    # siglas soletradas automaticamente (o Claude não precisa listá-las)
    auto = {}
    for w, n in capc.items():
        if 2 <= len(w) <= 6 and w not in pron and n > lowc.get(w.lower(), 0) and not re.fullmatch(r"[IVXLCDM]+", w) \
                and spell_needed(w):
            auto[w] = soletrar(w)
            auto[w + "s"] = soletrar(w) + "s"
    if auto:
        pron = {**auto, **pron}
        pron_fn = build_pron(pron)
    low = (lowc, capc, set(pron))
    voc = {}
    for w in re.findall(r"[\wÀ-ÿ]+", alltxt.lower()):
        voc[w] = voc.get(w, 0) + 1
    blocos = rj(wd / "blocos.json", {}) or {}
    prim = [True]

    def cue(bid):
        b = blocos.get(bid) or {}
        if not b.get("rotulo") or not (b.get("img") or b.get("rows") or b.get("texto") or b.get("legenda")):
            return None
        rot = re.sub(r"(\d+)[.\-–](?=\d)", r"\1 ponto ", b["rotulo"])
        partes = [rot + (f": {b['legenda']}" if b.get("legenda") else "")]
        d = (blocos_dec.get(bid) or "").strip()
        if d:
            partes.append(d)
        elif b["tipo"] == "tabela" and b.get("rows"):
            partes.append(tabela_falada(b["rows"]))
        elif b["tipo"] == "formula":
            partes.append(formula_falada(b.get("texto", "")))
        if prim[0]:
            partes.append("Ao ouvir este sinal, o item está no guia visual, na mesma ordem da narração")
            prim[0] = False
        txt = " ".join(x.strip().rstrip(".") + "." for x in partes if x and x.strip())
        return speak(fix_split(decap(txt, low, False), voc), pron_fn)

    indice = []
    for f in fontes:
        sid = f.stem
        lines = f.read_text(encoding="utf-8").split("\n\n")
        t0 = lines[0].lstrip("# ").strip()
        titulo = titulos.get(sid) or decap(t0, low, is_head(t0))
        fo = wd / "02_original" / f.name   # livro traduzido: "cortar" usa os subtítulos originais
        ref = fo.read_text(encoding="utf-8").split("\n\n") if fo.exists() else lines
        if len(ref) != len(lines):
            ref = lines
        for de, ate in (cortar.get(sid) or []):
            ks = [i for i, x in enumerate(ref[1:], 1) if x.strip().upper().startswith(de.upper())]
            if not ks:
                continue
            i0 = ks[0]
            ke = [i for i, x in enumerate(ref[1:], 1)
                  if i > i0 and ate and x.strip().upper().startswith(ate.upper())]
            lines = lines[:i0] + (lines[ke[0]:] if ke else [])
            ref = ref[:i0] + (ref[ke[0]:] if ke else [])
        # grupos: abertura da seção + um grupo por "CAPÍTULO N" interno (vira marcador próprio no player)
        grupos = [[titulo, speak(titulo, pron_fn), []]]
        body = [p.strip() for p in lines[1:]]
        i = 0
        while i < len(body):
            p = body[i]
            i += 1
            m = re.fullmatch(r"\[\[([FTCM]\d+)\]\]", p)
            if m:
                c = cue(m.group(1))
                if c:
                    grupos[-1][2].append(f"@@ {m.group(1)}|{c}")
                    continue
                p = (blocos_dec.get(m.group(1)) or "").strip()
            else:
                p = re.sub(r"\[\[[FTCM]\d+\]\]", " ", p)
            if not p or ORFAO.fullmatch(p):
                continue
            p = re.sub(r"\s?\[N[ATE]\]", "", p)
            mc = CAP_INT.fullmatch(p)
            num = None
            if mc:
                num = mc.group(1)
                if not num and i < len(body) and ORFAO.fullmatch(body[i]):
                    num = body[i].strip(" .)")
            if mc and num:
                if not mc.group(1):
                    i += 1
                if num.isalpha() and num.lower() not in lowc and re.fullmatch(r"[ivxlc]+", num, re.I):
                    num = num.upper()
                nome = ""
                while i < len(body) and (ORFAO.fullmatch(body[i]) or not re.search(r"[A-Za-zÀ-ÿ]", body[i])):
                    i += 1
                if i < len(body) and is_head(body[i]) and not CAP_INT.fullmatch(body[i]):
                    nome = decap(re.sub(r"\s?\[N[ATE]\]", "", body[i]), low, True).rstrip(". ")
                    i += 1
                disp = f"Capítulo {num}" + (f": {nome}" if nome else "")
                fal = speak(f"Capítulo {num}." + (f" {nome}" if nome else ""), pron_fn)
                grupos.append([disp, fal, []])
                continue
            head = is_head(p)
            p = fix_split(decap(p, low, head), voc)
            s = speak(p, pron_fn)
            if len(re.sub(r"[^\wÀ-ÿ]", "", s)) >= 2:
                grupos[-1][2].append(("## " if head else "") + s)
        for k, (disp, fal, paras) in enumerate(grupos):
            if not paras:
                continue
            gid = sid if k == 0 else f"{sid}-{k:02d}"
            (out / f"{gid}.md").write_text(f"# {fal}\n\n" + "\n\n".join(paras), encoding="utf-8")
            indice.append({"id": gid, "titulo": disp, "falado": fal})
    wj(out / "indice.json", indice)
    log(wd, f"Narração pronta: {len(indice)} seções ({len(pular)} puladas), {len(pron)} pronúncias aplicadas")
    # relatório de qualidade automático (evita o Claude ter que ler o texto)
    allt = "\n".join(f.read_text(encoding="utf-8") for f in sorted(out.glob("*.md")))
    allt = re.sub(r"(?m)^(?:#+ |@@ \w+\|)", "", re.sub(r"(?m)^# .*$", "", allt))
    dig = collections.Counter(re.findall(r"[\wÀ-ÿ$€£]*\d[\wÀ-ÿ]*", allt))
    sim = collections.Counter(re.findall(r"[^\w\sÀ-ÿ.,;:!?'’\"“”()\-–—…/]", allt))
    lig = collections.Counter(re.findall(r"[\wÀ-ÿ]*[a-zà-ÿ][HI&][a-zà-ÿ][\wÀ-ÿ]*", allt))
    moj = collections.Counter(re.findall(r"[\wÀ-ÿ]*[ÃÂ][\x80-\xbfŒ-™][\wÀ-ÿ]*", allt))
    q = {"numeros": dict(dig.most_common(8)), "simbolos": dict(sim.most_common(8)),
         "ligaduras": dict(lig.most_common(5)), "mojibake": dict(moj.most_common(5))}
    wj(wd / "qualidade.json", q)   # lido pelo resumo (antes de gerar) e pelo histórico global (run.melhorias)
    nomes = {"numeros": "números não convertidos", "simbolos": "símbolos restantes",
             "ligaduras": "possíveis ligaduras quebradas", "mojibake": "texto corrompido"}
    for k, v in q.items():
        if v:
            log(wd, f"AVISO qualidade: {nomes[k]} {v}")
    return indice
