"""Etapa 4: divide em trechos/faixas e gera o áudio com Edge TTS (grátis), retomável e com checagem."""
import asyncio
import hashlib
import math
import re
import time

import edge_tts

from common import log, rj, wj
from normalize import card

CPS = 15.0           # caracteres por segundo estimados (para dividir faixas)
MAX_CHUNK = 2500     # caracteres por requisição


def split_long(p):
    if len(p) <= MAX_CHUNK:
        return [p]
    sents = re.split(r"(?<=[.!?…;])\s+", p)
    out, cur = [], ""
    for s in sents:
        while len(s) > MAX_CHUNK:  # frase gigante: corta em vírgula/espaço
            cut = s.rfind(", ", 0, MAX_CHUNK)
            cut = cut if cut > 200 else s.rfind(" ", 0, MAX_CHUNK)
            out.append(s[:cut + 1].strip())
            s = s[cut + 1:].strip()
        if cur and len(cur) + len(s) + 1 > MAX_CHUNK:
            out.append(cur)
            cur = s
        else:
            cur = f"{cur} {s}".strip()
    if cur:
        out.append(cur)
    return out


def plan(wd, cfg, voz, rate):
    indice = rj(wd / "03_narracao" / "indice.json", [])
    fm = cfg.get("faixa_max_min") or 0   # 0 = sem divisão: uma faixa por capítulo
    max_chars = fm * 60 * CPS if fm > 0 else float("inf")
    tracks = []

    def fname(text, kind):
        h = hashlib.md5(f"{voz}|{rate}|{PITCH}|{kind}|{text}".encode()).hexdigest()[:12]
        return f"{h}.mp3"

    for sec in indice:
        raw = (wd / "03_narracao" / f"{sec['id']}.md").read_text(encoding="utf-8").split("\n\n")
        falado = raw[0].lstrip("# ").strip()
        chunks = [c for p in raw[1:] if p.strip()
                  for c in ([p.strip()] if p.startswith(("## ", "@@ ")) else split_long(p.strip()))]
        total = sum(len(c) for c in chunks)
        nparts = max(1, math.ceil(total / max_chars))
        target = total / nparts
        parts, cur, acc = [], [], 0
        for c in chunks:
            if cur and acc >= target and len(parts) < nparts - 1:
                parts.append(cur)
                cur, acc = [], 0
            cur.append(c)
            acc += len(c)
        if cur:
            parts.append(cur)
        n = len(parts)
        for k, body in enumerate(parts, 1):
            head = falado if k == 1 else f"Parte {card(k)} de {card(n)}."
            if k == 1 and n > 1:
                head = f"{falado} Parte um de {card(n)}."
            items = [{"tipo": "titulo", "texto": head, "arquivo": fname(head, "t")}]
            for c in body:
                if c.startswith("@@ "):
                    bid, txt = c[3:].split("|", 1)
                    items.append({"tipo": "visual", "id": bid, "texto": txt, "arquivo": fname(txt, "v")})
                elif c.startswith("## "):
                    items.append({"tipo": "sub", "texto": c[3:], "arquivo": fname(c[3:], "s")})
                else:
                    items.append({"tipo": "corpo", "texto": c, "arquivo": fname(c, "c")})
            title = sec["titulo"] + (f" ({k}/{n})" if n > 1 else "")
            tracks.append({"titulo": title, "itens": items})
    return tracks


PITCH = "+0Hz"   # tom: definido por config.json ("tom"), ex.: "-6Hz" = mais grave


async def synth(text, voz, rate, path):
    await edge_tts.Communicate(text, voz, rate=rate, pitch=PITCH).save(str(path))


def ok_audio(path, text):
    if not path.exists() or path.stat().st_size < 1200:
        return False
    dur = path.stat().st_size * 8 / 48000  # mp3 48 kbps
    if len(text) < 60:
        return dur > 0.3
    return 7 <= len(text) / dur <= 26


async def gen_all(jobs, voz, rate, conc, wd):
    sem = asyncio.Semaphore(conc)
    done, fails, t0 = 0, [], time.time()
    total = len(jobs)

    async def one(job):
        nonlocal done
        path, text = job
        async with sem:
            for attempt in range(6):
                try:
                    tmp = path.with_suffix(".part")
                    await synth(text, voz, rate, tmp)
                    if ok_audio(tmp, text) or attempt >= 2:
                        tmp.replace(path)
                        if not ok_audio(path, text):
                            log(wd, f"AVISO: trecho suspeito mantido ({len(text)} car.): {text[:60]}…")
                        break
                except Exception as e:  # rede, limite, NoAudioReceived
                    if attempt == 5:
                        fails.append(job)
                        log(wd, f"FALHA trecho ({type(e).__name__}): {text[:60]}…")
                        return
                    await asyncio.sleep(min(60, 2 ** (attempt + 1)))
            done += 1
            if done % 100 == 0 or done == total:
                el = time.time() - t0
                eta = el / done * (total - done)
                log(wd, f"TTS {done}/{total} ({done * 100 // total}%) — faltam ~{int(eta // 60)} min")

    await asyncio.gather(*(one(j) for j in jobs))
    return fails


async def voice_ok(voz, rate, path):
    for _ in range(3):
        try:
            await synth("Teste de voz.", voz, rate, path)
            if path.exists() and path.stat().st_size > 1000:
                return True
        except Exception:
            await asyncio.sleep(3)
    return False


def run(wd, cfg, voz=None, rate=None):
    global PITCH
    PITCH = (cfg.get("tom") or "+0Hz") if voz in (None, cfg["voz"]) else "+0Hz"   # tom vale só p/ a voz padrão
    voz = voz or cfg["voz"]
    rate = rate or cfg["velocidade"]
    adir = wd / "04_audio"
    adir.mkdir(exist_ok=True)
    probe = adir / "_teste.mp3"
    if not asyncio.run(voice_ok(voz, rate, probe)):
        log(wd, f"AVISO: voz {voz} indisponível; usando {cfg['voz_reserva']}")
        voz = cfg["voz_reserva"]
        PITCH = "+0Hz"
        if not asyncio.run(voice_ok(voz, rate, probe)):
            raise SystemExit("ERRO: Edge TTS inacessível (sem internet ou serviço fora). Rode de novo mais tarde; "
                             "o progresso fica salvo.")
    probe.unlink(missing_ok=True)

    tracks = plan(wd, cfg, voz, rate)
    jobs, seen = [], set()
    for tr in tracks:
        for it in tr["itens"]:
            p = adir / it["arquivo"]
            if it["arquivo"] not in seen and not (p.exists() and p.stat().st_size > 1000):
                jobs.append((p, it["texto"]))
            seen.add(it["arquivo"])
    log(wd, f"TTS: {len(tracks)} faixas, {len(seen)} trechos ({len(seen) - len(jobs)} já prontos), voz {voz}")
    fails = asyncio.run(gen_all(jobs, voz, rate, cfg["concorrencia"], wd))
    if fails:
        log(wd, f"Repetindo {len(fails)} trechos com falha, um por vez…")
        fails = asyncio.run(gen_all(fails, voz, rate, 1, wd))
    if fails:
        raise SystemExit(f"ERRO: {len(fails)} trechos não foram gerados. Rode o mesmo comando de novo; "
                         "só o que falta será gerado.")
    wj(wd / "manifesto.json", {"voz": voz, "velocidade": rate, "tom": PITCH, "faixas": tracks})
    return tracks
