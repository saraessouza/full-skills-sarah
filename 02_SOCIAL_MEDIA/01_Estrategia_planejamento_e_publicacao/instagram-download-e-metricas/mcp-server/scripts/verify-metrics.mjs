import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';

const root = fileURLToPath(new URL('../', import.meta.url));
const client = new Client({ name: 'metrics-verification', version: '1.2.0' }, { capabilities: {} });
const transport = new StdioClientTransport({ command: process.execPath, args: [path.join(root, 'index.js')], stderr: 'pipe' });
transport.stderr?.on('data', () => {});
const report = { verified_at: new Date().toISOString() };
function data(result) {
  assert.notEqual(result.isError, true, JSON.stringify(result));
  return JSON.parse(result.content.find(item => item.type === 'text').text);
}
try {
  await client.connect(transport);
  report.server = client.getServerVersion();
  const catalog = await client.listTools();
  report.tools = catalog.tools.map(tool => tool.name);
  for (const name of ['download', 'get_post_metrics', 'get_profile_metrics', 'get_reel_views']) assert.ok(report.tools.includes(name));
  const invalid = await client.callTool({ name: 'get_post_metrics', arguments: { urls: ['https://example.com/p/abc/'] } });
  assert.equal(invalid.isError, true);
  report.input_validation_passed = true;
  if (process.argv.includes('--live')) {
    report.profile = data(await client.callTool({ name: 'get_profile_metrics', arguments: { profile: 'holanda_paes', sample_size: 3 } }, undefined, { timeout: 170000 }));
    assert.ok(report.profile.followers > 0);
    assert.equal(report.profile.coverage.complete_posts, 3);
    const exportIndex = process.argv.indexOf('--export');
    const destination = exportIndex >= 0 ? process.argv[exportIndex + 1] : undefined;
    report.posts = data(await client.callTool({ name: 'get_post_metrics', arguments: {
      urls: ['https://www.instagram.com/reel/DgXkjF9vyg0/', 'https://www.instagram.com/p/DgMsZ0Yl7Dj/', 'https://www.instagram.com/p/DgKx8EsiHTE/'],
      followers: report.profile.followers, ...(destination ? { export_path: path.resolve(destination) } : {}),
    } }, undefined, { timeout: 170000 }));
    assert.equal(report.posts.coverage.complete_posts, 3);
    assert.deepEqual(new Set(report.posts.posts.map(post => post.media_type)), new Set(['VIDEO', 'IMAGE', 'CAROUSEL']));
    assert.ok(report.posts.posts.every(post => post.username === 'holanda_paes'));
    for (const post of report.posts.posts) assert.equal(post.public_interactions, post.likes + post.comments);
    assert.equal(report.posts.average_post_engagement_followers_pct,
      report.posts.totals_complete_posts.public_interactions / (3 * report.profile.followers) * 100);
    if (destination) for (const file of Object.values(report.posts.files)) assert.ok((await fs.stat(file)).size > 0);
  }
  await fs.writeFile(path.join(root, 'metrics-verification-report.json'), JSON.stringify(report, null, 2));
  console.log(JSON.stringify({ status: 'passed', tools: report.tools, profile_followers: report.profile?.followers,
    coverage: report.posts?.coverage, files: report.posts?.files }));
} finally { await client.close(); }
