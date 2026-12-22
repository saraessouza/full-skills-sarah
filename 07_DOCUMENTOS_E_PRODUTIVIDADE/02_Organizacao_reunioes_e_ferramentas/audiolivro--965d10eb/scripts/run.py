"""Orquestrador do pipeline de audiolivros.

Uso (fluxo econômico, 2 chamadas do Claude por livro):
  run.py auto <arquivo.pdf|.epub>      extrai e imprime um resumo curto (só o que exige julgamento)
  run.py gerar <slug> [--stdin]        grava decisões (JSON via stdin, opcional) e inicia a geração
                                       em segundo plano, desacoplada do Claude; avisa no Windows ao terminar
  run.py status                        uma linha com o andamento do livro mais recente
Outros: setup | extrair <arquivo> | resto <slug> [--voz V] [--velocidade +10%] [--limpar] | tudo <arquivo>
"""
import argparse
import ctypes
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from common import LIVROS, ROOT, desmojibake, find_bin, fmt_dur, load_config, log, norm_titulo, rj, slugify, wj

# títulos que nunca viram regra de pular global, mesmo se pulados num livro
NUNCA_APRENDER = {"introducao", "prefacio", "epilogo", "conclusao", "prologo", "apresentacao", "posfacio"}


def setup():
    cfg = load_config()
    import edge_tts, ebooklib, num2words, pymupdf, bs4  # noqa: F401
    print("ffmpeg:", find_bin("ffmpeg"))
    print("ffprobe:", find_bin("ffprobe"))
    Path(cfg["pasta_saida"]).mkdir(parents=True, exist_ok=True)
    print("saída:", cfg["pasta_saida"])
    print("SETUP OK")


def extrair(arquivo):
    import extract
    src = Path(arquivo.strip('"'))
    if not src.exists():
        raise SystemExit(f"ERRO: arquivo não encontrado: {src}")
    wd = LIVROS / slugify(src.stem)
    wd.mkdir(parents=True, exist_ok=True)
    (wd / "log.txt").write_text("", encoding="utf-8")
    extract.run(src, wd)
    return wd


DUVIDA_RE = re.compile(
    r"(?i)^(gloss|notas?\b|ap[êe]ndice|anexo|agradec|ep[íi]grafe|cita[çc]|elogio|depoimento|o que .{0,30}diz|"
    r"aos leitores|nota (do|da|ao|à|dos)|fontes|leituras|posf|cronologia|[íi]ndice|refer|bibliog|cr[ée]dito|"
    r"sobre |dedicat|leia tamb|outros t[íi]tulos|perguntas|guia de|recursos|exerc[íi]cio|question|ficha)")


def resumo(wd, revisar=False):
    """Saída mínima para o Claude decidir (substitui a leitura do revisar.json).
    Sem nada para decidir, já inicia a geração: o livro sai com 1 comando e zero tokens de decisão."""
    r = rj(wd / "revisar.json", {}) or {}
    pend = []
    c = lambda s, n: re.sub(r"\s+", " ", str(s or ""))[:n]
    out = [f"SLUG: {wd.name}", f"IDIOMA: {r.get('idioma', 'pt')}", "SECOES id|chars|titulo|inicio"]
    for s in r.get("secoes", []):
        out.append(f"{s['id']}|{s['chars']}|{c(s['titulo'], 45)}|{c(s.get('inicio'), 40)}")
        if DUVIDA_RE.search(s["titulo"].strip()):
            pend.append(f"seção {s['id']}")
        if s.get("subtitulos") and int(s["id"]) <= 3:
            out.append("  subtitulos: " + " / ".join(c(x, 30) for x in s["subtitulos"][:8]))
    if r.get("auto_puladas"):
        out.append("JA_PULADAS: " + "; ".join(r["auto_puladas"]))
    if r.get("visuais"):
        out.append("VISUAIS (guia automático): " + ", ".join(f"{n} {k}" for k, n in r["visuais"].items()))
    # tabelas pequenas são narradas sozinhas e as longas vão só para o guia: aqui, só as médias
    tabs = [t for t in r.get("blocos_tabelas", []) if t["linhas"] <= 12
            and not (t["linhas"] <= 5 and t.get("cols", 9) <= 4)]
    if tabs:
        pend.append("tabelas")
        out.append("TABELAS id|secao|contexto>>texto")
        out += [f"{t['id']}|{t['secao']}|{c(t.get('contexto'), 30)}>>{c(re.sub(r'[✔•|]', ' ', t['texto']), 110)}"
                for t in tabs]
    nomes = [n for n in r.get("nomes_candidatos", [])][:12]
    if nomes:
        out.append("NOMES: " + ", ".join(nomes))
        if any(int(n.rsplit("×", 1)[1]) >= 5 for n in nomes):   # nomes raros quase não pesam na escuta
            pend.append("nomes")
    if r.get("suspeitas_de_texto"):
        pend.append("suspeitas")
        out.append("SUSPEITAS: " + ", ".join(r["suspeitas_de_texto"]))
    # prévia da narração: problemas que só aparecem depois da normalização, vistos ANTES de gerar
    import contextlib, io, normalize
    try:
        if r.get("idioma", "pt") != "pt":
            raise RuntimeError("livro será traduzido")
        with contextlib.redirect_stdout(io.StringIO()):
            normalize.run(wd)
        q = rj(wd / "qualidade.json", {}) or {}
        res = [w for w in list(q.get("numeros", {}))[:6] + list(q.get("mojibake", {}))[:3]]
        if res:
            out.append("TEXTO_RESIDUAL (use pronuncias se a voz leria errado): " + ", ".join(res))
            if sum((q.get("numeros") or {}).values()) >= 10 or q.get("mojibake"):
                pend.append("texto")
    except Exception as e:  # prévia é opcional
        out.append(f"(prévia indisponível: {str(e)[:80]})")
    if pend or revisar:
        out.append("PENDENTE: " + (", ".join(pend) or "revisão pedida"))
        print("\n".join(out))
        return
    print("\n".join(out[:2] + [l for l in out if l.startswith("VISUAIS")]))
    print("SEM PENDÊNCIAS: " + ("; ".join(r.get("auto_puladas", [])) or "nada pulado"))
    gerar(wd.name, False)


