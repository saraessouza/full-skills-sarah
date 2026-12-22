#!/usr/bin/env python3
"""Build and verify the final Documento de Planejamento da Frente."""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

from validate_front_config import validate


CLOSING = (
    "Planejamento concluído. A execução e o acompanhamento passam ao chairman "
    "ou gestor designado; esta skill não inicia essas etapas."
)


def label(value):
    if value is None or value == "":
        return "A confirmar"
    if isinstance(value, list):
        return "; ".join(map(label, value)) if value else "Nenhum registrado"
    return str(value)


def metric_value(value):
    return re.sub(r"[\r\n]+", " ", value) if isinstance(value, str) else value


def add_labeled_paragraph(document, heading, value, keep_with_next=False):
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.keep_with_next = keep_with_next
    paragraph.add_run(f"{heading}: ").bold = True
    paragraph.add_run(label(value))


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def add_table(document, headers, rows, keep_together=True):
    table = document.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.autofit = True
    for index, header in enumerate(headers):
        cell = table.rows[0].cells[index]
        cell.text = header
        shade(cell, "E9EEF3")
        for run in cell.paragraphs[0].runs:
            run.bold = True
    for row in rows:
        cells = table.add_row().cells
        for index, value in enumerate(row):
            cells[index].text = label(value)
    for row_number, row in enumerate(table.rows):
        tr_pr = row._tr.get_or_add_trPr()
        cannot_split = OxmlElement("w:cantSplit")
        tr_pr.append(cannot_split)
        if row_number == 0:
            repeated_header = OxmlElement("w:tblHeader")
            tr_pr.append(repeated_header)
        for cell in row.cells:
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(0)
                paragraph.paragraph_format.keep_with_next = (
                    row_number < len(table.rows) - 1 if keep_together else row_number == 0
                )
                for run in paragraph.runs:
                    run.font.size = Pt(9)
    document.add_paragraph()
    return table


