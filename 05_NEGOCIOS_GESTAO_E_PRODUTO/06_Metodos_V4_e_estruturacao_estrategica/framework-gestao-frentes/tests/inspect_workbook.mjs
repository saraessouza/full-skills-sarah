import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import { existsSync } from 'node:fs';
import path from 'node:path';
import { homedir } from 'node:os';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';

const nodeModules = process.env.FRONT_WORKBOOK_NODE_MODULES || path.join(homedir(), '.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules');
const require = createRequire(path.join(nodeModules, '.front-workbook-resolver.cjs'));
const { FileBlob, SpreadsheetFile } = require('@oai/artifact-tool');
const JSZip = require('jszip');
const expectedSheets = ['Resumo', 'Descoberta', 'Ecossistema', 'Gantt Operacional', 'Portfólio', 'Dependências', 'Gates PMBOK', 'Gantt Estratégico', 'Cadência'];

const input = process.argv[process.argv.indexOf('--input') + 1];
const configPath = process.argv[process.argv.indexOf('--config') + 1];
if (!input || !configPath) throw new Error('Use --input arquivo.xlsx --config front-config.json');
const config = JSON.parse(await fs.readFile(configPath, 'utf8'));
let workbook;
try { workbook = await SpreadsheetFile.importXlsx(await FileBlob.load(input)); }
catch (error) { throw new Error(`Falha ao importar XLSX: ${error.message}`); }
assert.deepEqual(workbook.worksheets.items.map(sheet => sheet.name), expectedSheets);

function rows(name) {
  return workbook.worksheets.getItem(name).getUsedRange().values;
}
function column(name, header) {
  const data = rows(name);
  const index = data[0].indexOf(header);
  assert.ok(index >= 0, `${name}: cabeçalho ${header} ausente`);
  return data.slice(1).filter(row => row.some(value => value !== null && value !== '')).map(row => row[index]);
}
function value(name, address) {
  return workbook.worksheets.getItem(name).getRange(address).values[0][0];
}
function formula(name, address) {
  return workbook.worksheets.getItem(name).getRange(address).formulas[0][0];
}
function sourceTarget(source) {
  if (typeof source !== 'string' || !source || /[\u0000-\u001f]/.test(source)) return null;
  try {
    const url = new URL(source);
    return ['http:', 'https:'].includes(url.protocol) && url.hostname && !url.username && !url.password ? url.href : null;
  } catch { /* A non-URL may be a local path. */ }
  if (/^[a-z][a-z\d+.-]*:/i.test(source)) return null;
  const local = path.resolve(path.dirname(configPath), source);
  return existsSync(local) ? pathToFileURL(local).href : null;
}

assert.equal(column('Portfólio', 'ID').length, config.initiatives.length);
config.initiatives.forEach((initiative, index) => {
  for (const [sheet, address] of [['Portfólio', `F${index + 2}`], ['Resumo', `I${index + 6}`]]) {
    const metricLines = String(value(sheet, address)).split('\n');
    assert.equal(metricLines.length, initiative.metrics.length, `${sheet}: métricas omitidas`);
    initiative.metrics.forEach((metric, metricIndex) => {
      const metricText = metricLines[metricIndex];
      const normalized = field => String(field ?? 'A confirmar').replace(/[\r\n]+/g, ' ');
      for (const expected of [normalized(metric.name), `Meta: ${normalized(metric.target)}`,
        `Unidade: ${normalized(metric.unit)}`,
        ...(metric.evidence_ids?.length ? [`Evidências: ${metric.evidence_ids.join(', ')}`] : []),
        ...(metric.gap_ids?.length ? [`Lacunas: ${metric.gap_ids.join(', ')}`] : [])]) {
        assert.ok(metricText.includes(expected), `${sheet} ${address}: métrica perdeu ${expected}`);
      }
      assert.ok(!formula(sheet, address), `${sheet}: métrica deve permanecer texto`);
    });
  }
});
assert.equal(new Set(column('Gates PMBOK', 'Domínio')).size, 7);
assert.equal(column('Gates PMBOK', 'ID').length, config.gates.length);
assert.deepEqual(new Set(column('Gates PMBOK', 'ID')), new Set(config.gates.map(gate => gate.id)), 'Gates extras não podem ser omitidos');
assert.ok(value('Resumo', 'B2'));
assert.equal(value('Resumo', 'A2'), config.front.name);
assert.match(String(value('Resumo', 'B3')), /recalcular.*Excel/i, 'Resumo deve avisar que hyperlinks dependem de recálculo no Excel');
assert.ok(workbook.worksheets.getItem('Resumo').getRange('F2').formulas[0][0].startsWith('='), 'Saúde deve recalcular a partir dos gates e lacunas');
const pendingDecisions = config.open_items.filter(item => item.status !== 'fechado').length + config.gates.filter(gate => gate.decision === 'pendente' || gate.decision === 'revisar').length;
assert.equal(value('Resumo', 'H2'), pendingDecisions, 'Decisões pendentes devem incluir pendências abertas e gates pendentes');
const blockedGate = config.gates.some(gate => gate.status === 'Bloqueado');
const overdueGate = config.gates.some(gate => gate.decision !== 'aprovado' && gate.review_date < new Date().toISOString().slice(0, 10));
const reviewCount = config.gates.filter(gate => gate.decision === 'revisar').length;
const rejectionCount = config.gates.filter(gate => gate.decision === 'rejeitado').length;
assert.equal(value('Resumo', 'R2'), reviewCount, 'Gates para revisão devem ser contados separadamente');
assert.equal(value('Resumo', 'S2'), rejectionCount, 'Gates rejeitados devem ser contados separadamente');
const nextGateExists = config.gates.some(gate => gate.decision !== 'aprovado' && gate.review_date);
const expectedHealth = blockedGate || overdueGate || rejectionCount > 0 ? 'vermelha' : pendingDecisions > 0 ? 'amarela' : nextGateExists ? 'verde' : 'sem dados';
assert.equal(value('Resumo', 'F2'), expectedHealth, 'Saúde não reflete decisões e gates');

