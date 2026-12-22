import { spawn } from 'node:child_process';
import path from 'node:path';
import fs from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { randomUUID } from 'node:crypto';
import { normalizeInstagramUrl } from './downloader.js';

const root = path.dirname(fileURLToPath(import.meta.url));
const count = value => Number.isSafeInteger(value) && value >= 0 ? value : null;

export function normalizeUsername(input) {
  let username = input;
  if (input.startsWith('https://')) {
    const url = new URL(input);
    if (!['instagram.com', 'www.instagram.com'].includes(url.hostname) || url.username || url.password || url.port || !/^\/[A-Za-z0-9_.]+\/?$/.test(url.pathname)) {
      throw new Error('Provide an Instagram username or HTTPS profile URL.');
    }
    username = url.pathname.replaceAll('/', '');
  }
  username = username.replace(/^@/, '');
  if (!/^[A-Za-z0-9_.]{1,30}$/.test(username) || ['p', 'reel', 'reels', 'stories', 'explore', 'accounts'].includes(username.toLowerCase())) {
    throw new Error('Invalid Instagram profile username.');
  }
  return username.toLowerCase();
}

export function normalizePostUrl(input) {
  const url = normalizeInstagramUrl(input);
  if (!/^\/(p|reel|reels|tv)\//.test(new URL(url).pathname)) throw new Error('Metrics support posts and Reels, not stories.');
  return url;
}

export function summarizeEngagement(posts, followers, followerSource = 'caller_supplied') {
  const denominator = count(followers);
  const seen = new Set();
  const rows = posts.filter(post => {
    const key = post.id || post.url;
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  }).map(post => {
    const likes = count(post.likes);
    const comments = count(post.comments);
    const publicInteractions = post.status !== 'error' && likes !== null && comments !== null ? likes + comments : null;
    return { ...post, likes, comments, public_interactions: publicInteractions,
      engagement_rate_followers_pct: publicInteractions !== null && denominator > 0 ? publicInteractions / denominator * 100 : null };
  });
  const valid = rows.filter(post => post.public_interactions !== null);
  const sum = key => valid.length ? valid.reduce((total, post) => total + post[key], 0) : null;
  const total = sum('public_interactions');
  return {
    followers: denominator, followers_source: denominator === null ? 'unavailable' : followerSource,
    formulas: {
      public_interactions: 'likes + comments',
      per_post_engagement_followers_pct: '(likes + comments) / followers_at_collection * 100',
      average_post_engagement_followers_pct: 'sum(public_interactions on complete posts) / (complete_post_count * followers_at_collection) * 100',
    },
    coverage: { requested_unique_posts: rows.length, complete_posts: valid.length,
      failed_posts: rows.filter(post => post.status === 'error').length,
      missing_counters_posts: rows.filter(post => post.status !== 'error' && post.public_interactions === null).length,
      excluded_from_aggregate: rows.length - valid.length },
    totals_complete_posts: { likes: sum('likes'), comments: sum('comments'), public_interactions: total },
    average_interactions_per_complete_post: valid.length ? total / valid.length : null,
    average_post_engagement_followers_pct: valid.length && denominator > 0 ? total / (valid.length * denominator) * 100 : null,
    posts: rows,
    limitations: [
      'Public interactions include likes and comments only. Saves, shares and reach are unavailable, not zero.',
      'Counters are cumulative snapshots at collection, not interactions received during a calendar period.',
      'Follower denominator is the collection-time count or an explicitly supplied count, not historical followers at publication.',
      'This is an interaction rate, not the percentage of unique people engaged. Hidden or failed counters are excluded from aggregates.',
    ],
  };
}

export async function runPublicMetrics(request, { signal } = {}) {
  const python = process.env.IG_METRICS_PYTHON || path.join(root, '.venv', process.platform === 'win32' ? 'Scripts/python.exe' : 'bin/python');
  return new Promise((resolve, reject) => {
    let stdout = '';
    let settled = false;
    const child = spawn(python, [path.join(root, 'scripts/public-metrics.py')], { windowsHide: true, stdio: ['pipe', 'pipe', 'pipe'] });
    const finish = (error, value) => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      process.removeListener('exit', onExit);
      signal?.removeEventListener('abort', abort);
      error ? reject(error) : resolve(value);
    };
    const abort = () => { child.kill(); finish(new Error('Metrics collection cancelled.')); };
    const onExit = () => child.kill();
    process.once('exit', onExit);
    const timer = setTimeout(() => { child.kill(); finish(new Error('Metrics collection timed out. Use fewer post URLs or an authorized session.')); }, 150000);
    if (signal?.aborted) abort();
    else signal?.addEventListener('abort', abort, { once: true });
    child.on('error', () => finish(new Error('Metrics Python runtime unavailable. Install requirements-metrics.txt in .venv or configure IG_METRICS_PYTHON.')));
    child.stdin.on('error', () => {});
    child.stderr.on('data', () => {}); // May contain authenticated URLs; never forward library diagnostics.
    child.stdout.on('data', data => {
      stdout += data.toString();
      if (stdout.length > 2 * 1024 * 1024) { child.kill(); finish(new Error('Metrics response exceeded the output limit.')); }
    });
    child.on('close', code => {
      try {
        const data = JSON.parse(stdout);
        if (code !== 0 || data.error) return finish(new Error(data.error || 'Instagram metrics collection failed.'));
        finish(null, data);
      } catch { finish(new Error('Instagram returned no valid metrics JSON.')); }
    });
    child.stdin.end(JSON.stringify(request));
  });
}