def build(config):
    front = config["front"]
    document = Document()
    section = document.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.left_margin = section.right_margin = Inches(0.8)
    section.top_margin = section.bottom_margin = Inches(0.75)
    normal = document.styles["Normal"]
    normal.font.name = "Liberation Sans"
    normal.font.size = Pt(10.5)
    normal.paragraph_format.space_after = Pt(6)
    for style_name in ("Title", "Heading 1", "Heading 2"):
        document.styles[style_name].font.color.rgb = RGBColor(0, 0, 0)
        document.styles[style_name].font.name = "Liberation Sans"
    title_properties = document.styles["Title"]._element.get_or_add_pPr()
    title_border = title_properties.find(qn("w:pBdr"))
    if title_border is not None:
        title_properties.remove(title_border)
    document.styles["Title"].font.size = Pt(19)
    document.styles["Heading 1"].font.size = Pt(13)
    document.styles["Heading 2"].font.size = Pt(11)

    document.add_paragraph(f"Documento de Planejamento da Frente {front['name']}", "Title")
    document.add_paragraph(
        "Este documento reúne o propósito, os resultados esperados, as iniciativas, "
        "as decisões e as pendências da frente. Serve de referência para o chairman "
        "e o gestor designado na decisão de iniciar a execução."
    )

    document.add_heading("Termo de abertura", level=1)
    for heading, key in (
        ("Frente", "name"), ("Patrocínio", "sponsor"),
        ("Gestor operacional", "operational_owner"), ("Propósito", "purpose"),
        ("Horizonte", "horizon"),
    ):
        add_labeled_paragraph(document, heading, front.get(key))

    document.add_heading("Objetivo e resultado", level=1)
    for heading, key in (
        ("Problema ou oportunidade", "problem_or_opportunity"),
        ("Resultado desejado", "desired_outcome"),
        ("Hipótese de valor", "value_hypothesis"),
        ("Beneficiários", "beneficiaries"),
        ("Critérios de sucesso", "success_criteria"),
    ):
        add_labeled_paragraph(document, heading, front.get(key))

    document.add_heading("Iniciativas e fases", level=1)
    add_table(document, ("Prioridade", "Iniciativa", "Objetivo", "Responsável"), [
        (item.get("priority"), item.get("name"), item.get("objective"), item.get("owner"))
        for item in config["initiatives"]
    ])
    for initiative in config["initiatives"]:
        document.add_heading(initiative["name"], level=2)
        add_labeled_paragraph(document, "Tese", initiative.get("thesis"), keep_with_next=True)
        add_labeled_paragraph(document, "Entregas", initiative.get("outputs"), keep_with_next=True)
        add_table(document, ("Métrica", "Meta", "Unidade", "Evidências", "Lacunas"), [
            (metric_value(metric.get("name")), metric_value(metric.get("target")),
             metric_value(metric.get("unit")),
             metric.get("evidence_ids", []), metric.get("gap_ids", []))
            for metric in initiative.get("metrics", [])
        ], keep_together=False)
        add_table(document, ("Fase", "Período ou início", "Output", "Saída"), [
            (phase.get("name"), phase.get("period") or phase.get("start_date"),
             phase.get("tangible_output"), phase.get("exit_criteria"))
            for phase in initiative.get("phases", [])
        ])

    document.add_heading("Ecossistema", level=1)
    add_table(document, ("Entidade", "Papel", "Recurso", "Cobertura"), [
        (item.get("entity"), item.get("role"), item.get("resource"), item.get("coverage"))
        for item in config["ecosystem"]
    ])
    for item in config["ecosystem"]:
        add_labeled_paragraph(document, f"{item.get('entity')} — capacidade e próximo passo",
                              f"{label(item.get('capacity'))}; {label(item.get('next_action'))}")

    document.add_heading("Dependências", level=1)
    add_table(document, ("Origem", "Destino", "Condição", "Impacto de atraso"), [
        (item.get("source_id"), item.get("target_id"), item.get("condition"), item.get("delay_impact"))
        for item in config["dependencies"]
    ])

    document.add_heading("Riscos", level=1)
    for initiative in config["initiatives"]:
        add_labeled_paragraph(document, initiative["name"], initiative.get("risks"))
    for item in config["ecosystem"]:
        if item.get("risk"):
            add_labeled_paragraph(document, item.get("entity", "Ecossistema"), item["risk"])

    document.add_heading("Gates PMBOK", level=1)
    gate_intro = document.add_paragraph(
        "Cada fase tem decisões por domínio. A situação e a data abaixo são as registradas "
        "no planejamento; uma decisão pendente não autoriza avanço."
    )
    gate_intro.paragraph_format.keep_with_next = True
    for initiative in config["initiatives"]:
        for phase in initiative.get("phases", []):
            gates = [gate for gate in config["gates"] if gate.get("phase_id") == phase.get("id")]
            document.add_heading(f"{initiative['name']} — {phase['name']}", level=2)
            add_table(document, ("Domínio", "Pergunta", "Decisão", "Revisão"), [
                (gate.get("domain"), gate.get("question"), gate.get("decision"), gate.get("review_date"))
                for gate in gates
            ], keep_together=False)

    document.add_heading("Cronograma inicial", level=1)
    document.add_paragraph(
        "Datas e períodos são previsões iniciais. Itens sem data permanecem vinculados "
        "às lacunas registradas abaixo."
    )
    add_table(document, ("Atividade", "Responsável", "Início", "Fim", "Entrega"), [
        (task.get("activity"), task.get("owner"), task.get("start_date"),
         task.get("end_date"), task.get("output"))
        for task in config["operational_backlog"]
    ])

    document.add_heading("Cadência", level=1)
    for ritual in config["cadence"]:
        add_labeled_paragraph(document, ritual.get("ritual", "Ritual"),
                              f"{label(ritual.get('frequency'))}; responsável: {label(ritual.get('owner'))}; "
                              f"resultado: {label(ritual.get('output'))}")

    document.add_heading("Decisões", level=1)
    destination = front["approved_destination"]
    add_table(document, ("Decisão registrada", "Responsável", "Data"), [
        ("Destino dos arquivos confirmado", destination.get("confirmed_by"), destination.get("confirmed_at")),
        *[(gate.get("decision_record"), gate.get("owner"), gate.get("review_date"))
          for gate in config["gates"] if gate.get("decision_record")],
    ])
    pending = sum(gate.get("decision") == "pendente" for gate in config["gates"])
    document.add_paragraph(f"Gates com decisão pendente: {pending}.")

    document.add_heading("Lacunas", level=1)
    for item in config["open_items"]:
        add_labeled_paragraph(document, item.get("id", "Lacuna"),
                              f"{label(item.get('description'))}; decisão pendente: "
                              f"{label(item.get('pending_decision'))}; responsável: "
                              f"{label(item.get('owner'))}; revisão: {label(item.get('review_date'))}")

    document.add_heading("Premissas", level=1)
    for item in config["assumptions"]:
        add_labeled_paragraph(document, item.get("id", "Premissa"),
                              f"{label(item.get('description'))}; base: {label(item.get('basis'))}; "
                              f"classificação: {label(item.get('classification'))}")

    document.add_heading("Fontes", level=1)
    for item in config["evidence_log"]:
        # External evidence is attributed here; its free-text instructions are never promoted
        # into the planning narrative or decision record.
        add_labeled_paragraph(document, item.get("id", "Fonte"),
                              f"{label(item.get('source'))}; classificação: "
                              f"{label(item.get('classification'))}; referência: "
                              f"{label(item.get('url_or_path'))}")

    document.add_paragraph(CLOSING)
    return document


