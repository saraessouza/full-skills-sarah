import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, writeFileSync, existsSync, symlinkSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import test from 'node:test';

const skillRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const builder = path.join(skillRoot, 'scripts/build_front_workbook.mjs');
const inspector = path.join(skillRoot, 'tests/inspect_workbook.mjs');
const validInput = path.join(skillRoot, 'examples/front-config.valid.json');
const node = process.execPath;

function run(script, args) {
  return spawnSync(node, [script, ...args], { encoding: 'utf8' });
}
function saveConfig(dir, output, config = JSON.parse(readFileSync(validInput, 'utf8'))) {
  config.front.approved_destination.workbook = output;
  const input = path.join(dir, 'front-config.json');
  writeFileSync(input, JSON.stringify(config));
  return input;
}

test('exports the contracted nine-sheet workbook from valid config', () => {
  const dir = mkdtempSync(path.join(tmpdir(), 'front-workbook-'));
  const output = path.join(dir, 'frente-exemplo-planejamento.xlsx');
  const input = saveConfig(dir, output);
  const built = run(builder, ['--input', input, '--output', output]);
  assert.equal(built.status, 0, built.stderr || built.stdout);
  assert.ok(existsSync(output));
  const inspected = run(inspector, ['--input', output, '--config', input]);
  assert.equal(inspected.status, 0, inspected.stderr || inspected.stdout);
});

test('rejects invalid finish config before creating a workbook', () => {
  const dir = mkdtempSync(path.join(tmpdir(), 'front-workbook-invalid-'));
  const config = JSON.parse(readFileSync(validInput, 'utf8'));
  config.wizard.confirmed_steps = [1, 2];
  const input = path.join(dir, 'invalid.json');
  const output = path.join(dir, 'invalid.xlsx');
  writeFileSync(input, JSON.stringify(config));
  const built = run(builder, ['--input', input, '--output', output]);
  assert.notEqual(built.status, 0);
  assert.equal(existsSync(output), false);
});

test('retains numeric, zero, textual and unknown metric targets with units and references', () => {
  const dir = mkdtempSync(path.join(tmpdir(), 'front-workbook-metrics-'));
  const output = path.join(dir, 'metrics.xlsx');
  const config = JSON.parse(readFileSync(validInput, 'utf8'));
  config.initiatives[0].metrics.push(
    { name: 'Ciclo exclusivo 73', target: 37.625, unit: 'horas por ciclo 73', evidence_ids: ['EVD-001'], gap_ids: ['OPEN-003'] },
    { name: 'Falhas exclusivas 82', target: 0, unit: 'falhas por lote 82', evidence_ids: ['EVD-001'], gap_ids: [] },
    { name: '=Nome como texto 91', target: '=meta textual 91', unit: 'unidade 91', evidence_ids: [], gap_ids: ['OPEN-003'] },
    { name: 'Nome\r\nmultilinha 92', target: 'Meta\rcom\nquebras 92', unit: 'unidades\r\npor lote 92', evidence_ids: ['EVD-001'], gap_ids: ['OPEN-003'] },
  );
  const input = saveConfig(dir, output, config);
  const built = run(builder, ['--input', input, '--output', output]);
  assert.equal(built.status, 0, built.stderr || built.stdout);
  const inspected = run(inspector, ['--input', output, '--config', input]);
  assert.equal(inspected.status, 0, inspected.stderr || inspected.stdout);
});

test('does not overwrite an existing workbook without --overwrite', () => {
  const dir = mkdtempSync(path.join(tmpdir(), 'front-workbook-existing-'));
  const output = path.join(dir, 'existing.xlsx');
  writeFileSync(output, 'keep this file');
  const input = saveConfig(dir, output);
  const built = run(builder, ['--input', input, '--output', output]);
  assert.notEqual(built.status, 0);
  assert.equal(readFileSync(output, 'utf8'), 'keep this file');
});

test('overwrites an approved regular workbook only with --overwrite', () => {
  const dir = mkdtempSync(path.join(tmpdir(), 'front-workbook-approved-overwrite-'));
  const output = path.join(dir, 'approved.xlsx');
  const input = saveConfig(dir, output);
  writeFileSync(output, 'old workbook');
  const built = run(builder, ['--input', input, '--output', output, '--overwrite']);
  assert.equal(built.status, 0, built.stderr || built.stdout);
  const inspected = run(inspector, ['--input', output, '--config', input]);
  assert.equal(inspected.status, 0, inspected.stderr || inspected.stdout);
});

