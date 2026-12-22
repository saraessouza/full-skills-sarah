import assert from 'node:assert/strict';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';

const root = fileURLToPath(new URL('../', import.meta.url));
const client = new Client({ name: 'claude-package-verification', version: '1.0.0' }, { capabilities: {} });
const transport = new StdioClientTransport({ command: process.execPath, args: [path.join(root, 'launch-portable.mjs')], stderr: 'pipe' });
transport.stderr?.on('data', () => {});
try {
  await client.connect(transport);
  const catalog = await client.listTools();
  const expected = ['download', 'get_post_metrics', 'get_profile_metrics', 'get_reel_views'];
  assert.deepEqual(catalog.tools.map(tool => tool.name).sort(), expected.sort());
  const invalid = await client.callTool({ name: 'download', arguments: { url: 'https://example.com/p/test/', path: root } });
  assert.equal(invalid.isError, true);
  process.stdout.write(JSON.stringify({ status: 'passed', launcher: 'launch-portable.mjs', server: client.getServerVersion(), tools: catalog.tools.map(tool => tool.name), invalid_url_rejected: true }) + '\n');
} finally { await client.close(); }
