#!/usr/bin/env python3
"""Validate front-config.json before saving a draft or producing final artifacts."""

import argparse
from datetime import date
import json
from pathlib import Path
import sys


DOMAINS = ("Governança", "Escopo", "Cronograma", "Finanças", "Stakeholders", "Recursos", "Riscos")
PHASES = ("Estudo/Planejamento", "MVP", "Fase 1", "Fase 2", "Fase N")
COLLECTIONS = (
    "initiatives", "ecosystem", "dependencies", "gates", "cadence",
    "evidence_log", "assumptions", "open_items", "operational_backlog",
)
CLASSIFICATIONS = {"fato", "hipótese", "estimativa", "benchmark", "lacuna"}
GATE_STATUS_DECISIONS = {
    "Bloqueado": {"pendente", "rejeitado", "revisar", "aprovado"},
    "Pronto para gate": {"pendente", "revisar"},
    "Avançado": {"aprovado"},
}
BACKLOG_STATUSES = {"planejado", "em andamento", "concluído", "Bloqueado"}


def present(value):
    return isinstance(value, str) and bool(value.strip())


def iso_date(value):
    if not isinstance(value, str) or len(value) != 10:
        return False
    try:
        return date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def objects(value):
    return [(index, item) for index, item in enumerate(value) if isinstance(item, dict)] if isinstance(value, list) else []