const operational = rows('Gantt Operacional');
for (const row of operational.slice(1).filter(row => row[0])) {
  for (const header of ['ID', 'Responsável', 'Status', 'Output']) {
    assert.ok(row[operational[0].indexOf(header)], `Gantt Operacional: ${header} ausente em ${row[0]}`);
  }
  assert.ok(row[operational[0].indexOf('Esforço')] !== null || row[operational[0].indexOf('Base esforço')], `Esforço sem lacuna/base em ${row[0]}`);
}

const referencedIds = new Set([...column('Portfólio', 'ID'), ...column('Gantt Operacional', 'ID')]);
const dependencies = rows('Dependências');
for (const row of dependencies.slice(1).filter(row => row[0])) {
  assert.ok(referencedIds.has(row[dependencies[0].indexOf('Origem')]), `Origem inválida em ${row[0]}`);
  assert.ok(referencedIds.has(row[dependencies[0].indexOf('Destino')]), `Destino inválido em ${row[0]}`);
}

const gates = rows('Gates PMBOK');
const canonicalGateIds = new Set(config.initiatives.flatMap(item => item.phases.flatMap(phase => config.domains.map(domain => phase.domains[domain]))));
for (const initiative of config.initiatives) for (const phase of initiative.phases) {
  const phaseRows = gates.slice(1).filter(row => row[gates[0].indexOf('Fase')] === phase.id && canonicalGateIds.has(row[0]));
  assert.deepEqual(phaseRows.map(row => row[gates[0].indexOf('Domínio')]), config.domains);
}

for (const [name, count] of [['Descoberta', config.evidence_log.length + config.assumptions.length + config.open_items.length], ['Ecossistema', config.ecosystem.length], ['Gantt Operacional', config.operational_backlog.length], ['Gantt Estratégico', config.initiatives.reduce((n, item) => n + item.phases.length, 0)], ['Cadência', config.cadence.length]]) {
  assert.equal(column(name, 'ID').length, count, `${name}: contagem de linhas`);
}

for (const sheet of workbook.worksheets.items.slice(1)) {
  assert.ok(sheet.tables.items.length > 0, `${sheet.name}: filtro ausente`);
}

const zip = await JSZip.loadAsync(await fs.readFile(input));
for (let i = 0; i < expectedSheets.length; i++) {
  const xml = await zip.file(`xl/worksheets/sheet${i + 1}.xml`).async('string');
  assert.match(xml, /<x:pane\b[^>]*ySplit="1"/, `${expectedSheets[i]}: cabeçalho não congelado`);
  assert.match(xml, /<x:tableParts\b/, `${expectedSheets[i]}: tabela sem autofiltro`);
  assert.doesNotMatch(xml, /<x:hyperlink\b/, `${expectedSheets[i]}: a biblioteca não suporta links nativos`);
  const tableXml = await zip.file(`xl/tables/table${i + 1}.xml`).async('string');
  assert.match(tableXml, /<x:autoFilter\b/, `${expectedSheets[i]}: controles de filtro ausentes`);
}
for (let i = 0; i < config.evidence_log.length; i++) {
  if (!config.evidence_log[i].url_or_path) continue;
  const source = config.evidence_log[i].url_or_path;
  const target = sourceTarget(source);
  const address = `L${i + 2}`;
  if (target) {
    assert.match(formula('Descoberta', address), /^=HYPERLINK\(/, 'Fonte válida deve ter fórmula de hyperlink');
    assert.ok(formula('Descoberta', address).includes(target), 'Hyperlink deve usar o alvo validado');
    assert.ok(formula('Descoberta', address).includes(source), 'Texto da fonte deve permanecer como rótulo do hyperlink');
  } else {
    assert.equal(value('Descoberta', address), source, 'Fonte inválida deve permanecer texto');
    assert.ok(!formula('Descoberta', address), 'Fonte inválida não deve ter hyperlink');
  }
}
if (config.initiatives.length) {
  assert.match(formula('Resumo', 'M6'), /^=HYPERLINK\("#'Portfólio'!A2"/, 'Resumo deve navegar ao portfólio');
  assert.match(formula('Portfólio', 'M2'), /^=HYPERLINK\("#'Gantt Estratégico'!A2"/, 'Portfólio deve navegar à fase');
}
function columnWidth(xml, column) {
  return Number(xml.match(new RegExp(`<x:col min="${column}" max="${column}" width="([^"]+)"`))?.[1]);
}
const summaryXml = await zip.file('xl/worksheets/sheet1.xml').async('string');
const operationalXml = await zip.file('xl/worksheets/sheet4.xml').async('string');
assert.match(summaryXml, /<x:c r="Q2"[^>]*t="n"><x:f>[\s\S]*?<x:v>\d+<\/x:v><\/x:c>/, 'Gates vencidos deve ser armazenado como número');
assert.ok(columnWidth(summaryXml, 2) >= 40, 'Resumo: objetivo fica truncado');
assert.ok(columnWidth(operationalXml, 3) >= 22, 'Gantt Operacional: fase fica truncada');
assert.ok(columnWidth(operationalXml, 4) >= 25, 'Gantt Operacional: atividade fica truncada');

console.log(`Inspeção aprovada: ${expectedSheets.length} abas, ${config.gates.length} gates, ${config.operational_backlog.length} atividades.`);
