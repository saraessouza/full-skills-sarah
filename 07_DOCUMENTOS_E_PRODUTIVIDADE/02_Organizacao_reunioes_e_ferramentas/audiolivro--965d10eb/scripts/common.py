"""Utilitários compartilhados do pipeline de audiolivros."""
import json
import os
import re
import shutil
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
LIVROS = ROOT / "livros"


def load_config():
    cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8-sig"))
    # aceita "~/Audiolivros" ou "%USERPROFILE%\\Audiolivros"
    cfg["pasta_saida"] = os.path.expanduser(os.path.expandvars(cfg.get("pasta_saida") or "~/Audiolivros"))
    return cfg


def rj(path, default=None):
    p = Path(path)
    if not p.exists():
        return default
    return json.loads(p.read_text(encoding="utf-8-sig"))


def wj(path, data, compact=False):
    kw = {"separators": (",", ":")} if compact else {"indent": 1}
    Path(path).write_text(json.dumps(data, ensure_ascii=False, **kw), encoding="utf-8")


def find_bin(name):
    p = shutil.which(name)
    if p:
        return p
    local = Path(os.environ.get("LOCALAPPDATA", ""))
    link = local / "Microsoft" / "WinGet" / "Links" / f"{name}.exe"
    if link.exists():
        return str(link)
    for c in (local / "Microsoft" / "WinGet" / "Packages").glob(f"Gyan.FFmpeg*/**/bin/{name}.exe"):
        return str(c)
    raise SystemExit(f"ERRO: {name} não encontrado. Rode: winget install Gyan.FFmpeg")


def run_cmd(args):
    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise RuntimeError(f"Falhou: {' '.join(map(str, args[:6]))}...\n{r.stderr[-2000:]}")
    return r.stdout


def duration(path):
    out = run_cmd([find_bin("ffprobe"), "-v", "error", "-show_entries", "format=duration",
                   "-of", "default=nw=1:nk=1", str(path)])
    return float(out.strip())


def slugify(s, maxlen=60):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = re.sub(r"[^\w\s-]", "", s).strip().lower()
    return re.sub(r"[\s_-]+", "-", s)[:maxlen].strip("-") or "livro"


def safe_filename(s, maxlen=120):
    s = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", s).strip(" .")
    return s[:maxlen] or "Audiolivro"


def log(wd, msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    with open(Path(wd) / "log.txt", "a", encoding="utf-8") as f:
        f.write(line + "\n")


def norm_titulo(s):
    """Chave estável de título de seção (sem acento, número ou pontuação) para o aprendizado global."""
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z ]", " ", s)).strip()[:40]


def desmojibake(s):
    """Desfaz UTF-8 lido como cp1252 ('CoraÃ§Ã£o' -> 'Coração')."""
    if not isinstance(s, str) or not re.search(r"[ÃÂ][\x80-\xbfŒ-™]", s):
        return s
    try:
        return s.encode("cp1252").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return s


def fmt_dur(sec):
    sec = int(sec)
    return f"{sec // 3600}h{(sec % 3600) // 60:02d}min"