def mesclar(wd, novo):
    """Decisões novas somam às anteriores (correções após ouvir mandam só o delta)."""
    dec = rj(wd / "decisoes.json", {}) or {}
    for k, v in novo.items():
        if isinstance(v, dict):
            dec[k] = {**(dec.get(k) or {}), **v}
        elif isinstance(v, list):
            dec[k] = sorted(set(dec.get(k) or []) | set(v))
        else:
            dec[k] = v
    if dec.get("manter"):
        dec["pular"] = sorted(set(dec.get("pular") or []) - set(dec["manter"]))
    dec["pronuncias"] = {k: desmojibake(v) for k, v in (dec.get("pronuncias") or {}).items()}
    if not dec["pronuncias"]:
        dec.pop("pronuncias")
    wj(wd / "decisoes.json", dec)
    return dec


def aprender(wd, dec):
    """Feedback loop: decisões do Claude viram regra global, então os próximos livros já chegam resolvidos
    (nomes somem de NOMES; seções somem da lista e entram em JA_PULADAS) e o resumo/JSON encolhem."""
    gp = ROOT / "pronuncias_global.json"
    g = rj(gp, {}) or {}
    pr = {k: v for k, v in (dec.get("pronuncias") or {}).items() if v and k != v}
    if any(g.get(k) != v for k, v in pr.items()):
        wj(gp, dict(sorted({**g, **pr}.items())))
    tit = {s["id"]: s["titulo"] for s in (rj(wd / "revisar.json", {}) or {}).get("secoes", [])}
    for s in (rj(wd / "revisar.json", {}) or {}).get("auto_puladas", []):
        sid, _, t = s.partition(":")
        tit.setdefault(sid, t)
    # nomes mostrados em NOMES e não corrigidos = a voz lê bem; não voltam a aparecer
    vistos = {n.rsplit("×", 1)[0] for n in (rj(wd / "revisar.json", {}) or {}).get("nomes_candidatos", [])[:12]}
    ok = vistos - set(dec.get("pronuncias") or {})
    if ok:
        np_ = ROOT / "nomes_ok.json"
        atual = set(rj(np_, []) or [])
        if not ok <= atual:
            wj(np_, sorted(atual | ok))
    pp = ROOT / "pular_global.json"
    pg = set(rj(pp, []) or [])
    novo = {norm_titulo(tit[i]) for i in dec.get("pular") or [] if i in tit}
    novo = {t for t in novo if 3 <= len(t) <= 30 and t not in NUNCA_APRENDER}
    fora = {norm_titulo(tit[i]) for i in dec.get("manter") or [] if i in tit}
    pg2 = (pg | novo) - fora
    if pg2 != pg:
        wj(pp, sorted(pg2))


def historico(wd, dur):
    """Uma linha por livro: base do `run.py melhorias` (problemas recorrentes entre livros)."""
    q = rj(wd / "qualidade.json", {}) or {}
    with open(ROOT / "historico.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"livro": wd.name, "data": time.strftime("%Y-%m-%d"), "duracao": int(dur),
                            **q}, ensure_ascii=False) + "\n")


