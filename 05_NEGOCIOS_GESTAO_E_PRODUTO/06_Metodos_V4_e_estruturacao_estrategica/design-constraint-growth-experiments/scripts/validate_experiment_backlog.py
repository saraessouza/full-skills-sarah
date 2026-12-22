#!/usr/bin/env python3
"""Valida um backlog R-ID/E-ID e deriva ICE, prioridade e status analítico."""

from __future__ import annotations

import argparse
import csv
import re
import sys
from datetime import date, datetime
from pathlib import Path


REQUIRED = {
    "restriction_id", "restriction_name", "restriction_evidence",
    "restriction_exit_criterion", "experiment_id", "experiment_name",
    "objective", "user_story", "causal_hypothesis", "h0", "h1",
    "falsification_condition", "channel", "primary_metric",
    "primary_formula", "secondary_metrics", "guardrails", "dri", "workflow",
    "prep_start", "ready_date", "test_start", "test_end", "maturation_end",
    "readout_due", "ice_impact", "ice_confidence", "ice_ease", "ice_score",
    "expected_delta_t", "expected_delta_i", "expected_delta_oe",
    "pre_registered", "preparation_complete", "concluido", "decisao",
    "resultados", "aprendizados", "status_automatico",
}

RID = re.compile(r"^R\d{3}$")
EID = re.compile(r"^E\d{3}$")
STORY = re.compile(
    r"^Como (?:um|uma) .+?,\s*eu quero .+?,\s*para que .+?[.!]?$",
    re.IGNORECASE,
)
TRUE_VALUES = {"1", "true", "sim", "yes", "y"}
FINAL_DECISIONS = {
    "validado": "Concluído — Validado",
    "refutado": "Concluído — Refutado",
    "inconclusivo": "Concluído — Inconclusivo",
}


def parse_bool(value: str) -> bool:
    return value.strip().lower() in TRUE_VALUES


def parse_date(value: str, field: str, row_number: int, errors: list[str]) -> date | None:
    if not value.strip():
        return None
    try:
        return datetime.strptime(value.strip(), "%Y-%m-%d").date()
    except ValueError:
        errors.append(f"linha {row_number}: {field} deve usar AAAA-MM-DD")
        return None


def priority_group(score: int) -> int:
    if score >= 700:
        return 90
    if score >= 400:
        return 60
    if score >= 200:
        return 50
    return 35


def derive_status(row: dict[str, str], as_of: date, dates: dict[str, date | None]) -> str:
    decision = row.get("decisao", "").strip().lower()
    if decision in {"cancelado", "cancelada"}:
        return "Cancelado"
    if not parse_bool(row.get("pre_registered", "")) or not dates.get("test_start"):
        return "Backlog"
    if not parse_bool(row.get("preparation_complete", "")):
        return "Preparação"
    if as_of < dates["test_start"]:
        return "Pronto para ativar"
    if dates.get("test_end") and as_of <= dates["test_end"]:
        return "Ativo"
    if dates.get("maturation_end") and as_of <= dates["maturation_end"]:
        return "Aguardando maturação"
    if not row.get("resultados", "").strip():
        return "Aguardando leitura"
    if parse_bool(row.get("concluido", "")) and decision in FINAL_DECISIONS:
        return FINAL_DECISIONS[decision]
    return "Aguardando fechamento"