export async function exportReport(report, directory) {
  if (!directory) return report;
  if (!path.isAbsolute(directory)) throw new Error('Export directory must be an absolute path.');
  await fs.mkdir(directory, { recursive: true });
  const stem = `instagram-metrics-${new Date().toISOString().replace(/[:.]/g, '-')}-${randomUUID().slice(0, 8)}`;
  const jsonPath = path.join(directory, stem + '.json');
  const csvPath = path.join(directory, stem + '.csv');
  const fields = ['id', 'url', 'username', 'published_at', 'media_type', 'status', 'likes', 'comments', 'public_interactions', 'engagement_rate_followers_pct', 'views', 'views_field', 'views_status', 'views_scope', 'views_source', 'views_observed_at', 'views_is_approximate', 'plays', 'plays_field', 'source'];
  const escape = value => `"${String(value ?? '').replaceAll('"', '""')}"`;
  const csv = [fields.join(','), ...(report.posts || []).map(post => fields.map(key => escape(post[key])).join(','))].join('\r\n');
  const files = { json: jsonPath, csv: csvPath };
  await fs.writeFile(jsonPath, JSON.stringify({ ...report, files }, null, 2), { flag: 'wx' });
  await fs.writeFile(csvPath, '\uFEFF' + csv, { flag: 'wx' });
  return { ...report, files };
}

export async function getPostMetrics(args, { collect = runPublicMetrics, signal } = {}) {
  if (!Array.isArray(args.urls) || !args.urls.length || args.urls.length > 10) throw new Error('Provide 1 to 10 post URLs.');
  if (args.followers !== undefined && (count(args.followers) === null || args.followers === 0)) throw new Error('Followers must be a positive integer.');
  if (args.export_path && !path.isAbsolute(args.export_path)) throw new Error('Export directory must be an absolute path.');
  const urls = [...new Set(args.urls.map(normalizePostUrl))];
  const data = await collect({ action: 'posts', urls }, { signal });
  return exportReport({ observed_at: data.observed_at, scope: 'explicit_post_urls',
    ...summarizeEngagement(data.posts, args.followers) }, args.export_path);
}

export async function getProfileMetrics(args, { collect = runPublicMetrics, signal } = {}) {
  const username = normalizeUsername(args.profile);
  const sampleSize = args.sample_size ?? 0;
  if (!Number.isInteger(sampleSize) || sampleSize < 0 || sampleSize > 25) throw new Error('sample_size must be between 0 and 25.');
  if (args.export_path && !path.isAbsolute(args.export_path)) throw new Error('Export directory must be an absolute path.');
  const data = await collect({ action: 'profile', username, sample_size: sampleSize }, { signal });
  return exportReport({ observed_at: data.observed_at, profile: data.profile,
    scope: { type: sampleSize ? 'recent_posts_sample' : 'profile_only', sample_size_requested: sampleSize,
      full_history: false, note: 'A bounded sample returned by Instagram; pinned posts may affect ordering. Not a complete period or account audit.' },
    ...summarizeEngagement(data.posts, data.profile.followers, 'profile_at_collection') }, args.export_path);
}

export async function getReelViews(args, { collect = runPublicMetrics, signal } = {}) {
  const username = normalizeUsername(args.profile);
  const sampleSize = args.sample_size ?? 12;
  if (!Number.isInteger(sampleSize) || sampleSize < 1 || sampleSize > 12) throw new Error('sample_size must be between 1 and 12.');
  if (args.export_path && !path.isAbsolute(args.export_path)) throw new Error('Export directory must be an absolute path.');
  const data = await collect({ action: 'reel_views', username, sample_size: sampleSize }, { signal });
  const report = { observed_at: data.observed_at, profile: data.profile, scope: data.scope,
    ...summarizeEngagement(data.posts, data.profile.followers, 'public_profile_at_collection') };
  report.coverage.views_available = report.posts.filter(post => count(post.views) !== null).length;
  report.coverage.views_unavailable = report.posts.length - report.coverage.views_available;
  report.limitations.push('Views come from play_count in the requested public profile Reels grid. They are public counters, not private Insights or unique viewers.',
    'Only the initial grid (up to 12 Reels) is read. Public HTML and the logged-in interface can return different counters; the source and collection time are preserved.');
  return exportReport(report, args.export_path);
}
