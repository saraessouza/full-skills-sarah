"""Etapa 5: monta faixas (pausas + loudnorm), gera .m4b com capítulos e capa e copia para a pasta de saída."""
import hashlib
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from common import duration, find_bin, fmt_dur, log, rj, run_cmd, safe_filename, wj


def esc_meta(s):
    for ch in ("\\", "=", ";", "#", "\n"):
        s = s.replace(ch, "\\" + ch)
    return s


def concat_line(p):
    return "file '" + str(p).replace("\\", "/").replace("'", "'\\''") + "'\n"


def encurtar(ff, adir, man, cap):
    """Limita as pausas internas da voz (fim de frase ~0,9 s no Antonio) sem tocar nas vírgulas."""
    if not cap:
        return adir
    cdir = adir / f"_p{int(cap * 100)}"
    cdir.mkdir(exist_ok=True)
    nomes = {it["arquivo"] for tr in man["faixas"] for it in tr["itens"]}
    falta = [n for n in nomes if not (cdir / n).exists()]

    def um(n):
        tmp = cdir / (n + ".tmp.mp3")
        run_cmd([ff, "-y", "-v", "error", "-i", str(adir / n), "-af",
                 f"silenceremove=stop_periods=-1:stop_duration={cap}:stop_threshold=-40dB",
                 "-c:a", "libmp3lame", "-b:a", "48k", str(tmp)])
        tmp.replace(cdir / n)

    with ThreadPoolExecutor(4) as ex:
        list(ex.map(um, falta))
    return cdir


def mmss(t):
    t = int(t)
    return f"{t // 3600}:{t % 3600 // 60:02d}:{t % 60:02d}" if t >= 3600 else f"{t // 60}:{t % 60:02d}"


