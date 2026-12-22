#!/usr/bin/env python3
"""Imprime a referência de arquivo que o conector do Google Drive aceita em create_file.

Uso: python ref_drive.py ARQUIVO [ARQUIVO ...]
Saída, uma linha por arquivo: sha256:<hex>:<caminho absoluto com />
Passe a linha inteira em base64Content do create_file, com o contentMimeType do arquivo
e disableConversionToGoogleType true (para .zip, .png, .md e .html não virarem Google Docs).
"""
import hashlib, os, sys

for arg in sys.argv[1:]:
    caminho = os.path.abspath(arg).replace("\\", "/")
    with open(caminho, "rb") as f:
        print(f"sha256:{hashlib.sha256(f.read()).hexdigest()}:{caminho}")