def segundos(s):
    v = 0.0
    for p in re.findall(r"\d+(?:[.,]\d+)?", s)[-3:]:
        v = v * 60 + float(p.replace(",", "."))
    return v


def trecho(tempo, cap=None):
    """'1:23:10' (tempo total) ou '12:40 3' (tempo dentro do capítulo 3) -> texto narrado ali.
    Feedback do ouvinte sem o Claude ler arquivos: ele vê só as frases daquele ponto e corrige."""
    slug = ((ROOT / "ultimo.txt").read_text(encoding="utf-8").splitlines() or [""])[0]
    wd = LIVROS / slug
    t = rj(wd / "tempos.json")
    if not t:
        raise SystemExit("ERRO: tempos ainda não calculados (o livro precisa terminar de gerar).")
    alvo = segundos(tempo)
    if cap:
        alvo += t["caps"][max(0, min(int(cap), len(t["caps"])) - 1)][0]
    txt = {it["arquivo"]: it["texto"] for f in (rj(wd / "manifesto.json") or {}).get("faixas", []) for it in f["itens"]}
    its = t["itens"]
    i = max([k for k, (ini, _) in enumerate(its) if ini <= alvo + 2] or [0])
    capn = max([k for k, (ini, _) in enumerate(t["caps"]) if ini <= alvo] or [0])
    print(f"SLUG: {slug} | capítulo {capn + 1}: {t['caps'][capn][1]} | {fmt_dur(alvo)}")
    for k in range(max(0, i - 2), min(len(its), i + 2)):
        print(("> " if k == i else "  ") + re.sub(r"\s+", " ", txt.get(its[k][1], ""))[:400])


def melhorias():
    """Problemas que se repetem em vários livros = candidatos a regra nova no código (revisão humana)."""
    p = ROOT / "historico.jsonl"
    linhas = [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []
    if not linhas:
        print("Sem histórico ainda.")
        return
    print(f"{len(linhas)} livros no histórico")
    for k in ("simbolos", "numeros", "ligaduras", "mojibake"):
        livros, tot = {}, {}
        for l in linhas:
            for w, n in (l.get(k) or {}).items():
                livros[w] = livros.get(w, 0) + 1
                tot[w] = tot.get(w, 0) + n
        top = sorted(tot, key=lambda w: (-livros[w], -tot[w]))[:8]
        if top:
            print(f"{k}: " + ", ".join(f"{w}×{tot[w]}({livros[w]} livros)" for w in top))


def awake(on):
    """Impede a suspensão só enquanto este processo roda (o Windows desfaz sozinho ao terminar)."""
    if os.name == "nt":
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | (0x1 if on else 0))


def manter_acordado():
    """Na tomada: sem suspensão/hibernação e tampa fechada não suspende, até o 'resto' terminar;
    depois o keepawake.ps1 restaura a configuração original. Não abre outro se já houver um rodando."""
    if os.name != "nt":
        return
    ps1 = Path(__file__).with_name("keepawake.ps1")
    chk = subprocess.run(["powershell", "-NoProfile", "-Command",
                          "@(Get-CimInstance Win32_Process -Filter \"Name like 'powershell%'\" | "
                          "Where-Object { $_.CommandLine -match 'keepawake\\.ps1' }).Count"],
                         capture_output=True, text=True, creationflags=0x08000000)
    if chk.stdout.strip() not in ("", "0"):
        return
    # Popen com DETACHED_PROCESS não chega a rodar o .ps1; Start-Process sim
    subprocess.run(["powershell", "-NoProfile", "-Command",
                    "Start-Process powershell -WindowStyle Hidden -ArgumentList "
                    f"'-NoProfile','-ExecutionPolicy','Bypass','-File','{ps1}'"],
                   creationflags=0x08000000)


def toast(titulo, msg):
    if os.name != "nt":
        return
    q = lambda s: s.replace("'", "''")
    ps = ("Add-Type -AssemblyName System.Windows.Forms; $n=New-Object System.Windows.Forms.NotifyIcon; "
          "$n.Icon=[System.Drawing.SystemIcons]::Information; $n.Visible=$true; "
          f"$n.ShowBalloonTip(15000,'{q(titulo)}','{q(msg)}','Info'); Start-Sleep 20; $n.Dispose()")
    subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
                     creationflags=0x08000000)


