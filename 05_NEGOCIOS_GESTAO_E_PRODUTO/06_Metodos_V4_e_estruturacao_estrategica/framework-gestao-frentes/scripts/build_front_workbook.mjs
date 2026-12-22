#!/usr/bin/env node
import fs from 'node:fs/promises';
import path from 'node:path';
import { homedir } from 'node:os';
import { createRequire } from 'node:module';
import { spawnSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { existsSync } from 'node:fs';

const nodeModules = process.env.FRONT_WORKBOOK_NODE_MODULES || path.join(homedir(), '.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules');
const require = createRequire(path.join(nodeModules, '.front-workbook-resolver.cjs'));
const { Workbook, SpreadsheetFile } = require('@oai/artifact-tool');
const skillRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const tabs = ['Resumo', 'Descoberta', 'Ecossistema', 'Gantt Operacional', 'Portfólio', 'Dependências', 'Gates PMBOK', 'Gantt Estratégico', 'Cadência'];

function argumentsFrom(argv) {
  const args = { overwrite: false };
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === '--overwrite') args.overwrite = true;
    else if (argv[i] === '--input' || argv[i] === '--output') args[argv[i].slice(2)] = argv[++i];
    else throw new Error(`Argumento desconhecido: ${argv[i]}`);
  }
  if (!args.input || !args.output) throw new Error('Use --input front-config.json --output destino.xlsx [--overwrite]');
  if (path.extname(args.output).toLowerCase() !== '.xlsx') throw new Error('O destino deve ser .xlsx');
  return args;
}

function safeText(value) {
  if (value === null || value === undefined) return null;
  if (typeof value !== 'string') return value;
  return /^[=+@\-]/.test(value) ? `'${value}` : value;
}
function text(value) { return safeText(value); }
function joined(value) { return Array.isArray(value) && value.length ? text(value.join(', ')) : null; }
function date(value) { return value ? new Date(`${value}T00:00:00.000Z`) : null; }
function idList(value) { return Array.isArray(value) && value.length ? value.join(', ') : null; }
function metricValue(value) { return typeof value === 'string' ? value.replace(/[\r\n]+/g, ' ') : value; }
function metricsText(metrics) {
  return metrics?.map(metric => [
    metricValue(metric.name),
    `Meta: ${metricValue(metric.target) ?? 'A confirmar'}`,
    `Unidade: ${metricValue(metric.unit) ?? 'A confirmar'}`,
    metric.evidence_ids?.length ? `Evidências: ${idList(metric.evidence_ids)}` : null,
    metric.gap_ids?.length ? `Lacunas: ${idList(metric.gap_ids)}` : null,
  ].filter(value => value !== null).join(' | ')).join('\n') || null;
}
function col(index) {
  let out = '';
  for (let n = index + 1; n > 0; n = Math.floor((n - 1) / 26)) out = String.fromCharCode(65 + (n - 1) % 26) + out;
  return out;
}
function formulaString(value) { return String(value).replaceAll('"', '""'); }
function link(sheet, address, target, label) {
  if (!target) return;
  sheet.getRange(address).formulas = [[`=HYPERLINK("${formulaString(target)}","${formulaString(label)}")`]];
  sheet.getRange(address).format.font = { name: 'Arial', size: 10, color: '#0563C1', underline: 'single' };
}
function sourceTarget(value, baseDir) {
  if (typeof value !== 'string' || !value || /[\u0000-\u001f]/.test(value)) return null;
  try {
    const parsed = new URL(value);
    if (['http:', 'https:'].includes(parsed.protocol) && parsed.hostname && !parsed.username && !parsed.password) return parsed.href;
    return null;
  } catch { /* A non-URL may be a local path. */ }
  if (/^[a-z][a-z\d+.-]*:/i.test(value)) return null;
  const local = path.resolve(baseDir, value);
  return existsSync(local) ? pathToFileURL(local).href : null;
}