def guia(wd, info, entradas, destino):
    """PDF vertical para iPhone: 1 item por página, na ordem da narração, com índice por capítulo."""
    import html
    import pymupdf
    bl = rj(wd / "blocos.json", {}) or {}
    ents = [e for e in entradas if e[0] in bl]
    if not ents:
        return None
    W, H, M = 390, 844, 18
    esc = html.escape
    sans = "font-family:sans-serif;"
    caps = []
    for k, (_, ti, tt, _) in enumerate(ents):
        if not caps or caps[-1][0] != ti:
            caps.append([ti, tt, k, 0])
        caps[-1][3] += 1
    L1, L2 = 22, 34
    nidx = 1 + max(0, -(-(len(caps) - L1) // L2))
    doc = pymupdf.open()
    pg = doc.new_page(width=W, height=H)
    pg.insert_htmlbox(pymupdf.Rect(M, M, W - M, 150),
                      f"<div style='{sans}'><p style='font-size:22px;font-weight:bold;margin:0'>{esc(info['titulo'])}</p>"
                      f"<p style='font-size:15px;color:#555;margin:6px 0 14px 0'>Guia visual · {len(ents)} itens</p>"
                      "<p style='font-size:14px;margin:0'>Quando ouvir o <b>sinal sonoro</b>, passe para a "
                      "<b>próxima página</b>: os itens estão na mesma ordem da narração.</p>"
                      "<p style='font-size:13px;color:#555'>Toque num capítulo para pular até ele.</p></div>")
    y, linha = 170, 0
    toc, links = [[1, "Índice", 1]], []
    for ti, tt, k0, n in caps:
        if (linha == L1 and len(doc) == 1) or (linha == L2 and len(doc) > 1):
            pg, y, linha = doc.new_page(width=W, height=H), 40, 0
        alvo = nidx + k0
        txt = (tt if len(tt) <= 46 else tt[:45] + "…") + f"  ({n})"
        pg.insert_text((M, y), txt, fontsize=12, fontname="helv", color=(0.05, 0.3, 0.7))
        links.append((len(doc) - 1, alvo, pymupdf.Rect(M, y - 13, W - M, y + 6)))
        toc.append([1, tt, alvo + 1])
        y += 24
        linha += 1
    while len(doc) < nidx:
        doc.new_page(width=W, height=H)
    for k, (bid, ti, tt, t) in enumerate(ents):
        b = bl[bid]
        pg = doc.new_page(width=W, height=H)
        pg.insert_htmlbox(pymupdf.Rect(M, M, W - M, 84),
                          f"<div style='{sans}'><span style='font-size:28px;font-weight:bold'>{esc(b['rotulo'])}</span><br>"
                          f"<span style='font-size:12px;color:#666'>{esc(tt[:60])} · aos {mmss(t)}</span></div>")
        top, fim = 92, H - 40
        leg = (b.get("legenda") or "").strip()
        espaco_leg = 0 if not leg else min(220, 40 + len(leg) // 2)
        area = pymupdf.Rect(M, top, W - M, fim - espaco_leg)
        img = b.get("img")
        y_fim = top
        if img and Path(img).exists():
            pm = pymupdf.Pixmap(img)
            esc_w = area.width / pm.width
            h_img = min(area.height, pm.height * esc_w)
            r = pymupdf.Rect(M, top, W - M, top + h_img)
            pg.insert_image(r, filename=img, keep_proportion=True)
            y_fim = r.y1
        elif b.get("rows"):
            linhas = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in b["rows"])
            pg.insert_htmlbox(area, f"<table style='{sans}font-size:12px;border-collapse:collapse' border='1' "
                                    f"cellpadding='4'>{linhas}</table>")
            y_fim = area.y1
        elif b.get("texto"):
            pg.insert_htmlbox(area, f"<pre style='font-size:11px'>{esc(b['texto'])}</pre>")
            y_fim = area.y1
        if leg:
            pg.insert_htmlbox(pymupdf.Rect(M, y_fim + 12, W - M, fim),
                              f"<p style='{sans}font-size:14px;margin:0'>{esc(leg)}</p>")
        pg.insert_text((M, H - 18), f"{k + 1} de {len(ents)}", fontsize=9, fontname="helv", color=(0.5, 0.5, 0.5))
    for pno, alvo, r in links:
        doc[pno].insert_link({"kind": pymupdf.LINK_GOTO, "page": alvo, "from": r})
    doc.set_toc(toc)
    destino.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(destino), garbage=3, deflate=True)
    return len(ents)


def run(wd, cfg, limpar=False):
    ff = find_bin("ffmpeg")
    man = rj(wd / "manifesto.json")
    info = rj(wd / "info.json")
    adir, tdir = wd / "04_audio", wd / "05_faixas"
    tdir.mkdir(exist_ok=True)

    sil = {}
    for nome, seg in (("par", cfg["pausa_paragrafo"]), ("tit", cfg["pausa_titulo"]), ("cap", cfg["pausa_capitulo"])):
        p = adir / f"_sil_{nome}_{seg}.mp3"
        if not p.exists():
            run_cmd([ff, "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", str(seg),
                     "-c:a", "libmp3lame", "-b:a", "48k", str(p)])
        sil[nome] = p
    sinal = adir / "_sinal.mp3"   # aviso curto e sempre igual: "olhe o guia visual"
    if not sinal.exists():
        run_cmd([ff, "-y", "-v", "error", "-f", "lavfi", "-i",
                 "aevalsrc='0.35*sin(2*PI*880*t)*exp(-14*t)+0.35*sin(2*PI*1318.5*t)*exp(-9*(t-0.13))*gte(t,0.13)'"
                 ":s=24000:d=0.65", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "48k", str(sinal)])
    est = lambda f: f.stat().st_size * 8 / 48000
    marcas = []

    vdir = encurtar(ff, adir, man, cfg.get("pausa_max_fala", 0))
    faixas, cursor, chapters = [], 0.0, []
    tempos = {"caps": [], "itens": []}   # minuto -> trecho (run.py trecho: feedback do ouvinte)
    total = len(man["faixas"])
    for i, tr in enumerate(man["faixas"], 1):
        seq, locais, itens_t, acc = [], [], [], 0.0
        for k, it in enumerate(tr["itens"]):
            if it["tipo"] == "visual":
                locais.append((it["id"], acc))
                seq.append(sinal)
                acc += est(sinal)
            itens_t.append((acc, it["arquivo"]))
            last = k == len(tr["itens"]) - 1
            nxt = None if last else tr["itens"][k + 1]["tipo"]
            for f in (vdir / it["arquivo"], sil["cap"] if last else sil["tit"] if it["tipo"] in ("titulo", "sub", "visual")
                      or nxt in ("sub", "visual") else sil["par"]):
                seq.append(f)
                acc += est(f)
        h = hashlib.md5("".join(map(str, seq)).encode() + (cfg["loudnorm"] + cfg["bitrate"] + "24k").encode()).hexdigest()[:10]
        out = tdir / f"{i:03d}_{h}.m4a"
        if not out.exists():
            lst = tdir / f"{i:03d}.txt"
            lst.write_text("".join(concat_line(p) for p in seq), encoding="utf-8")
            tmp = out.with_suffix(".tmp.m4a")
            run_cmd([ff, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                     "-af", f"loudnorm={cfg['loudnorm']}", "-ar", "24000", "-ac", "1",
                     "-c:a", "aac", "-b:a", cfg["bitrate"], str(tmp)])
            tmp.replace(out)
            lst.unlink(missing_ok=True)
            if i % 10 == 0 or i == total:
                log(wd, f"Montagem: faixa {i}/{total}")
        d = duration(out)
        fator = d / max(acc, 1)
        marcas += [(bid, i, tr["titulo"], off * fator) for bid, off in locais]
        tempos["itens"] += [[round(cursor + off * fator, 1), arq] for off, arq in itens_t]
        tempos["caps"].append([round(cursor, 1), tr["titulo"]])
        chapters.append((cursor, cursor + d, tr["titulo"]))
        cursor += d
        faixas.append(out)

    wj(wd / "tempos.json", tempos, compact=True)
    titulo, autor = info["titulo"], info.get("autor") or ""
    meta = wd / "metadados.txt"
    txt = f";FFMETADATA1\ntitle={esc_meta(titulo)}\nalbum={esc_meta(titulo)}\nartist={esc_meta(autor)}\n" \
          f"album_artist={esc_meta(autor)}\ngenre=Audiobook\n"
    for a, b, t in chapters:
        txt += f"\n[CHAPTER]\nTIMEBASE=1/1000\nSTART={int(a * 1000)}\nEND={int(b * 1000)}\ntitle={esc_meta(t)}\n"
    meta.write_text(txt, encoding="utf-8")
    lst = wd / "faixas.txt"
    lst.write_text("".join(concat_line(p) for p in faixas), encoding="utf-8")

    nome = safe_filename(f"{titulo} - {autor}" if autor else titulo)
    sdir = wd / "saida"
    sdir.mkdir(exist_ok=True)
    final = sdir / f"{nome}.m4b"
    cmd = [ff, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(meta)]
    capa = info.get("capa")
    if capa and Path(capa).exists():
        cmd += ["-i", capa, "-map", "0:a", "-map", "2:v", "-c:v", "mjpeg", "-pix_fmt", "yuvj420p",
                "-vf", "scale='min(800,iw)':-2", "-disposition:v:0", "attached_pic"]
    else:
        cmd += ["-map", "0:a"]
    cmd += ["-map_metadata", "1", "-map_chapters", "1", "-c:a", "copy", "-movflags", "+faststart",
            "-f", "mp4", str(final)]
    try:
        run_cmd(cmd)
    except RuntimeError:
        if capa:  # capa problemática: gera sem capa
            log(wd, "AVISO: capa não pôde ser embutida; gerando sem capa")
            i = cmd.index("-i", cmd.index(str(meta)))
            cmd2 = cmd[:i] + ["-map", "0:a"] + cmd[cmd.index("-map_metadata"):]
            run_cmd(cmd2)
        else:
            raise

    dest_dir = Path(cfg["pasta_saida"])
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / final.name
    shutil.copy2(final, dest)
    if marcas:
        g = sdir / f"{nome} - guia visual.pdf"
        n = guia(wd, info, marcas, g)
        if n:
            shutil.copy2(g, dest_dir / g.name)
            log(wd, f"GUIA: {dest_dir / g.name} | {n} itens")
    if limpar:
        shutil.rmtree(adir, ignore_errors=True)
        shutil.rmtree(tdir, ignore_errors=True)
    size = final.stat().st_size / 1e6
    log(wd, f"PRONTO: {dest} | {fmt_dur(cursor)} | {len(chapters)} faixas | {size:.0f} MB")
    return dest, cursor, len(chapters)
