#!/usr/bin/env python3
"""Transcreve uma narração e escreve falas.js com o tempo de cada palavra.

Uso: python3 scripts/transcrever.py narracao.wav [--saida falas.js] [--modelo small] [--lingua pt]
Saída: window.FALAS = [{p:"palavra", i:inicio_seg, f:fim_seg}, ...]
"""
import argparse
import json
import sys

try:
    from faster_whisper import WhisperModel
except ImportError:
    sys.exit("faster-whisper não está instalado. Rode: pip install faster-whisper\n"
             "(depois repita este comando; o primeiro uso baixa o modelo).")


def main():
    ap = argparse.ArgumentParser(description="Gera falas.js (palavra por palavra) com faster-whisper")
    ap.add_argument("audio", help="narração (wav, mp3, m4a, mp4...)")
    ap.add_argument("--saida", default="falas.js")
    ap.add_argument("--modelo", default="small", help="tiny, base, small, medium, large-v3")
    ap.add_argument("--lingua", default="pt")
    args = ap.parse_args()

    modelo = WhisperModel(args.modelo, device="cpu", compute_type="int8")
    segmentos, _ = modelo.transcribe(args.audio, language=args.lingua, word_timestamps=True, vad_filter=True)
    palavras = []
    for seg in segmentos:
        for w in seg.words or []:
            texto = w.word.strip()
            if texto:
                palavras.append({"p": texto, "i": round(w.start, 2), "f": round(w.end, 2)})
    with open(args.saida, "w", encoding="utf-8") as fh:
        fh.write("window.FALAS = " + json.dumps(palavras, ensure_ascii=False) + ";\n")
    print(f"{len(palavras)} palavras -> {args.saida}")


if __name__ == "__main__":
    main()