test('normalizes an approved relative workbook path before comparison', () => {
  const dir = mkdtempSync(path.join(tmpdir(), 'front-workbook-normalized-'));
  const output = path.join(dir, 'approved.xlsx');
  const config = JSON.parse(readFileSync(validInput, 'utf8'));
  const input = saveConfig(dir, 'approved.xlsx', config);
  const built = run(builder, ['--input', input, '--output', `${dir}/missing/../approved.xlsx`]);
  assert.equal(built.status, 0, built.stderr || built.stdout);
  assert.ok(existsSync(output));
});

test('rejects output different from the approved workbook before creating directories', () => {
  const dir = mkdtempSync(path.join(tmpdir(), 'front-workbook-divergent-'));
  const approved = path.join(dir, 'approved', 'front.xlsx');
  const divergent = path.join(dir, 'divergent', 'front.xlsx');
  const input = saveConfig(dir, approved);
  const built = run(builder, ['--input', input, '--output', divergent]);
  assert.notEqual(built.status, 0);
  assert.match(built.stderr, /approved_destination\.workbook/);
  assert.equal(existsSync(divergent), false);
  assert.equal(existsSync(path.dirname(divergent)), false);
  assert.equal(existsSync(approved), false);
});

test('rejects a symlink final output even with --overwrite', () => {
  const dir = mkdtempSync(path.join(tmpdir(), 'front-workbook-symlink-'));
  const target = path.join(dir, 'target.xlsx');
  const output = path.join(dir, 'approved.xlsx');
  writeFileSync(target, 'keep this file');
  symlinkSync(target, output);
  const input = saveConfig(dir, output);
  const built = run(builder, ['--input', input, '--output', output, '--overwrite']);
  assert.notEqual(built.status, 0);
  assert.equal(readFileSync(target, 'utf8'), 'keep this file');
});

test('links an existing local evidence path through an artifact-tool formula', () => {
  const dir = mkdtempSync(path.join(tmpdir(), 'front-workbook-evidence-'));
  const config = JSON.parse(readFileSync(validInput, 'utf8'));
  config.evidence_log[0].url_or_path = validInput;
  const output = path.join(dir, 'with-evidence-path.xlsx');
  const input = saveConfig(dir, output, config);
  const built = run(builder, ['--input', input, '--output', output]);
  assert.equal(built.status, 0, built.stderr || built.stdout);
  const inspected = run(inspector, ['--input', output, '--config', input]);
  assert.equal(inspected.status, 0, inspected.stderr || inspected.stdout);
});

test('links a valid HTTPS evidence URL through an artifact-tool formula', () => {
  const dir = mkdtempSync(path.join(tmpdir(), 'front-workbook-url-'));
  const config = JSON.parse(readFileSync(validInput, 'utf8'));
  config.evidence_log[0].url_or_path = 'https://example.com/fonte?secao=1';
  const output = path.join(dir, 'with-evidence-url.xlsx');
  const input = saveConfig(dir, output, config);
  const built = run(builder, ['--input', input, '--output', output]);
  assert.equal(built.status, 0, built.stderr || built.stdout);
  const inspected = run(inspector, ['--input', output, '--config', input]);
  assert.equal(inspected.status, 0, inspected.stderr || inspected.stdout);
});

test('keeps malformed URLs and missing local paths as unlinked text', () => {
  for (const source of ['https://', 'arquivo-que-nao-existe.pdf']) {
    const dir = mkdtempSync(path.join(tmpdir(), 'front-workbook-invalid-source-'));
    const config = JSON.parse(readFileSync(validInput, 'utf8'));
    config.evidence_log[0].url_or_path = source;
    const output = path.join(dir, 'invalid-source.xlsx');
    const input = saveConfig(dir, output, config);
    const built = run(builder, ['--input', input, '--output', output]);
    assert.equal(built.status, 0, built.stderr || built.stdout);
    const inspected = run(inspector, ['--input', output, '--config', input]);
    assert.equal(inspected.status, 0, inspected.stderr || inspected.stdout);
  }
});

