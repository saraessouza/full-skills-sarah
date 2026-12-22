import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { summarizeEngagement, normalizeUsername, normalizePostUrl, getPostMetrics, getProfileMetrics, getReelViews } from '../metrics.js';

test('engagement excludes hidden counters and failures, retains true zero and deduplicates carousel/media IDs', () => {
  const report = summarizeEngagement([
    { id: 'carousel', likes: 20, comments: 5 },
    { id: 'carousel', likes: 20, comments: 5 },
    { id: 'zero', likes: 0, comments: 0 },
    { id: 'hidden', likes: null, comments: 4 },
    { id: 'failed', status: 'error', likes: 10, comments: 4 },
  ], 1000);
  assert.deepEqual(report.coverage, { requested_unique_posts: 4, complete_posts: 2, failed_posts: 1, missing_counters_posts: 1, excluded_from_aggregate: 2 });
  assert.equal(report.totals_complete_posts.public_interactions, 25);
  assert.equal(report.average_post_engagement_followers_pct, 1.25);
  assert.equal(report.posts[0].engagement_rate_followers_pct, 2.5);
  assert.equal(report.posts[1].engagement_rate_followers_pct, 0);
  assert.equal(report.posts[2].public_interactions, null);
});

test('missing, negative or zero follower denominators never fabricate rates', () => {
  for (const followers of [undefined, null, -1, 0, '1000']) {
    assert.equal(summarizeEngagement([{ id: '1', likes: 5, comments: 0 }], followers).average_post_engagement_followers_pct, null);
  }
  const missing = summarizeEngagement([{ id: '1', likes: null, comments: 0 }], 1000);
  assert.equal(missing.totals_complete_posts.public_interactions, null);
  assert.equal(missing.average_interactions_per_complete_post, null);
});

test('unrelated URLs, malformed profiles and stories fail before a network request', async () => {
  assert.equal(normalizeUsername('https://www.instagram.com/Holanda_paes/'), 'holanda_paes');
  assert.equal(normalizeUsername('@holanda_paes'), 'holanda_paes');
  for (const profile of ['https://instagram.com.evil.test/user/', 'https://instagram.com/accounts/', 'https://instagram.com/user/extra/', 'a&fields=token']) {
    assert.throws(() => normalizeUsername(profile));
  }
  assert.throws(() => normalizePostUrl('https://www.instagram.com/stories/user/123/'));
  const collect = () => assert.fail('network must not run');
  await assert.rejects(getPostMetrics({ urls: ['https://example.com/p/a/'] }, { collect }));
  await assert.rejects(getPostMetrics({ urls: [] }, { collect }));
  await assert.rejects(getProfileMetrics({ profile: 'holanda_paes', sample_size: 26 }, { collect }));
  await assert.rejects(getPostMetrics({ urls: ['https://www.instagram.com/p/abc/'], export_path: 'relative' }, { collect }));
});

test('canonical URLs are deduplicated and exports preserve earlier files, Unicode paths and missing values', async t => {
  const dir = await fs.mkdtemp(path.join(os.tmpdir(), 'métricas-pães-'));
  t.after(() => fs.rm(dir, { recursive: true, force: true }));
  const collect = async request => {
    assert.equal(request.urls.length, 1);
    return { observed_at: '2026-11-30T00:00:00Z', posts: [{ url: request.urls[0], id: '1', status: 'success', likes: null, comments: 0 }] };
  };
  const args = { urls: ['https://www.instagram.com/p/abc/?utm_source=test', 'https://instagram.com/p/abc/'], followers: 1000, export_path: dir };
  const first = await getPostMetrics(args, { collect });
  const original = await fs.readFile(first.files.json, 'utf8');
  const second = await getPostMetrics(args, { collect });
  assert.notEqual(first.files.json, second.files.json);
  assert.equal(await fs.readFile(first.files.json, 'utf8'), original);
  const saved = JSON.parse(original);
  assert.equal(saved.posts[0].likes, null);
  assert.equal(saved.posts[0].comments, 0);
  assert.match(await fs.readFile(first.files.csv, 'utf8'), /"success","","0","",""/);
});

test('profile sample identifies its current follower denominator and incomplete scope', async () => {
  const result = await getProfileMetrics({ profile: '@holanda_paes', sample_size: 2 }, {
    collect: async request => {
      assert.deepEqual(request, { action: 'profile', username: 'holanda_paes', sample_size: 2 });
      return { profile: { followers: 2000 }, posts: [{ id: '1', likes: 10, comments: 0 }, { id: '2', likes: 30, comments: 0 }] };
    },
  });
  assert.equal(result.average_post_engagement_followers_pct, 1);
  assert.equal(result.followers_source, 'profile_at_collection');
  assert.equal(result.scope.full_history, false);
});

test('public Reel sample counts views even when likes are hidden and requires no Insights credentials', async () => {
  const report = await getReelViews({ profile: '@example', sample_size: 1 }, { collect: async request => {
    assert.deepEqual(request, { action: 'reel_views', username: 'example', sample_size: 1 });
    return { profile: { followers: 1000 }, scope: { full_history: false }, posts: [
      { id: '1', views: 1642, likes: null, comments: 0, views_scope: 'public_reels_grid' },
    ] };
  } });
  assert.equal(report.coverage.views_available, 1);
  assert.equal(report.coverage.complete_posts, 0);
  assert.equal(report.posts[0].views, 1642);
  await assert.rejects(getReelViews({ profile: 'example', sample_size: 13 }), /1 and 12/);
});