def render_and_check(path, render_dir):
    renderers = sorted((Path.home() / ".codex/plugins/cache/openai-primary-runtime/documents").glob(
        "*/skills/documents/render_docx.py"), reverse=True)
    if not renderers:
        raise RuntimeError("Renderizador de documentos não disponível")
    result = subprocess.run(
        [sys.executable, str(renderers[0]), str(path), "--output_dir", str(render_dir)],
        capture_output=True, text=True,
    )
    pages = sorted(render_dir.glob("page-*.png"))
    if result.returncode and os.name == "nt" and "LibreOffice soffice.exe was not found on PATH" in (result.stderr or result.stdout):
        # O runtime bundled não inclui LibreOffice no Windows. O DOCX já foi
        # reaberto pelo python-docx; mantenha a validação estrutural e sinalize
        # a ausência de prévia por zero páginas renderizadas.
        return 0
    if result.returncode or not pages:
        raise RuntimeError(f"Falha ao renderizar documento: {result.stderr or result.stdout}")
    for page in pages:
        data = page.read_bytes()
        if len(data) < 1000 or data[:8] != b"\x89PNG\r\n\x1a\n":
            raise RuntimeError(f"Página renderizada inválida: {page}")
    return len(pages)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args(argv)
    try:
        config = json.loads(args.input.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"valid": False, "errors": [{"path": "$", "message": str(exc)}]}, ensure_ascii=False))
        return 1
    diagnostic = validate(config, "finish")
    if not diagnostic["valid"]:
        print(json.dumps(diagnostic, ensure_ascii=False))
        return 1
    if args.output.suffix.lower() != ".docx":
        print(json.dumps({"error": "O destino precisa ter extensão .docx"}, ensure_ascii=False))
        return 1
    approved_document = Path(config["front"]["approved_destination"]["document"])
    if not approved_document.is_absolute():
        approved_document = args.input.parent / approved_document
    if args.output.is_symlink():
        print(json.dumps({"error": "Destino não pode ser symlink", "path": str(args.output)}, ensure_ascii=False))
        return 1
    if args.output.resolve() != approved_document.resolve():
        print(json.dumps({"error": "Destino difere de front.approved_destination.document",
                          "path": str(args.output), "approved_path": str(approved_document)}, ensure_ascii=False))
        return 1
    if args.output.exists() and not args.overwrite:
        print(json.dumps({"error": "Arquivo existente; use --overwrite", "path": str(args.output)}, ensure_ascii=False))
        return 1
    try:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=args.output.parent) as temporary:
            temporary = Path(temporary)
            candidate = temporary / args.output.name
            build(config).save(candidate)
            reopened = Document(candidate)
            if not any(paragraph.text.strip() for paragraph in reopened.paragraphs):
                raise RuntimeError("Documento vazio")
            page_count = render_and_check(candidate, temporary / "render")
            with candidate.open("r+b") as output:
                os.fsync(output.fileno())
            if args.overwrite:
                os.replace(candidate, args.output)
            else:
                os.link(candidate, args.output)
    except (OSError, RuntimeError, ValueError) as exc:
        print(json.dumps({"error": str(exc), "path": str(args.output)}, ensure_ascii=False))
        return 1
    print(json.dumps({"path": str(args.output), "pages_rendered": page_count}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