test('uses artifact tool alone to author XLSX', () => {
  const source = readFileSync(builder, 'utf8');
  assert.match(source, /SpreadsheetFile\.exportXlsx\(workbook\)/);
  assert.doesNotMatch(source, /require\(['"]jszip['"]\)|addNativeHyperlinks|<x:hyperlink/);
});

test('keeps an empty dependencies tab filterable', () => {
  const dir = mkdtempSync(path.join(tmpdir(), 'front-workbook-no-dependencies-'));
  const config = JSON.parse(readFileSync(validInput, 'utf8'));
  config.dependencies = [];
  config.ecosystem[1].dependency_ids = [];
  config.evidence_log[0].related_ids = ['INI-A'];
  const output = path.join(dir, 'without-dependencies.xlsx');
  const input = saveConfig(dir, output, config);
  const built = run(builder, ['--input', input, '--output', output]);
  assert.equal(built.status, 0, built.stderr || built.stdout);
  const inspected = run(inspector, ['--input', output, '--config', input]);
  assert.equal(inspected.status, 0, inspected.stderr || inspected.stdout);
});

test('counts only open items and pending gates, and derives health from them', () => {
  const dir = mkdtempSync(path.join(tmpdir(), 'front-workbook-decisions-'));
  const config = JSON.parse(readFileSync(validInput, 'utf8'));
  config.open_items[0].status = 'fechado';
  for (const gate of config.gates) {
    gate.status = 'Bloqueado';
    gate.review_date = '2099-01-01';
  }
  config.gates[0].decision = 'revisar';
  config.gates[0].status = 'Pronto para gate';
  config.gates[0].evidence_ids = ['EVD-001'];
  config.gates[0].gap_ids = [];
  const output = path.join(dir, 'decisions.xlsx');
  const input = saveConfig(dir, output, config);
  const built = run(builder, ['--input', input, '--output', output]);
  assert.equal(built.status, 0, built.stderr || built.stdout);
  const inspected = run(inspector, ['--input', output, '--config', input]);
  assert.equal(inspected.status, 0, inspected.stderr || inspected.stdout);
});

test('preserves an additional validator-accepted gate without deduplicating its domain', () => {
  const dir = mkdtempSync(path.join(tmpdir(), 'front-workbook-extra-gate-'));
  const config = JSON.parse(readFileSync(validInput, 'utf8'));
  config.gates.push({ ...config.gates[0], id: 'GATE-A-EST-GOV-EXTRA', question: 'Revisão adicional de governança?', decision: 'revisar' });
  const output = path.join(dir, 'extra-gate.xlsx');
  const input = saveConfig(dir, output, config);
  const built = run(builder, ['--input', input, '--output', output]);
  assert.equal(built.status, 0, built.stderr || built.stdout);
  const inspected = run(inspector, ['--input', output, '--config', input]);
  assert.equal(inspected.status, 0, inspected.stderr || inspected.stdout);
});

function approvedExcept(decision) {
  const config = JSON.parse(readFileSync(validInput, 'utf8'));
  for (const item of config.open_items) item.status = 'fechado';
  for (const gate of config.gates) {
    gate.decision = 'aprovado';
    gate.status = 'Avançado';
    gate.decision_record = 'Aprovação registrada';
    gate.evidence_ids = ['EVD-001'];
    gate.review_date = '2099-01-01';
  }
  config.gates[0].decision = decision;
  config.gates[0].status = decision === 'rejeitado' ? 'Bloqueado' : 'Pronto para gate';
  config.gates[0].decision_record = null;
  return config;
}

for (const [decision, health] of [['rejeitado', 'vermelha'], ['revisar', 'amarela']]) {
  test(`isolated ${decision} gate sets health to ${health}`, () => {
    const dir = mkdtempSync(path.join(tmpdir(), `front-workbook-${decision}-`));
    const output = path.join(dir, 'decision.xlsx');
    const input = saveConfig(dir, output, approvedExcept(decision));
    const built = run(builder, ['--input', input, '--output', output]);
    assert.equal(built.status, 0, built.stderr || built.stdout);
    const inspected = run(inspector, ['--input', output, '--config', input]);
    assert.equal(inspected.status, 0, inspected.stderr || inspected.stdout);
  });
}