function createTable(workbook, name, headers, rows, options = {}) {
  const sheet = workbook.worksheets.getItem(name);
  const top = options.top || 1;
  const last = col(headers.length - 1);
  sheet.showGridLines = false;
  sheet.getRange(`A${top}:${last}${top}`).values = [headers];
  if (rows.length) {
    sheet.getRange(`A${top + 1}:${last}${top + rows.length}`).values = rows.map(row => row.map(text));
  }
  const table = sheet.tables.add(`A${top}:${last}${top + rows.length}`, true, `Front${tabs.indexOf(name) + 1}Table`);
  table.showFilterButton = true;
  sheet.freezePanes.freezeRows(top);
  if (name === 'Resumo') sheet.freezePanes.freezeColumns(1);
  const header = sheet.getRange(`A${top}:${last}${top}`);
  header.format.fill = '#17365D';
  header.format.font = { name: 'Arial', size: 10, bold: true, color: '#FFFFFF' };
  header.format.rowHeight = 30;
  header.format.verticalAlignment = 'center';
  header.format.horizontalAlignment = 'center';
  const used = sheet.getRange(`A${top}:${last}${Math.max(top + rows.length, top)}`);
  used.format.font = { name: 'Arial', size: 10 };
  header.format.font = { name: 'Arial', size: 10, bold: true, color: '#FFFFFF' };
  for (let i = 0; i < headers.length; i++) {
    const contentWidth = Math.max(0, ...rows.map(row => String(row[i] ?? '').length));
    const width = Math.min(72, Math.max(14, headers[i].length + 4, contentWidth + 4, headers[i] === 'Atividade' ? 25 : 0));
    sheet.getRange(`${col(i)}${top}:${col(i)}${Math.max(top + rows.length, top)}`).format.columnWidth = width;
  }
  return sheet;
}

function nextGate(config) {
  const pending = config.gates.filter(g => g.decision !== 'aprovado');
  return [...pending].filter(g => g.review_date).sort((a, b) => a.review_date.localeCompare(b.review_date))[0];
}

