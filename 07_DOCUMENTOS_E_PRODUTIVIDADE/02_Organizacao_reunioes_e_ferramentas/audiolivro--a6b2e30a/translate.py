"""Etapa 2b: se o livro não estiver em português, traduz 02_limpo para pt-BR (Google Tradutor grátis, sem tokens).
Tradução neural por parágrafo inteiro (o contexto resolve expressões idiomáticas), retomável via cache,
unidades imperiais convertidas para o sistema métrico. Originais ficam em 02_original."""
import hashlib
import json
import re
import shutil
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from common import log, rj, wj

URL = "https://translate.googleapis.com/translate_a/single"
MAX = 4500
STOP = {
    "pt": "que não uma para com você está são também muito isso pelo pela mais quando seu sua então".split(),
    "en": "the and that with you this from have are was which their would there about what".split(),
    "es": "que una para con usted está son también muy pero cuando su entonces los del".split(),
    "fr": "les des une pour avec vous est sont aussi très mais quand leur dans pas".split(),
    "de": "und die der das nicht mit sie ist sind auch sehr aber wenn ihr ein".split(),
    "it": "che una per con lei sono anche molto ma quando loro della degli non gli".split(),
}


def detect_lang(text):
    words = re.findall(r"[a-zà-ÿ]+", text[:200000].lower())
    score = {k: sum(1 for w in words if w in set(v)) for k, v in STOP.items()}
    return max(score, key=score.get) if words else "pt"


def _req(text, tries=6):
    data = urllib.parse.urlencode({"client": "gtx", "sl": "auto", "tl": "pt", "dt": "t", "q": text}).encode()
    for k in range(tries):
        try:
            r = urllib.request.Request(URL, data=data, headers={"User-Agent": "Mozilla/5.0"})
            j = json.load(urllib.request.urlopen(r, timeout=60))
            return "".join(x[0] for x in j[0] if x and x[0])
        except Exception:
            time.sleep(3 * (k + 1) ** 2)
    raise SystemExit("ERRO: tradutor indisponível (rede/limite). Rode de novo mais tarde; o progresso fica salvo.")


def _batches(paras):
    cur, size = [], 0
    for p in paras:
        if cur and size + len(p) + 2 > MAX:
            yield cur
            cur, size = [], 0
        cur.append(p)
        size += len(p) + 2
    if cur:
        yield cur


def _split_long(p):
    if len(p) <= MAX:
        return [p]
    out, cur = [], ""
    for s in re.split(r"(?<=[.!?…;])\s+", p):
        if cur and len(cur) + len(s) + 1 > MAX:
            out.append(cur)
            cur = ""
        cur = f"{cur} {s}".strip()
    return out + ([cur] if cur else [])


def _fmt(v):
    s = str(round(v) if v >= 10 else round(v, 1)).replace(".", ",")
    return s[:-2] if s.endswith(",0") else s


UNID = [  # (regex do número + unidade em pt já traduzida, fator, unidade métrica)
    (r"milhas?", 1.609, "quilômetros"), (r"jardas?", 0.914, "metros"), (r"pés", 0.3048, "metros"),
    (r"polegadas?", 2.54, "centímetros"), (r"libras?(?! esterlinas)", 0.4536, "quilos"),
    (r"onças?", 28.35, "gramas"), (r"galões|galão", 3.785, "litros"),
]


def metric(t):
    num = r"(\d+(?:[.,]\d+)?)"
    for u, f, m in UNID:
        t = re.sub(rf"\b{num}\s?{u}\b",
                   lambda x, f=f, m=m: f"{_fmt(float(x.group(1).replace(',', '.')) * f)} {m}", t)
    t = re.sub(rf"{num}\s?°\s?F\b|{num} graus Fahrenheit",
               lambda x: f"{_fmt((float((x.group(1) or x.group(2)).replace(',', '.')) - 32) / 1.8)} graus Celsius", t)
    return t


def _idioms():
    """Expressões idiomáticas inglesas -> sentido literal em inglês (o tradutor então acerta). Zero tokens."""
    from common import ROOT
    d = rj(ROOT / "idiomas_en.json", {}) or {}
    rules = []
    for forms, rest, mean in d.get("verbos", []):
        ms = mean.split("|")
        last = ms[-1].split(" ", 1)
        suf = " " + last[1] if len(last) > 1 else ""
        ms = [x + suf for x in ms[:-1] + [last[0]]]
        for f, m in zip(forms.split("|"), ms):
            rules.append((re.compile(rf"\b{f} {rest}\b", re.I), m))
    for k, v in d.get("fixas", {}).items():
        rules.append((re.compile(rf"\b{k}\b", re.I), v))
    return rules