def validate(path: Path, as_of: date) -> tuple[list[dict[str, str]], list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = set(reader.fieldnames or [])
        missing = sorted(REQUIRED - headers)
        if missing:
            return [], ["colunas ausentes: " + ", ".join(missing)], []
        rows = list(reader)

    if not rows:
        return [], [], ["template sem experimentos; adicione ao menos uma linha para validar o conteúdo"]

    restrictions = {row["restriction_id"].strip() for row in rows if row["restriction_id"].strip()}
    if len(restrictions) != 1:
        errors.append("o backlog deve conter exatamente uma restrição ativa")
    elif not RID.fullmatch(next(iter(restrictions))):
        errors.append("restriction_id deve seguir R001")

    seen: set[str] = set()
    for index, row in enumerate(rows, start=2):
        eid = row["experiment_id"].strip()
        if not EID.fullmatch(eid):
            errors.append(f"linha {index}: experiment_id deve seguir E001")
        if eid in seen:
            errors.append(f"linha {index}: experiment_id duplicado: {eid}")
        seen.add(eid)

        if not STORY.match(row["user_story"].strip()):
            errors.append(f"linha {index}: User Story deve seguir Como um/uma..., eu quero..., para que...")

        for flag in ("invest_i", "invest_n", "invest_v", "invest_e", "invest_s", "invest_t"):
            if flag in row and not parse_bool(row.get(flag, "")):
                errors.append(f"linha {index}: {flag} deve estar aprovado")

        scores: list[int] = []
        for field in ("ice_impact", "ice_confidence", "ice_ease"):
            try:
                score = int(row[field])
                if not 1 <= score <= 10:
                    raise ValueError
                scores.append(score)
            except ValueError:
                errors.append(f"linha {index}: {field} deve ser inteiro de 1 a 10")
        if len(scores) == 3:
            computed = scores[0] * scores[1] * scores[2]
            try:
                provided = int(row["ice_score"])
            except ValueError:
                provided = -1
            if provided != computed:
                errors.append(f"linha {index}: ice_score deve ser {computed}")
            row["priority_group"] = str(priority_group(computed))

        date_fields = (
            "prep_start", "ready_date", "test_start", "test_end",
            "maturation_end", "readout_due",
        )
        dates = {field: parse_date(row[field], field, index, errors) for field in date_fields}
        present = [dates[field] for field in date_fields if dates[field] is not None]
        if len(present) == len(date_fields) and present != sorted(present):
            errors.append(f"linha {index}: datas devem seguir preparação ≤ ativação ≤ teste ≤ maturação ≤ leitura")

        expected_status = derive_status(row, as_of, dates)
        current_status = row.get("status_automatico", "").strip()
        if current_status and current_status != expected_status:
            warnings.append(
                f"linha {index}: status_automatico informado '{current_status}', derivado '{expected_status}'"
            )
        row["status_automatico"] = expected_status

        if not row["guardrails"].strip():
            errors.append(f"linha {index}: defina guardrails")
        if not row["falsification_condition"].strip():
            errors.append(f"linha {index}: defina a contraprova")
        if row["primary_metric"].strip() in {"alcance", "curtidas", "seguidores", "impressões"}:
            warnings.append(f"linha {index}: possível vanity metric como métrica primária")

    return rows, errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("backlog", type=Path)
    parser.add_argument("--as-of", default=date.today().isoformat(), help="data de referência AAAA-MM-DD")
    parser.add_argument("--output", type=Path, help="salva CSV com status e priority_group derivados")
    args = parser.parse_args()

    try:
        as_of = datetime.strptime(args.as_of, "%Y-%m-%d").date()
    except ValueError:
        print("ERRO: --as-of deve usar AAAA-MM-DD", file=sys.stderr)
        return 2
    if not args.backlog.exists():
        print(f"ERRO: arquivo não encontrado: {args.backlog}", file=sys.stderr)
        return 2

    rows, errors, warnings = validate(args.backlog, as_of)
    for warning in warnings:
        print(f"AVISO: {warning}")
    for error in errors:
        print(f"ERRO: {error}", file=sys.stderr)

    if args.output and rows and not errors:
        fieldnames = list(rows[0].keys())
        if "priority_group" not in fieldnames:
            fieldnames.append("priority_group")
        with args.output.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        print(f"OK: arquivo normalizado salvo em {args.output}")

    if errors:
        return 1
    print(f"OK: {len(rows)} experimento(s) validado(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