def resto(slug, voz=None, velocidade=None, limpar=False, notificar=False):
    import build, normalize, tts
    cfg = load_config()
    wd = LIVROS / slug
    if not (wd / "info.json").exists():
        raise SystemExit(f"ERRO: livro '{slug}' não extraído. Rode: run.py auto <arquivo>")
    t0 = time.time()
    awake(True)
    try:
        lang = (rj(wd / "info.json", {}) or {}).get("idioma", "pt")
        if lang != "pt":
            import translate
            translate.run(wd, lang)
        normalize.run(wd)
        tts.run(wd, cfg, voz, velocidade)
        dest, dur, nf = build.run(wd, cfg, limpar)
        try:
            historico(wd, dur)
        except Exception:
            pass
    except BaseException as e:
        msg = f"FALHOU: {e}"[:200]
        (ROOT / "ultimo.txt").write_text(f"{slug}\n{msg}\n", encoding="utf-8")
        if notificar:
            toast("Audiolivro: falhou", "Rode /audiolivro de novo para retomar de onde parou.")
        raise
    finally:
        awake(False)
    lg = (wd / "log.txt").read_text(encoding="utf-8").splitlines()
    avisos = [l for l in lg if "AVISO" in l]
    gl = [l.split("GUIA: ", 1)[1] for l in lg if "GUIA: " in l][-1:]
    res = (f"RESULTADO: {dest}\nDURACAO: {fmt_dur(dur)} em {nf} faixas | processado em "
           f"{int((time.time() - t0) // 60)} min" + "".join(f"\nGUIA: {g}" for g in gl) + f"\nAVISOS: {len(avisos)}" + "".join("\n  " + a for a in avisos[:5]))
    print(res)
    (ROOT / "ultimo.txt").write_text(f"{slug}\n{res}\n", encoding="utf-8")
    if notificar:
        toast("Audiolivro pronto", f"{Path(dest).stem[:60]} · {fmt_dur(dur)} · {nf} faixas"
              + (" + guia visual" if gl else "") + ". Já está na pasta de saída.")


def gerar(slug, ler_stdin, voz=None, velocidade=None):
    wd = LIVROS / slug
    if ler_stdin:
        # bytes -> UTF-8: o stdin do Windows decodificaria como cp1252 e corromperia acentos
        txt = sys.stdin.buffer.read().decode("utf-8-sig", errors="replace").strip()
        if txt:
            mesclar(wd, json.loads(txt))
    aprender(wd, rj(wd / "decisoes.json", {}) or {})
    cmd = [sys.executable, str(Path(__file__).resolve()), "resto", slug, "--notificar"]
    cmd += (["--voz", voz] if voz else []) + (["--velocidade", velocidade] if velocidade else [])
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    with open(wd / "saida.txt", "w", encoding="utf-8") as out:
        subprocess.Popen(cmd, stdout=out, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env=env,
                         cwd=str(Path(__file__).parent), close_fds=True,
                         creationflags=0x00000008 | 0x00000200 | 0x08000000)  # destacado, sem janela
    manter_acordado()
    (ROOT / "ultimo.txt").write_text(f"{slug}\nEM ANDAMENTO\n", encoding="utf-8")
    est = (rj(wd / "info.json", {}) or {}).get("chars", 0) / 15 / 3600
    print(f"INICIADO: {slug} (~{est:.1f}h de áudio; geração leva ~1/4 disso). Aviso no Windows ao terminar.")


def status():
    u = (ROOT / "ultimo.txt").read_text(encoding="utf-8").splitlines() if (ROOT / "ultimo.txt").exists() else []
    if not u:
        print("Nenhum livro em andamento.")
        return
    if len(u) > 1 and u[1] != "EM ANDAMENTO":
        print("\n".join(u[1:4]))
        return
    lg = (LIVROS / u[0] / "log.txt").read_text(encoding="utf-8").strip().splitlines()
    print(f"{u[0]}: {lg[-1] if lg else 'iniciando'}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("acao", choices=["setup", "auto", "gerar", "status", "extrair", "resto", "tudo", "melhorias",
                                     "trecho"])
    ap.add_argument("alvo", nargs="?")
    ap.add_argument("extra", nargs="?")
    ap.add_argument("--revisar", action="store_true")
    ap.add_argument("--voz")
    ap.add_argument("--velocidade")
    ap.add_argument("--limpar", action="store_true")
    ap.add_argument("--stdin", action="store_true")
    ap.add_argument("--notificar", action="store_true")
    a = ap.parse_args()
    if a.acao == "setup":
        setup()
    elif a.acao in ("auto", "extrair"):
        resumo(extrair(a.alvo), a.revisar or a.acao == "extrair")
    elif a.acao == "trecho":
        trecho(a.alvo, a.extra)
    elif a.acao == "gerar":
        gerar(a.alvo, a.stdin, a.voz, a.velocidade)
    elif a.acao == "status":
        status()
    elif a.acao == "melhorias":
        melhorias()
    elif a.acao == "resto":
        resto(a.alvo, a.voz, a.velocidade, a.limpar, a.notificar)
    elif a.acao == "tudo":
        wd = extrair(a.alvo)
        resto(wd.name, a.voz, a.velocidade, a.limpar)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
