import fs from 'node:fs/promises';
import { constants } from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { randomUUID } from 'node:crypto';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';

const runFile = promisify(execFile);

function executable(name, override) {
  if (override) return override;
  const suffix = process.platform === 'win32' ? '.exe' : '';
  if (name === 'yt-dlp') return path.join(os.homedir(), '.local', 'bin', name + suffix);
  if (process.platform === 'win32') {
    return path.join(process.env.LOCALAPPDATA || path.join(os.homedir(), 'AppData', 'Local'),
      'Microsoft', 'WinGet', 'Links', name + suffix);
  }
  return name;
}

export function normalizeInstagramUrl(input) {
  const url = new URL(input);
  if (url.protocol !== 'https:' || url.username || url.password || url.port ||
      !['instagram.com', 'www.instagram.com', 'm.instagram.com'].includes(url.hostname) ||
      !/^\/(?:p|reel|reels|tv|stories)\/[^/]+/.test(url.pathname)) {
    throw new Error('Provide an HTTPS Instagram post, Reel or story URL.');
  }
  url.hostname = 'www.instagram.com';
  url.search = '';
  url.hash = '';
  return url.href;
}

function processError(error) {
  if (error.code === 'ENOENT' && error.syscall?.startsWith('spawn')) {
    return new Error(`Required executable not found: ${error.path}`);
  }
  if (error.killed) return new Error('Instagram download or video validation timed out.');
  const detail = String(error.stderr || error.message).trim().slice(-1800);
  return new Error(`Instagram download failed: ${detail}`);
}

export async function downloadInstagram(input, directory, { run = runFile } = {}) {
  const url = normalizeInstagramUrl(input);
  if (!path.isAbsolute(directory)) throw new Error('Destination directory must be an absolute path.');
  const destination = path.resolve(directory);
  await fs.mkdir(destination, { recursive: true });
  // A unique directory keeps failed attempts separate from older successful files.
  const staging = await fs.mkdtemp(path.join(destination, '.ig-download-'));
  try {
    const ytDlp = executable('yt-dlp', process.env.IG_DOWNLOADER_YTDLP);
    const ffprobe = executable('ffprobe', process.env.IG_DOWNLOADER_FFPROBE);
    const ffmpeg = executable('ffmpeg', process.env.IG_DOWNLOADER_FFMPEG);
    const { stdout } = await run(ytDlp, [
      '--ignore-config', '--no-playlist', '--no-progress', '--no-simulate',
      '--socket-timeout', '20', '--retries', '1', '--fragment-retries', '1',
      '--ffmpeg-location', ffmpeg, '--merge-output-format', 'mp4',
      '--output', path.join(staging, '%(id)s.%(ext)s'),
      '--print', 'after_move:filepath', '--', url,
    ], { windowsHide: true, timeout: 150000, maxBuffer: 2 * 1024 * 1024 });

    const filenames = [...new Set(stdout.split(/\r?\n/).map(value => value.trim()).filter(Boolean))];
    if (!filenames.length) throw new Error('Downloader returned no saved video files.');
    const verified = [];
    for (const filename of filenames) {
      const source = path.resolve(filename);
      if (path.dirname(source) !== staging) throw new Error('Downloader returned an unexpected file path.');
      const stat = await fs.stat(source);
      if (!stat.isFile() || stat.size === 0) throw new Error('Downloaded video is empty or missing.');
      const probe = await run(ffprobe, [
        '-v', 'error', '-show_streams', '-show_format', '-of', 'json', source,
      ], { windowsHide: true, timeout: 15000, maxBuffer: 1024 * 1024 });
      const metadata = JSON.parse(probe.stdout);
      const video = metadata.streams?.find(stream => stream.codec_type === 'video');
      const duration = Number(metadata.format?.duration);
      if (!video?.width || !video.height || !(duration > 0)) {
        throw new Error('Downloaded file is not a valid playable video.');
      }
      verified.push({ source, size_bytes: stat.size, duration_seconds: duration,
        width: video.width, height: video.height,
        has_audio: metadata.streams.some(stream => stream.codec_type === 'audio') });
    }

    const files = [];
    for (const { source, ...metadata } of verified) {
      let target = path.join(destination, path.basename(source));
      try {
        await fs.copyFile(source, target, constants.COPYFILE_EXCL);
      } catch (error) {
        if (error.code !== 'EEXIST') throw error;
        const parsed = path.parse(target);
        target = path.join(destination, `${parsed.name}-${randomUUID()}${parsed.ext}`);
        await fs.copyFile(source, target, constants.COPYFILE_EXCL);
      }
      files.push({ path: target, ...metadata });
    }
    return files;
  } catch (error) {
    throw processError(error);
  } finally {
    await fs.rm(staging, { recursive: true, force: true });
  }
}