function build(config, sourceDir) {
  const workbook = Workbook.create();
  for (const name of tabs) workbook.worksheets.add(name);
  const initiativeById = new Map(config.initiatives.map(item => [item.id, item]));
  const phaseById = new Map(config.initiatives.flatMap(item => item.phases.map(phase => [phase.id, { ...phase, initiative: item }])));
  const gateById = new Map(config.gates.map(gate => [gate.id, gate]));
  const evidenceRows = [];
  for (const item of config.evidence_log) evidenceRows.push([item.id, item.summary, item.type, item.evidence, item.classification, null, null, date(item.date), item.source, item.impact, null, item.url_or_path, idList(item.related_ids), null]);
  for (const item of config.assumptions) evidenceRows.push([item.id, item.description, 'premissa', item.basis, item.classification, null, item.owner, date(item.review_date), idList(item.evidence_ids), item.impact, 'Revisar premissa', null, idList(item.related_ids), null]);
  for (const item of config.open_items) evidenceRows.push([item.id, item.description, 'pendência', item.pending_decision, 'lacuna', null, item.owner, date(item.review_date), item.review_trigger, item.impact, item.pending_decision, null, idList(item.related_ids), item.status]);
  const discovery = createTable(workbook, 'Descoberta', ['ID', 'Pergunta/hipótese', 'Método', 'Evidência', 'Classificação', 'Confiança', 'Dono', 'Data de revisão', 'Fonte', 'Impacto', 'Próxima ação', 'URL/caminho', 'Relações', 'Status'], evidenceRows);
  discovery.getRange(`H2:H${evidenceRows.length + 1}`).setNumberFormat('dd/mm/yyyy');

  const ecosystemRows = config.ecosystem.map(item => [item.id, item.entity, item.role, item.capacity, item.coverage, idList(item.dependency_ids), item.risk, item.next_action, item.availability, item.resource, item.cost ?? null, item.sla ?? null, item.gap, null]);
  const ecosystem = createTable(workbook, 'Ecossistema', ['ID', 'Entidade', 'Papel', 'Capacidade', 'Cobertura', 'Dependências', 'Risco', 'Próximo contato/ação', 'Disponibilidade', 'Recurso', 'Custo', 'SLA', 'Lacuna', 'Abrir dependência'], ecosystemRows);

  const operationalRows = config.operational_backlog.map(item => [item.id, initiativeById.get(item.initiative_id)?.name ?? item.initiative_id, phaseById.get(item.phase_id)?.name ?? item.phase_id, item.activity, idList(item.predecessor_ids), item.owner, item.effort?.value ?? null, date(item.start_date), date(item.end_date), item.status, item.output, item.exit_criteria, item.effort?.unit, item.effort?.basis, idList(item.gap_ids), item.initiative_id, item.phase_id, null]);
  const operational = createTable(workbook, 'Gantt Operacional', ['ID', 'Iniciativa', 'Fase', 'Atividade', 'Predecessor', 'Responsável', 'Esforço', 'Início', 'Fim', 'Status', 'Output', 'Critério', 'Unidade esforço', 'Base esforço', 'Lacunas', 'ID iniciativa', 'ID fase', 'Abrir iniciativa'], operationalRows);
  operational.getRange(`H2:I${operationalRows.length + 1}`).setNumberFormat('dd/mm/yyyy');
  operational.getRange(`J2:J${Math.max(operationalRows.length + 1, 2)}`).dataValidation = { rule: { type: 'list', values: ['planejado', 'em andamento', 'concluído', 'Bloqueado', 'Pronto para gate', 'Avançado'] } };

  const portfolioRows = config.initiatives.map(item => {
    const current = phaseById.get(item.current_phase_id);
    const metric = metricsText(item.metrics);
    return [item.id, item.name, item.priority, current?.name ?? null, joined(item.outputs), metric, joined(item.risks), current?.next_gate_id ?? null, item.status, item.owner, item.objective, item.current_phase_id, null, null];
  });
  const portfolio = createTable(workbook, 'Portfólio', ['ID', 'Iniciativa', 'Prioridade', 'Fase atual', 'Output', 'Métrica', 'Risco', 'Gate', 'Status', 'Dono', 'Objetivo', 'ID fase', 'Abrir fase', 'Abrir gate'], portfolioRows);
  portfolio.getRange(`F2:F${portfolioRows.length + 1}`).format.wrapText = true;
  portfolio.getRange(`I2:I${Math.max(portfolioRows.length + 1, 2)}`).dataValidation = { rule: { type: 'list', values: ['Bloqueado', 'Pronto para gate', 'Avançado'] } };

  const dependencyRows = config.dependencies.map(item => [item.id, item.source_id, item.target_id, item.type, item.condition, item.delay_impact, item.status, item.rationale, [idList(item.evidence_ids), idList(item.gap_ids)].filter(Boolean).join(', ') || null, null, null]);
  const dependencies = createTable(workbook, 'Dependências', ['ID', 'Origem', 'Destino', 'Tipo', 'Condição', 'Impacto', 'Status', 'Racional', 'Evidência/lacuna', 'Abrir origem', 'Abrir destino'], dependencyRows);

  const canonicalGates = config.initiatives.flatMap(item => item.phases.flatMap(phase => config.domains.map(domain => gateById.get(phase.domains[domain]))));
  const canonicalIds = new Set(canonicalGates.map(gate => gate.id));
  const orderedGates = [...canonicalGates, ...config.gates.filter(gate => !canonicalIds.has(gate.id))];
  const gateRows = orderedGates.map(item => [item.id, item.initiative_id, item.phase_id, item.domain, item.question, [idList(item.evidence_ids), idList(item.gap_ids)].filter(Boolean).join(', ') || null, item.owner, date(item.review_date), item.decision, item.status, item.decision_record, item.evidence_ids?.[0] ?? null, item.gap_ids?.[0] ?? null, null, null]);
  const gates = createTable(workbook, 'Gates PMBOK', ['ID', 'Iniciativa', 'Fase', 'Domínio', 'Pergunta', 'Evidência/lacuna', 'Dono', 'Revisão', 'Decisão', 'Status', 'Registro de decisão', 'Evidência principal', 'Lacuna principal', 'Abrir evidência', 'Abrir lacuna'], gateRows);
  gates.getRange(`H2:H${gateRows.length + 1}`).setNumberFormat('dd/mm/yyyy');
  gates.getRange(`J2:J${gateRows.length + 1}`).dataValidation = { rule: { type: 'list', values: ['Bloqueado', 'Pronto para gate', 'Avançado'] } };

  const strategicRows = config.initiatives.flatMap(item => item.phases.map(phase => [phase.id, item.name, phase.name, phase.period ?? (phase.start_date && phase.end_date ? `${phase.start_date} a ${phase.end_date}` : null), idList(phase.predecessor_ids), phase.tangible_output, phase.next_gate_id, phase.confidence, phase.tangible_output, phase.effort?.basis, item.id, phase.start_date ? date(phase.start_date) : null, phase.end_date ? date(phase.end_date) : null]));
  const strategic = createTable(workbook, 'Gantt Estratégico', ['ID', 'Iniciativa', 'Fase', 'Trimestre/período', 'Predecessor', 'Marco', 'Decisão', 'Confiança', 'Output', 'Premissa', 'ID iniciativa', 'Início exato', 'Fim exato'], strategicRows);
  strategic.getRange(`L2:M${strategicRows.length + 1}`).setNumberFormat('dd/mm/yyyy');

  const cadenceRows = config.cadence.map(item => [item.id, item.ritual, item.purpose, joined(item.participants), item.frequency, item.input, item.output, item.owner]);
  createTable(workbook, 'Cadência', ['ID', 'Ritual', 'Propósito', 'Participantes', 'Frequência', 'Input', 'Output', 'Dono'], cadenceRows);

  const next = nextGate(config);
  const pendingReview = [...config.open_items.map(item => item.review_date), ...config.gates.map(item => item.review_date)].filter(Boolean).sort()[0] ?? null;
  const currentNames = [...new Set(config.initiatives.map(item => phaseById.get(item.current_phase_id)?.name).filter(Boolean))];
  const summaryHeaders = ['Frente', 'Objetivo', 'Sponsor', 'Dono operacional', 'Horizonte', 'Saúde', 'Próximo gate', 'Decisões pendentes', 'Prioridade', 'Estágio', 'Riscos principais', 'Próxima revisão', 'Capacidade', 'Gates bloqueados', 'Gates prontos', 'Gates avançados', 'Gates vencidos', 'Gates para revisar', 'Gates rejeitados', 'Abrir próximo gate'];
  const summary = workbook.worksheets.getItem('Resumo');
  summary.showGridLines = false;
  summary.getRange('A1:T1').values = [summaryHeaders];
  const summaryRow = [config.front.name, config.front.purpose, config.front.sponsor, config.front.operational_owner, config.front.horizon, null, next?.id ?? null, null, null, currentNames.length === 1 ? currentNames[0] : 'Múltiplas fases', joined(config.initiatives.flatMap(item => item.risks)), date(pendingReview), joined(config.ecosystem.map(item => item.capacity).filter(Boolean)), null, null, null, null, null, null, null];
  summary.getRange('A2:T2').values = [summaryRow];
  summary.getRange('L2').setNumberFormat('dd/mm/yyyy');
  summary.getRange('H2').formulas = [[`=COUNTIFS('Descoberta'!C2:C${evidenceRows.length + 1},"pendência",'Descoberta'!N2:N${evidenceRows.length + 1},"<>fechado")+COUNTIF('Gates PMBOK'!I2:I${gateRows.length + 1},"pendente")+COUNTIF('Gates PMBOK'!I2:I${gateRows.length + 1},"revisar")`]];
  summary.getRange('N2').formulas = [[`=COUNTIF('Gates PMBOK'!J2:J${gateRows.length + 1},"Bloqueado")`]];
  summary.getRange('O2').formulas = [[`=COUNTIF('Gates PMBOK'!J2:J${gateRows.length + 1},"Pronto para gate")`]];
  summary.getRange('P2').formulas = [[`=COUNTIF('Gates PMBOK'!J2:J${gateRows.length + 1},"Avançado")`]];
  summary.getRange('Q2').formulas = [[`=COUNTIFS('Gates PMBOK'!H2:H${gateRows.length + 1},">0",'Gates PMBOK'!H2:H${gateRows.length + 1},"<"&TODAY(),'Gates PMBOK'!I2:I${gateRows.length + 1},"<>aprovado")`]];
  summary.getRange('R2').formulas = [[`=COUNTIF('Gates PMBOK'!I2:I${gateRows.length + 1},"revisar")`]];
  summary.getRange('S2').formulas = [[`=COUNTIF('Gates PMBOK'!I2:I${gateRows.length + 1},"rejeitado")`]];
  summary.getRange('Q2').setNumberFormat('0');
  summary.getRange('F2').formulas = [['=IF(OR(N2>0,Q2>0,S2>0),"vermelha",IF(H2>0,"amarela",IF(G2<>"","verde","sem dados")))']];
  summary.getRange('A1:T1').format.fill = '#17365D';
  summary.getRange('A1:T1').format.font = { name: 'Arial', size: 10, bold: true, color: '#FFFFFF' };
  summary.getRange('A2:T2').format.font = { name: 'Arial', size: 10 };
  summary.getRange('A1:T1').format.rowHeight = 30;
  for (let i = 0; i < summaryHeaders.length; i++) summary.getRange(`${col(i)}1:${col(i)}2`).format.columnWidth = Math.min(72, Math.max(16, summaryHeaders[i].length + 4, String(summaryRow[i] ?? '').length + 4));
  summary.getRange('A3').values = [['Navegação']];
  summary.getRange('B3:T3').merge();
  summary.getRange('B3').values = [['Links por fórmula: abrir e recalcular no Excel antes de usar. A navegação não é garantida em visualizadores sem recálculo.']];
  summary.getRange('B3:T3').format.wrapText = true;
  summary.getRange('B3:T3').format.rowHeight = 30;
  summary.getRange('A4').values = [['Legenda de saúde']];
  summary.getRange('B4').values = [['Vermelha: gate bloqueado, vencido ou rejeitado; amarela: decisão pendente, revisar ou lacuna aberta; verde: sem pendência e próximo gate definido.']];
  summary.getRange('A5:N5').values = [['ID', 'Iniciativa', 'Prioridade', 'Fase atual', 'Status', 'Próximo gate', 'Dono', 'Output', 'Métrica', 'Risco', 'Objetivo', 'ID fase', 'Abrir portfólio', 'Abrir gate']];
  const summaryRows = config.initiatives.map(item => {
    const phase = phaseById.get(item.current_phase_id);
    return [item.id, item.name, item.priority, phase?.name ?? null, item.status, phase?.next_gate_id ?? null, item.owner, joined(item.outputs), metricsText(item.metrics), joined(item.risks), item.objective, item.current_phase_id, null, null];
  });
  summary.getRange(`A6:N${5 + summaryRows.length}`).values = summaryRows.map(row => row.map(text));
  summary.getRange(`I6:I${5 + summaryRows.length}`).format.wrapText = true;
  summary.getRange(`I5:I${5 + summaryRows.length}`).format.columnWidth = 72;
  const summaryTable = summary.tables.add(`A5:N${5 + summaryRows.length}`, true, 'FrontSummaryInitiatives');
  summaryTable.showFilterButton = true;
  summary.getRange('A5:N5').format.fill = '#17365D';
  summary.getRange('A5:N5').format.font = { name: 'Arial', size: 10, bold: true, color: '#FFFFFF' };
  const portfolioAddress = new Map(config.initiatives.map((item, i) => [item.id, `#'Portfólio'!A${i + 2}`]));
  const phaseAddress = new Map(config.initiatives.flatMap(item => item.phases).map((phase, i) => [phase.id, `#'Gantt Estratégico'!A${i + 2}`]));
  const gateAddress = new Map(orderedGates.map((gate, i) => [gate.id, `#'Gates PMBOK'!A${i + 2}`]));
  const evidenceAddress = new Map(evidenceRows.map((row, i) => [row[0], `#'Descoberta'!A${i + 2}`]));
  const dependencyAddress = new Map(config.dependencies.map((item, i) => [item.id, `#'Dependências'!A${i + 2}`]));
  link(summary, 'T2', gateAddress.get(next?.id), next?.id);
  config.initiatives.forEach((item, i) => {
    const row = i + 6;
    link(summary, `M${row}`, portfolioAddress.get(item.id), item.id);
    const gate = phaseById.get(item.current_phase_id)?.next_gate_id;
    link(summary, `N${row}`, gateAddress.get(gate), gate);
    link(portfolio, `M${i + 2}`, phaseAddress.get(item.current_phase_id), item.current_phase_id);
    link(portfolio, `N${i + 2}`, gateAddress.get(gate), gate);
  });
  config.operational_backlog.forEach((item, i) => link(operational, `R${i + 2}`, portfolioAddress.get(item.initiative_id), item.initiative_id));
  config.dependencies.forEach((item, i) => {
    link(dependencies, `J${i + 2}`, portfolioAddress.get(item.source_id), item.source_id);
    link(dependencies, `K${i + 2}`, portfolioAddress.get(item.target_id), item.target_id);
  });
  orderedGates.forEach((item, i) => {
    link(gates, `N${i + 2}`, evidenceAddress.get(item.evidence_ids?.[0]), item.evidence_ids?.[0]);
    link(gates, `O${i + 2}`, evidenceAddress.get(item.gap_ids?.[0]), item.gap_ids?.[0]);
  });
  config.ecosystem.forEach((item, i) => link(ecosystem, `N${i + 2}`, dependencyAddress.get(item.dependency_ids?.[0]), item.dependency_ids?.[0]));
  config.evidence_log.forEach((item, i) => link(discovery, `L${i + 2}`, sourceTarget(item.url_or_path, sourceDir), item.url_or_path));
  summary.freezePanes.freezeRows(1);
  summary.freezePanes.freezeColumns(1);

  return workbook;
}