def validate(config, mode):
    """Return a JSON-compatible diagnostic; `mode` is draft or finish."""
    if mode not in ("draft", "finish"):
        raise ValueError("mode must be draft or finish")
    errors = []
    warnings = []

    def error(code, path, message, stage):
        errors.append({"code": code, "path": path, "message": message, "stage": stage})

    def required(record, key, path, stage, finish_only=False):
        if (not finish_only or mode == "finish") and not present(record.get(key)):
            error("required", f"{path}.{key}", f"{key} é obrigatório", stage)

    def sequential_steps(steps):
        return (isinstance(steps, list) and len(steps) <= 7
                and all(type(step) is int and step == index for index, step in enumerate(steps, 1)))

    if not isinstance(config, dict):
        error("type", "$", "A raiz deve ser um objeto JSON", 0)
        return {"valid": False, "errors": errors, "warnings": warnings, "summary": {"mode": mode, "error_count": 1}}

    if config.get("schema_version") != "1.0.0":
        error("schema_version", "schema_version", "Versão de contrato esperada: 1.0.0", 0)
    front = config.get("front")
    if not isinstance(front, dict):
        error("type", "front", "front deve ser um objeto", 1)
        front = {}
    for key, stage in (("name", 1), ("slug", 1), ("sponsor", 1), ("operational_owner", 1),
                       ("purpose", 1), ("horizon", 1), ("problem_or_opportunity", 2),
                       ("desired_outcome", 2), ("value_hypothesis", 2)):
        required(front, key, "front", stage, finish_only=key != "name")
    if mode == "finish":
        for key in ("beneficiaries", "success_criteria"):
            if not isinstance(front.get(key), list) or not any(present(x) for x in front[key]):
                error("required", f"front.{key}", "Lista não pode estar vazia", 2)
        destination = front.get("approved_destination")
        if not isinstance(destination, dict):
            error("approval", "front.approved_destination", "Destino precisa de confirmação explícita", 7)
        else:
            for key in ("workbook", "document", "confirmed_by"):
                required(destination, key, "front.approved_destination", 7)
            if not iso_date(destination.get("confirmed_at")):
                error("date", "front.approved_destination.confirmed_at", "Data ISO obrigatória", 7)
            if destination.get("workbook") == destination.get("document"):
                error("destination", "front.approved_destination", "Planilha e documento precisam de destinos distintos", 7)

    wizard = config.get("wizard")
    if mode == "finish":
        steps = wizard.get("confirmed_steps") if isinstance(wizard, dict) else None
        if not sequential_steps(steps) or len(steps) != 7:
            error("wizard", "wizard.confirmed_steps", "As sete etapas devem estar confirmadas em ordem", 7)
    elif "wizard" in config:
        if not isinstance(wizard, dict):
            error("type", "wizard", "wizard deve ser um objeto", 7)
        elif "confirmed_steps" in wizard and not sequential_steps(wizard["confirmed_steps"]):
            error("wizard", "wizard.confirmed_steps", "Etapas confirmadas devem formar um prefixo de 1 a 7", 7)

    domains = config.get("domains")
    if not isinstance(domains, list) or len(domains) != 7 or set(map(str, domains)) != set(DOMAINS):
        error("domains", "domains", "São necessários os sete domínios PMBOK únicos", 5)

    for collection in COLLECTIONS:
        if not isinstance(config.get(collection), list):
            error("type", collection, "Coleção deve ser um array", 0)
    lists = {key: config.get(key) if isinstance(config.get(key), list) else [] for key in COLLECTIONS}
    if mode == "finish":
        for key, stage in (("initiatives", 3), ("gates", 5), ("cadence", 6), ("operational_backlog", 6)):
            if not lists[key]:
                error("required", key, "Coleção não pode estar vazia no Finish", stage)

    records = {}
    id_locations = {}
    for collection in COLLECTIONS:
        for index, item in enumerate(lists[collection]):
            path = f"{collection}[{index}]"
            if not isinstance(item, dict):
                error("type", path, "Registro deve ser objeto", 0)
                continue
            record_id = item.get("id")
            if not present(record_id):
                error("required", f"{path}.id", "ID obrigatório", 0)
            elif record_id in id_locations:
                error("duplicate_id", f"{path}.id", f"ID duplicado em {id_locations[record_id]}", 0)
            else:
                id_locations[record_id] = f"{path}.id"
                records[record_id] = item
            if collection == "initiatives":
                for phase_index, phase in enumerate(item.get("phases", []) if isinstance(item.get("phases"), list) else []):
                    phase_path = f"{path}.phases[{phase_index}]"
                    if not isinstance(phase, dict):
                        error("type", phase_path, "Fase deve ser objeto", 3)
                        continue
                    phase_id = phase.get("id")
                    if not present(phase_id):
                        error("required", f"{phase_path}.id", "ID obrigatório", 3)
                    elif phase_id in id_locations:
                        error("duplicate_id", f"{phase_path}.id", f"ID duplicado em {id_locations[phase_id]}", 3)
                    else:
                        id_locations[phase_id] = f"{phase_path}.id"
                        records[phase_id] = phase

    def references(record, key, path, valid_ids, stage):
        values = record.get(key, [])
        if not isinstance(values, list):
            error("type", f"{path}.{key}", "Referências devem ser array", stage)
            return
        for index, value in enumerate(values):
            if not isinstance(value, str) or value not in valid_ids:
                error("unknown_reference", f"{path}.{key}[{index}]", f"Referência desconhecida: {value}", stage)

    initiative_ids = {item.get("id") for _, item in objects(lists["initiatives"]) if present(item.get("id"))}
    phase_ids = {phase.get("id") for _, initiative in objects(lists["initiatives"])
                 for _, phase in objects(initiative.get("phases")) if present(phase.get("id"))}
    gate_ids = {item.get("id") for _, item in objects(lists["gates"]) if present(item.get("id"))}
    evidence_ids = {item.get("id") for _, item in objects(lists["evidence_log"]) if present(item.get("id"))}
    gap_ids = {item.get("id") for _, item in objects(lists["open_items"]) if present(item.get("id"))}
    task_ids = {item.get("id") for _, item in objects(lists["operational_backlog"]) if present(item.get("id"))}
    dependency_ids = {item.get("id") for _, item in objects(lists["dependencies"]) if present(item.get("id"))}
    gate_by_id = {item.get("id"): item for _, item in objects(lists["gates"]) if present(item.get("id"))}
    phase_by_id = {phase["id"]: phase for _, initiative in objects(lists["initiatives"])
                   for _, phase in objects(initiative.get("phases")) if present(phase.get("id"))}
    phase_owners = {phase["id"]: initiative.get("id") for _, initiative in objects(lists["initiatives"])
                    for _, phase in objects(initiative.get("phases")) if present(phase.get("id"))}

    def material_evidence(gate):
        refs = gate.get("evidence_ids")
        return (isinstance(refs, list) and bool(refs)
                and all(isinstance(ref, str) and ref in evidence_ids
                        and present(records[ref].get("source")) and present(records[ref].get("evidence"))
                        for ref in refs))

    def get_primary_gate(phase):
        gate_id = phase.get("next_gate_id")
        gate = gate_by_id.get(gate_id) if isinstance(gate_id, str) else None
        phase_id = phase.get("id")
        return gate if (gate and isinstance(phase_id, str)
                        and gate.get("phase_id") == phase_id
                        and gate.get("initiative_id") == phase_owners.get(phase_id)) else None

    def completed_phase(phase_id, checking=frozenset()):
        if not isinstance(phase_id, str) or phase_id not in phase_by_id or phase_id in checking:
            return False
        phase = phase_by_id[phase_id]
        gate = get_primary_gate(phase)
        predecessors = phase.get("predecessor_ids", [])
        return (phase.get("status") == "Avançado" and present(phase.get("tangible_output"))
                and gate is not None and gate.get("status") == "Avançado" and gate.get("decision") == "aprovado"
                and present(gate.get("decision_record")) and material_evidence(gate)
                and isinstance(predecessors, list)
                and all(completed_phase(ref, checking | {phase_id}) for ref in predecessors))

    def ready_gate(gate):
        phase_id = gate.get("phase_id")
        phase = phase_by_id.get(phase_id) if isinstance(phase_id, str) else None
        if not phase or gate.get("initiative_id") != phase_owners.get(phase_id):
            return False
        predecessors = phase.get("predecessor_ids", [])
        gaps = gate.get("gap_ids", [])
        return (material_evidence(gate) and isinstance(gaps, list)
                and all(isinstance(ref, str) and ref in gap_ids and records[ref].get("status") == "fechado"
                        for ref in gaps)
                and isinstance(predecessors, list) and all(completed_phase(ref) for ref in predecessors))

    for index, item in objects(lists["open_items"]):
        path = f"open_items[{index}]"
        for key in ("owner", "pending_decision"):
            required(item, key, path, 7)
        if not iso_date(item.get("review_date")):
            error("date", f"{path}.review_date", "Data de revisão ISO YYYY-MM-DD obrigatória", 7)
        references(item, "related_ids", path, records, 7)

    for index, item in objects(lists["initiatives"]):
        path = f"initiatives[{index}]"
        for key in ("name", "thesis", "objective", "owner", "status"):
            required(item, key, path, 3, finish_only=True)
        if mode == "draft" and item.get("status") is not None and not present(item["status"]):
            error("status", f"{path}.status", "Status da iniciativa deve ser texto não vazio", 3)
        priority = item.get("priority")
        if (mode == "finish" or priority is not None) and (type(priority) is not int or priority < 1):
            error("priority", f"{path}.priority", "Prioridade deve ser inteiro positivo", 3)
        if mode == "finish":
            if not isinstance(item.get("outputs"), list) or not item["outputs"]:
                error("required", f"{path}.outputs", "Output tangível obrigatório", 3)
            else:
                for output_index, output in enumerate(item["outputs"]):
                    if not present(output):
                        error("required", f"{path}.outputs[{output_index}]", "Output deve ser texto não vazio", 3)
            if not isinstance(item.get("metrics"), list) or not item["metrics"]:
                error("required", f"{path}.metrics", "Métrica ou critério obrigatório", 3)
            if not isinstance(item.get("risks"), list) or not item["risks"]:
                error("required", f"{path}.risks", "Risco material obrigatório", 5)
            else:
                for risk_index, risk in enumerate(item["risks"]):
                    if not present(risk):
                        error("required", f"{path}.risks[{risk_index}]", "Risco deve ser texto não vazio", 5)
        if isinstance(item.get("metrics"), list) and mode == "finish":
            for metric_index, metric in enumerate(item["metrics"]):
                if not isinstance(metric, dict):
                    error("type", f"{path}.metrics[{metric_index}]", "Métrica deve ser objeto", 3)
        for metric_index, metric in objects(item.get("metrics")):
            metric_path = f"{path}.metrics[{metric_index}]"
            references(metric, "evidence_ids", metric_path, evidence_ids, 7)
            references(metric, "gap_ids", metric_path, gap_ids, 7)
            if mode == "finish":
                required(metric, "name", metric_path, 3)
                required(metric, "unit", metric_path, 3)
                target = metric.get("target")
                if isinstance(target, str) and not present(target):
                    error("required", f"{metric_path}.target", "Meta não pode ser texto vazio", 3)
                elif target is None and not metric.get("gap_ids"):
                    error("untraced_gap", f"{metric_path}.target", "Meta desconhecida exige lacuna rastreável", 3)
        phases = item.get("phases")
        if not isinstance(phases, list):
            error("type", f"{path}.phases", "Fases devem ser array", 3)
            continue
        if mode == "finish":
            own_phase_ids = {phase.get("id") for _, phase in objects(phases) if present(phase.get("id"))}
            current_phase_id = item.get("current_phase_id")
            if not isinstance(current_phase_id, str) or current_phase_id not in own_phase_ids:
                error("phase_reference", f"{path}.current_phase_id",
                      "Fase atual deve existir e pertencer à própria iniciativa", 3)
        if mode == "finish" and [phase.get("name") for _, phase in objects(phases)] != list(PHASES):
            error("phases", f"{path}.phases", "São necessárias as cinco fases canônicas em ordem", 3)
        for phase_index, phase in objects(phases):
            phase_path = f"{path}.phases[{phase_index}]"
            required(phase, "name", phase_path, 3)
            if (iso_date(phase.get("start_date")) and iso_date(phase.get("end_date"))
                and phase["end_date"] < phase["start_date"]):
                error("schedule", f"{phase_path}.end_date", "Fim não pode ser anterior ao início", 3)
            phase_status = phase.get("status")
            if (mode == "finish" or phase_status is not None) and (
                    not isinstance(phase_status, str) or phase_status not in GATE_STATUS_DECISIONS):
                error("status", f"{phase_path}.status", "Status de fase deve usar um valor permitido", 3)
            if phase_status == "Pronto para gate":
                gate = get_primary_gate(phase)
                if (not gate or gate.get("status") != "Pronto para gate"
                    or gate.get("decision") not in ("pendente", "revisar") or not ready_gate(gate)):
                    error("premature_readiness", f"{phase_path}.status",
                          "Fase pronta exige gate principal pronto, evidência, lacunas resolvidas e predecessores concluídos", 5)
            if phase_status == "Avançado" and not completed_phase(phase.get("id")):
                error("premature_advance", f"{phase_path}.status",
                      "Fase avançada exige predecessores concluídos e output aceito com evidência e decisão", 5)
            references(phase, "predecessor_ids", phase_path, phase_ids, 3)
            if isinstance(phase.get("predecessor_ids"), list):
                for predecessor_index, predecessor_id in enumerate(phase["predecessor_ids"]):
                    if predecessor_id == phase.get("id"):
                        error("self_predecessor", f"{phase_path}.predecessor_ids[{predecessor_index}]",
                              "Fase não pode ser predecessora de si mesma", 3)
            domain_map = phase.get("domains")
            if not isinstance(domain_map, dict):
                if mode == "finish":
                    error("domains", f"{phase_path}.domains", "Mapa de domínios obrigatório", 5)
                continue
            if mode == "finish":
                for domain in DOMAINS:
                    gate_id = domain_map.get(domain)
                    domain_path = f"{phase_path}.domains.{domain}"
                    gate = gate_by_id.get(gate_id) if isinstance(gate_id, str) else None
                    if not gate or gate.get("initiative_id") != item.get("id") or gate.get("phase_id") != phase.get("id") or gate.get("domain") != domain:
                        error("gate_reference", domain_path, "Gate ausente ou incompatível com fase/domínio", 5)
                if len(domain_map) != 7 or len(set(map(str, domain_map.values()))) != 7:
                    error("domains", f"{phase_path}.domains", "Cada domínio precisa de gate distinto", 5)
                for key in ("tangible_output", "exit_criteria"):
                    required(phase, key, phase_path, 3)
                if phase.get("start_date") is not None and not iso_date(phase.get("start_date")):
                    error("date", f"{phase_path}.start_date", "Data ISO inválida", 3)
                if not iso_date(phase.get("start_date")) and not present(phase.get("period")):
                    error("schedule", f"{phase_path}.schedule", "Data ou período estimado obrigatório", 3)
                if phase.get("end_date") is not None and not iso_date(phase.get("end_date")):
                    error("date", f"{phase_path}.end_date", "Data ISO inválida", 3)
                next_gate = phase.get("next_gate_id")
                selected_gate = gate_by_id.get(next_gate) if isinstance(next_gate, str) else None
                if (not selected_gate or selected_gate.get("initiative_id") != item.get("id")
                    or selected_gate.get("phase_id") != phase.get("id")
                    or next_gate not in domain_map.values()):
                    error("gate_reference", f"{phase_path}.next_gate_id",
                          "Próximo gate deve pertencer à iniciativa, à fase e ao mapa de domínios", 5)
                effort = phase.get("effort")
                if not isinstance(effort, dict) or (effort.get("value") is None and
                    (not isinstance(effort.get("basis"), str) or effort.get("basis") not in gap_ids)):
                    error("untraced_gap", f"{phase_path}.effort", "Esforço desconhecido exige lacuna", 3)
                elif effort.get("value") is not None and (isinstance(effort["value"], bool) or
                    not isinstance(effort["value"], (int, float)) or effort["value"] < 0):
                    error("effort", f"{phase_path}.effort.value", "Esforço deve ser número não negativo", 3)

    phase_edges = {}
    for initiative_index, initiative in objects(lists["initiatives"]):
        for phase_index, phase in objects(initiative.get("phases")):
            phase_id = phase.get("id")
            if not isinstance(phase_id, str) or phase_id not in phase_ids:
                continue
            predecessor_values = phase.get("predecessor_ids", [])
            if not isinstance(predecessor_values, list):
                continue
            for predecessor_index, predecessor_id in enumerate(predecessor_values):
                if isinstance(predecessor_id, str) and predecessor_id in phase_ids and predecessor_id != phase_id:
                    phase_edges.setdefault(phase_id, []).append((
                        predecessor_id,
                        f"initiatives[{initiative_index}].phases[{phase_index}].predecessor_ids[{predecessor_index}]",
                    ))
    visited_phases, active_phases = set(), set()

    def check_phase_cycles(phase_id):
        active_phases.add(phase_id)
        for predecessor_id, reference_path in phase_edges.get(phase_id, []):
            if predecessor_id in active_phases:
                error("phase_dependency_cycle", reference_path, "Ciclo entre predecessores de fases", 3)
            elif predecessor_id not in visited_phases:
                check_phase_cycles(predecessor_id)
        active_phases.remove(phase_id)
        visited_phases.add(phase_id)

    for phase_id in phase_ids:
        if phase_id not in visited_phases:
            check_phase_cycles(phase_id)

    def predecessor_phases(phase_id):
        ancestors = set()
        pending = [phase_id] if isinstance(phase_id, str) and phase_id in phase_ids else []
        while pending:
            for predecessor_id, _ in phase_edges.get(pending.pop(), []):
                if predecessor_id not in ancestors:
                    ancestors.add(predecessor_id)
                    pending.append(predecessor_id)
        if isinstance(phase_id, str):
            ancestors.discard(phase_id)
        return ancestors

    for index, item in objects(lists["ecosystem"]):
        path = f"ecosystem[{index}]"
        references(item, "dependency_ids", path, dependency_ids, 4)
        gap_id = item.get("gap")
        gap = records.get(gap_id) if isinstance(gap_id, str) and gap_id in gap_ids else None
        if gap_id is not None and gap is None:
            error("unknown_reference", f"{path}.gap", "Lacuna referenciada não existe", 4)
        if mode == "finish" and not present(item.get("capacity")):
            related = gap.get("related_ids") if gap else None
            if not isinstance(related, list) or item.get("id") not in related:
                error("untraced_gap", f"{path}.gap", "Capacidade desconhecida exige lacuna vinculada à entidade", 4)

    edges = {}
    for index, item in objects(lists["dependencies"]):
        path = f"dependencies[{index}]"
        source, target = item.get("source_id"), item.get("target_id")
        for key, value in (("source_id", source), ("target_id", target)):
            if not isinstance(value, str) or value not in initiative_ids:
                error("unknown_reference", f"{path}.{key}", "Iniciativa referenciada não existe", 4)
        if source == target:
            error("self_dependency", f"{path}.target_id", "Iniciativa não pode depender de si", 4)
        elif isinstance(source, str) and isinstance(target, str) and source in initiative_ids and target in initiative_ids:
            edges.setdefault(source, set()).add(target)
        references(item, "evidence_ids", path, evidence_ids, 7)
        references(item, "gap_ids", path, gap_ids, 7)
        if mode == "finish":
            for key in ("condition", "delay_impact"):
                required(item, key, path, 4)
    visited, active = set(), set()

    def has_cycle(node):
        if node in active:
            return True
        if node in visited:
            return False
        active.add(node)
        found = any(has_cycle(next_node) for next_node in edges.get(node, ()))
        active.remove(node)
        visited.add(node)
        return found

    if any(has_cycle(node) for node in initiative_ids if node not in visited):
        error("dependency_cycle", "dependencies", "Dependências formam ciclo", 4)

    for index, gate in objects(lists["gates"]):
        path = f"gates[{index}]"
        if not isinstance(gate.get("initiative_id"), str) or gate.get("initiative_id") not in initiative_ids:
            error("unknown_reference", f"{path}.initiative_id", "Iniciativa inexistente", 5)
        if not isinstance(gate.get("phase_id"), str) or gate.get("phase_id") not in phase_ids:
            error("unknown_reference", f"{path}.phase_id", "Fase inexistente", 5)
        if gate.get("domain") not in DOMAINS:
            error("domain", f"{path}.domain", "Domínio desconhecido", 5)
        references(gate, "evidence_ids", path, evidence_ids, 7)
        references(gate, "gap_ids", path, gap_ids, 7)
        if mode == "finish":
            required(gate, "question", path, 5)
            required(gate, "owner", path, 5)
            required(gate, "decision", path, 5)
            required(gate, "status", path, 5)
            if not iso_date(gate.get("review_date")):
                error("date", f"{path}.review_date", "Revisão ISO obrigatória", 5)
            if not gate.get("evidence_ids") and not gate.get("gap_ids"):
                error("untraced_gate", path, "Gate exige evidência ou lacuna", 5)
        status, decision = gate.get("status"), gate.get("decision")
        if decision is not None and (not isinstance(decision, str) or decision not in {"pendente", "aprovado", "rejeitado", "revisar"}):
            error("decision", f"{path}.decision", "Decisão deve usar um valor permitido", 5)
        if status is not None and (not isinstance(status, str) or status not in GATE_STATUS_DECISIONS):
            error("gate_state", f"{path}.status", "Status de gate deve usar um valor permitido", 5)
        if (isinstance(status, str) and status in GATE_STATUS_DECISIONS and decision is not None
            and (not isinstance(decision, str) or decision not in GATE_STATUS_DECISIONS[status])):
            error("gate_state", f"{path}.status", "Combinação de status e decisão não permitida", 5)
        cited_evidence = gate.get("evidence_ids")
        valid_evidence = (isinstance(cited_evidence, list) and bool(cited_evidence)
                          and all(isinstance(ref, str) and ref in evidence_ids for ref in cited_evidence))
        if decision == "aprovado" and (not present(gate.get("decision_record")) or not valid_evidence):
            error("premature_approval", f"{path}.decision", "Aprovação exige decisão registrada e evidência", 5)
        if status == "Avançado" and (decision != "aprovado" or not present(gate.get("decision_record")) or not valid_evidence):
            error("premature_advance", f"{path}.status", "Gate avançado exige aprovação, evidência e registro", 5)
        if status == "Pronto para gate" and (decision not in ("pendente", "revisar") or not ready_gate(gate)):
            error("premature_readiness", f"{path}.status",
                  "Gate pronto exige evidência material, lacunas resolvidas e predecessores concluídos", 5)
    if mode == "finish":
        actual_gates = {
            (gate["initiative_id"], gate["phase_id"], gate["domain"])
            for _, gate in objects(lists["gates"])
            if all(isinstance(gate.get(key), str) for key in ("initiative_id", "phase_id", "domain"))
        }
        for index, initiative in objects(lists["initiatives"]):
            for phase_index, phase in objects(initiative.get("phases")):
                initiative_id, phase_id = initiative.get("id"), phase.get("id")
                if not isinstance(initiative_id, str) or not isinstance(phase_id, str):
                    continue
                expected = {(initiative_id, phase_id, domain) for domain in DOMAINS}
                if not expected <= actual_gates:
                    error("missing_gate", "gates", "Falta gate para fase e domínio", 5)

    for index, evidence in objects(lists["evidence_log"]):
        path = f"evidence_log[{index}]"
        if mode == "finish":
            required(evidence, "source", path, 7)
            required(evidence, "evidence", path, 7)
            classification = evidence.get("classification")
            if not isinstance(classification, str) or classification not in CLASSIFICATIONS:
                error("classification", f"{path}.classification", "Classificação explícita obrigatória", 7)
            if classification == "fato" and not present(evidence.get("url_or_path")):
                error("source", f"{path}.url_or_path", "Fato exige fonte verificável", 7)
        references(evidence, "related_ids", path, records, 7)
    for index, assumption in objects(lists["assumptions"]):
        path = f"assumptions[{index}]"
        references(assumption, "evidence_ids", path, evidence_ids, 7)
        references(assumption, "related_ids", path, records, 7)
        assumption_class = assumption.get("classification")
        if mode == "finish" and (not isinstance(assumption_class, str) or assumption_class not in {"hipótese", "estimativa", "benchmark"}):
            error("classification", f"{path}.classification", "Premissa precisa de classificação não factual", 7)
    task_edges = {}
    for index, task in objects(lists["operational_backlog"]):
        path = f"operational_backlog[{index}]"
        if not isinstance(task.get("initiative_id"), str) or task.get("initiative_id") not in initiative_ids:
            error("unknown_reference", f"{path}.initiative_id", "Iniciativa inexistente", 6)
        if not isinstance(task.get("phase_id"), str) or task.get("phase_id") not in phase_ids:
            error("unknown_reference", f"{path}.phase_id", "Fase inexistente", 6)
        elif phase_owners.get(task["phase_id"]) != task.get("initiative_id"):
            error("phase_reference", f"{path}.phase_id", "Fase deve pertencer à iniciativa da atividade", 6)
        references(task, "predecessor_ids", path, task_ids | phase_ids, 6)
        ancestors = predecessor_phases(task.get("phase_id"))
        predecessors = task.get("predecessor_ids", [])
        for predecessor_index, ref in enumerate(predecessors if isinstance(predecessors, list) else []):
            reference_path = f"{path}.predecessor_ids[{predecessor_index}]"
            if not isinstance(ref, str) or ref not in task_ids | phase_ids:
                continue
            if ref == task.get("id"):
                error("self_predecessor", reference_path, "Atividade não pode ser predecessora de si mesma", 6)
                continue
            if ref in task_ids:
                predecessor = records[ref]
                predecessor_phase = predecessor.get("phase_id")
                compatible = (isinstance(predecessor_phase, str) and predecessor_phase in phase_ids
                              and phase_owners.get(predecessor_phase) == predecessor.get("initiative_id")
                              and (predecessor_phase == task.get("phase_id") or predecessor_phase in ancestors))
                if present(task.get("id")):
                    task_edges.setdefault(task["id"], []).append((ref, reference_path))
            else:
                compatible = ref in ancestors
            if not compatible:
                error("predecessor_reference", reference_path,
                      "Predecessor deve ser tarefa da mesma fase ou pertencer a uma fase antecessora", 6)
        references(task, "evidence_ids", path, evidence_ids, 7)
        references(task, "gap_ids", path, gap_ids, 7)
        task_status = task.get("status")
        if not isinstance(task_status, str) or task_status not in BACKLOG_STATUSES:
            error("status", f"{path}.status", "Status operacional deve usar um valor permitido", 6)
        if (iso_date(task.get("start_date")) and iso_date(task.get("end_date"))
            and task["end_date"] < task["start_date"]):
            error("schedule", f"{path}.end_date", "Fim não pode ser anterior ao início", 6)
        if mode == "finish":
            for key in ("activity", "owner", "output", "exit_criteria"):
                required(task, key, path, 6)
            for key in ("start_date", "end_date"):
                if task.get(key) is not None and not iso_date(task.get(key)):
                    error("date", f"{path}.{key}", "Data ISO inválida", 6)
            if not iso_date(task.get("start_date")) and not task.get("gap_ids"):
                error("schedule", f"{path}.start_date", "Prazo desconhecido exige lacuna", 6)
            effort = task.get("effort")
            if not isinstance(effort, dict) or (effort.get("value") is None and not task.get("gap_ids")):
                error("untraced_gap", f"{path}.effort", "Esforço desconhecido exige lacuna", 6)
            elif effort.get("value") is not None and (isinstance(effort["value"], bool) or
                not isinstance(effort["value"], (int, float)) or effort["value"] < 0):
                error("effort", f"{path}.effort.value", "Esforço deve ser número não negativo", 6)
    visited_tasks, active_tasks = set(), set()

    def check_task_cycles(task_id):
        active_tasks.add(task_id)
        for predecessor_id, reference_path in task_edges.get(task_id, []):
            if predecessor_id in active_tasks:
                error("task_dependency_cycle", reference_path, "Ciclo entre predecessores de atividades", 6)
            elif predecessor_id not in visited_tasks:
                check_task_cycles(predecessor_id)
        active_tasks.remove(task_id)
        visited_tasks.add(task_id)

    for task_id in task_ids:
        if task_id not in visited_tasks:
            check_task_cycles(task_id)
    for index, item in objects(lists["cadence"]):
        if mode == "finish":
            for key in ("ritual", "frequency", "owner"):
                required(item, key, f"cadence[{index}]", 6)

    summary = {
        "mode": mode,
        "error_count": len(errors),
        "warning_count": len(warnings),
        "initiative_count": len(lists["initiatives"]),
        "gate_count": len(lists["gates"]),
        "open_item_count": len(lists["open_items"]),
    }
    return {"valid": not errors, "errors": errors, "warnings": warnings, "summary": summary}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--mode", choices=("draft", "finish"), required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        config = json.loads(args.input.read_text(encoding="utf-8"))
        diagnostic = validate(config, args.mode)
    except (OSError, json.JSONDecodeError) as exc:
        diagnostic = {"valid": False, "errors": [{"code": "input", "path": "$", "message": str(exc), "stage": 0}],
                      "warnings": [], "summary": {"mode": args.mode, "error_count": 1, "warning_count": 0}}
    output = json.dumps(diagnostic, ensure_ascii=False, indent=2) + "\n"
    try:
        if args.output:
            args.output.write_text(output, encoding="utf-8")
        else:
            sys.stdout.write(output)
    except OSError as exc:
        print(f"Não foi possível escrever o diagnóstico: {exc}", file=sys.stderr)
        return 1
    return 0 if diagnostic["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
