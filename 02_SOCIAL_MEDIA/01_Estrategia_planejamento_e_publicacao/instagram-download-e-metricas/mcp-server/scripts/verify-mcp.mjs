import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';

const root = fileURLToPath(new URL('../', import.meta.url));
const output = path.join(root, 'verification-downloads');
const run = promisify(execFile);
const client = new Client({ name: 'installation-verification', version: '1.1.0' }, { capabilities: {} });
const transport = new StdioClientTransport({ command: process.execPath, args: [path.join(root, 'index.js')], stderr: 'pipe' });
transport.stderr?.on('data', data => process.stderr.write(data));
const report = { checked_at: new Date().toISOString(), downloads: [] };
try {
  await client.connect(transport);
  report.server = client.getServerVersion();
  const tools = await client.listTools();
  assert.ok(tools.tools.some(tool => tool.name === 'download'));
  const invalid = await client.callTool({ name: 'download', arguments: { url: 'https://example.com/p/test/', path: output } });
  assert.equal(invalid.isError, true);
  report.errors_reported_correctly = true;
  const urls = process.argv.slice(2);
  for (const url of urls.length ? urls : ['https://www.instagram.com/p/DHaq23Oy1iV/']) {
    const result = await client.callTool({ name: 'download', arguments: { url, path: output } }, undefined, { timeout: 180000 });
    assert.notEqual(result.isError, true, JSON.stringify(result));
    const data = JSON.parse(result.content.find(item => item.type === 'text').text);
    assert.equal(data.status, 'success');
    assert.ok(data.files.length);
    for (const file of data.files) {
      assert.equal((await fs.stat(file.path)).size, file.size_bytes);
      await run('ffmpeg', ['-v', 'error', '-xerror', '-i', file.path, '-f', 'null', '-'],
        { windowsHide: true, timeout: 60000, maxBuffer: 1024 * 1024 });
    }
    report.downloads.push({ url, ...data, full_decode_passed: true });
    console.log(JSON.stringify(report.downloads.at(-1)));
  }
  await fs.writeFile(path.join(root, 'verification-report.json'), JSON.stringify(report, null, 2));
  console.log('MCP verification passed');
} finally {
  await client.close();
}