async function main() {
  const args = argumentsFrom(process.argv.slice(2));
  const input = path.resolve(args.input);
  const output = path.resolve(args.output);
  const validator = path.join(skillRoot, 'scripts/validate_front_config.py');
  const validationPython = process.env.FRONT_WORKBOOK_PYTHON || (process.platform === 'win32' ? 'python.exe' : 'python3');
  const validation = spawnSync(validationPython, [validator, '--input', input, '--mode', 'finish'], { encoding: 'utf8' });
  if (validation.error) throw validation.error;
  if (validation.status !== 0) throw new Error(`Configuração inválida em finish:\n${validation.stdout || validation.stderr}`);
  const config = JSON.parse(await fs.readFile(input, 'utf8'));
  const approved = path.resolve(path.dirname(input), config.front.approved_destination.workbook);
  if (output !== approved) throw new Error(`Destino difere de front.approved_destination.workbook: ${output} (aprovado: ${approved})`);
  try {
    const entry = await fs.lstat(output);
    if (entry.isSymbolicLink()) throw new Error(`Destino não pode ser symlink: ${output}`);
    if (!args.overwrite) throw new Error(`Arquivo já existe: ${output}. Use --overwrite após aprovação específica.`);
  } catch (error) { if (error.code !== 'ENOENT') throw error; }
  const workbook = build(config, path.dirname(input));
  workbook.recalculate();
  const errors = await workbook.inspect({ kind: 'match', searchTerm: '#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!', options: { useRegex: true, maxResults: 100 }, summary: 'final formula error scan' });
  if (errors.ndjson.includes('"match"')) throw new Error(`Erros de fórmula: ${errors.ndjson}`);
  await fs.mkdir(path.dirname(output), { recursive: true });
  const xlsx = await SpreadsheetFile.exportXlsx(workbook);
  const temporary = await fs.mkdtemp(path.join(path.dirname(output), '.front-workbook-export-'));
  try {
    const artifactPath = path.join(temporary, 'artifact.xlsx');
    await xlsx.save(artifactPath);
    if (args.overwrite) await fs.rename(artifactPath, output);
    else await fs.link(artifactPath, output);
  } finally {
    await fs.rm(temporary, { recursive: true, force: true });
  }
  console.log(output);
}

main().catch(error => { console.error(error.message); process.exitCode = 1; });