def metric_en(t):
    """Converte unidades imperiais no texto inglês ANTES de traduzir (o tradutor erra 'pounds' -> 'quilos')."""
    num = r"(\d+(?:,\d{3})*(?:\.\d+)?)"
    val = lambda s: float(s.replace(",", ""))
    en = [(r"miles?", 1.609, "kilometers"), (r"yards?", 0.914, "meters"), (r"(?:feet|foot|ft)", 0.3048, "meters"),
          (r"inch(?:es)?", 2.54, "centimeters"), (r"(?:pounds?|lbs?\.?)", 0.4536, "kilograms"),
          (r"ounces?|oz\.?", 28.35, "grams"), (r"gallons?", 3.785, "liters")]
    for u, f, m in en:
        t = re.sub(rf"\b{num}[\s-]?{u}(?![\w])",
                   lambda x, f=f, m=m: f"{_fmt(val(x.group(1)) * f).replace(',', '.')} {m}", t)
    t = re.sub(rf"{num}\s?°\s?F\b|{num} degrees Fahrenheit",
               lambda x: f"{_fmt((val(x.group(1) or x.group(2)) - 32) / 1.8).replace(',', '.')} degrees Celsius", t)
    return t


def run(wd, lang):
    src, dst = wd / "02_original", wd / "02_limpo"
    if not src.exists():
        shutil.copytree(dst, src)
    cpath = wd / "traducao_cache.json"
    cache = rj(cpath, {}) or {}
    files = sorted(src.glob("*.md"))
    docs = {f.name: f.read_text(encoding="utf-8").split("\n\n") for f in files}
    key = lambda p: hashlib.md5(p.encode()).hexdigest()
    todo = []
    for paras in docs.values():
        for p in paras:
            p = re.sub(r"\[\[[FTCM]\d+\]\]", " ", p.lstrip("# ")) if not re.fullmatch(r"\[\[[FTCM]\d+\]\]", p) else ""
            for piece in _split_long(p.strip()):
                if piece and key(piece) not in cache and re.search(r"[A-Za-zÀ-ÿ]", piece):
                    todo.append(piece)
    todo = list(dict.fromkeys(todo))
    log(wd, f"Tradução ({lang}→pt-BR): {len(todo)} trechos a traduzir")

    rules = _idioms() if lang == "en" else []

    def prep(p):
        for rx, m in rules:
            p = rx.sub(m, p)
        return metric_en(p) if lang == "en" else p

    def job(batch):
        src_txt = [prep(p) for p in batch]
        res = _req("\n\n".join(src_txt)).split("\n\n")
        if len(res) != len(batch):
            res = [_req(p) for p in src_txt]
        return dict(zip((key(p) for p in batch), (r.strip() for r in res)))

    done = 0
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(job, list(_batches(todo))):
            cache.update(r)
            done += len(r)
            if done % 300 < len(r):
                wj(cpath, cache, compact=True)
                log(wd, f"Tradução {done}/{len(todo)}")
    wj(cpath, cache, compact=True)

    for name, paras in docs.items():
        out = []
        for p in paras:
            if re.fullmatch(r"\[\[[FTCM]\d+\]\]", p):
                out.append(p)
                continue
            head = "# " if p.startswith("# ") else ""
            body = re.sub(r"\[\[[FTCM]\d+\]\]", " ", p.lstrip("# ")).strip()
            tr = " ".join(cache.get(key(x), x) for x in _split_long(body)) if body else ""
            out.append(head + metric(tr))
        (dst / name).write_text("\n\n".join(out), encoding="utf-8")
    # legendas e células de tabelas pequenas (narradas e mostradas no guia)
    bp = wd / "blocos.json"
    bl = rj(bp, {}) or {}
    pend = [b for b in bl.values() if not b.get("traduzido")]
    textos = {x for b in pend for x in [b.get("legenda") or ""] + [c for r in (b.get("rows") or [])[:6] for c in r]
              if re.search(r"[A-Za-zÀ-ÿ]{2}", x) and key(x) not in cache}
    if textos:
        for lote in _batches(list(textos)):
            cache.update(job(lote))
        wj(cpath, cache, compact=True)
    tr_ = lambda x: metric(cache.get(key(x), x)) if x else x
    for b in pend:
        b["legenda"] = tr_(b.get("legenda") or "")
        if b.get("rows") and len(b["rows"]) <= 6:
            b["rows"] = [[tr_(c) for c in r] for r in b["rows"]]
        b["traduzido"] = True
    if pend:
        wj(bp, bl)
    info = rj(wd / "info.json", {})
    if "titulo_original" not in info:
        info["titulo_original"] = info.get("titulo", "")
        info["titulo"] = _req(info["titulo"]) if info.get("titulo") else info.get("titulo")
        wj(wd / "info.json", info)
    log(wd, f"Tradução pronta: {len(docs)} seções em pt-BR")
