import { FastMCP, UserError } from 'fastmcp';
import { z } from 'zod';
import { downloadInstagram } from './downloader.js';
import { getPostMetrics, getProfileMetrics, getReelViews } from './metrics.js';

const server = new FastMCP({ name: 'ig-downloader', version: '2.0.0' });

server.addTool({
  name: 'download',
  description: 'Download Instagram videos with yt-dlp. Returns verified local file paths, sizes and durations. Private or restricted posts may require authentication.',
  parameters: z.object({
    url: z.string().url().describe('Instagram post, Reel or story URL'),
    path: z.string().min(1).describe('Absolute local destination directory; created if missing'),
  }),
  execute: async ({ url, path }, { log }) => {
    try {
      const files = await downloadInstagram(url, path);
      log.info('Instagram download verified', { count: files.length });
      return JSON.stringify({ status: 'success', files });
    } catch (error) {
      log.error('Instagram download failed', { message: error.message });
      throw new UserError(error.message);
    }
  },
});

const exportPath = z.string().min(1).optional().describe('Optional absolute local directory for JSON and CSV exports. New filenames preserve existing reports.');

server.addTool({
  name: 'get_post_metrics',
  description: 'Extract public likes, comments and available video views from 1–10 Instagram post/Reel URLs. Use when calculating engagement or auditing publications. Reel views automatically fall back to play_count in the owner public profile initial Reels grid (up to 12). Returns source, collection time and null when unavailable. No Insights or account ownership required. Saves, shares and reach are unavailable.',
  parameters: z.object({
    urls: z.array(z.string().url()).min(1).max(10).describe('Instagram post or Reel URLs; deduplicated before collection. Stories are unsupported.'),
    followers: z.number().int().positive().optional().describe('Explicit follower count for (likes + comments) / followers * 100. If omitted, rates remain null.'),
    export_path: exportPath,
  }),
  execute: async (args, context) => {
    try { return JSON.stringify(await getPostMetrics(args, { signal: context.signal })); }
    catch (error) { throw new UserError(error.message); }
  },
});

server.addTool({
  name: 'get_profile_metrics',
  description: 'Read Instagram public follower/following/post counts and optionally sample up to 25 recent posts with likes, comments and engagement by current followers. Use when evaluating a profile or a bounded engagement sample. Public profile access may require an authorized Instaloader session; blocked access returns an error. The sample is not full-history or period Insights.',
  parameters: z.object({
    profile: z.string().min(1).describe('Instagram username, @username, or HTTPS profile URL.'),
    sample_size: z.number().int().min(0).max(25).default(0).describe('Number of recent posts to sample for engagement; 0 reads profile counts only. Pinned posts may affect order.'),
    export_path: exportPath,
  }),
  execute: async (args, context) => {
    try { return JSON.stringify(await getProfileMetrics(args, { signal: context.signal })); }
    catch (error) { throw new UserError(error.message); }
  },
});

server.addTool({
  name: 'get_reel_views',
  description: 'Read public Reel views, likes and comments from a public Instagram profile initial Reels grid, up to 12 posts. No Insights, Graph token or account ownership required. Use when auditing public accounts or competitors. Returns play_count as the public grid views counter, explicit source, coverage, current followers and engagement. This is a bounded sample, not full-history. Missing counters remain null.',
  parameters: z.object({
    profile: z.string().min(1).describe('Public Instagram username, @username or HTTPS profile URL; no account ownership required.'),
    sample_size: z.number().int().min(1).max(12).default(12).describe('Sample from the initial public Reels grid, 1–12; pinned Reels can affect ordering.'),
    export_path: exportPath,
  }),
  execute: async args => {
    try { return JSON.stringify(await getReelViews(args)); }
    catch (error) { throw new UserError(error.message); }
  },
});

await server.start({ transportType: 'stdio' });
