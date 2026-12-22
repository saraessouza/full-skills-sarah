import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { spawnSync } from 'node:child_process';

const root = path.dirname(fileURLToPath(import.meta.url));
const windows = process.platform === 'win32';
const suffix = windows ? '.exe' : '';
const venvBin = path.join(root, '.venv', windows ? 'Scripts' : 'bin');

function findExecutable(name) {
  const found = spawnSync(windows ? 'where.exe' : 'which', [name + suffix], {
    windowsHide: true, encoding: 'utf8', timeout: 5000,
  });
  const paths = String(found.stdout || '').split(/\r?\n/).map(line => line.trim()).filter(Boolean);
  const match = paths.find(candidate => fs.existsSync(candidate));
  if (match) return match;
  if (windows) {
    const candidate = path.join(process.env.LOCALAPPDATA || path.join(os.homedir(), 'AppData', 'Local'),
      'Microsoft', 'WinGet', 'Links', name + suffix);
    if (fs.existsSync(candidate)) return candidate;
  }
  return null;
}

process.env.IG_METRICS_PYTHON ||= path.join(venvBin, windows ? 'python.exe' : 'python');
process.env.IG_DOWNLOADER_YTDLP ||= path.join(venvBin, 'yt-dlp' + suffix);
process.env.IG_DOWNLOADER_FFMPEG ||= findExecutable('ffmpeg') || '';
process.env.IG_DOWNLOADER_FFPROBE ||= findExecutable('ffprobe') || '';
const programs = Object.fromEntries(['IG_METRICS_PYTHON', 'IG_DOWNLOADER_YTDLP', 'IG_DOWNLOADER_FFMPEG', 'IG_DOWNLOADER_FFPROBE']
  .map(key => [key, { path: process.env[key], exists: Boolean(process.env[key] && fs.existsSync(process.env[key])) }]));
if (process.argv.includes('--diagnose')) {
  process.stdout.write(JSON.stringify({ programs, node_dependencies_present: fs.existsSync(path.join(root, 'node_modules', 'fastmcp')) }, null, 2) + '\n');
  process.exit(Object.values(programs).every(program => program.exists) ? 0 : 2);
}
if (!Object.values(programs).every(program => program.exists) || !fs.existsSync(path.join(root, 'node_modules', 'fastmcp'))) {
  process.stderr.write('Prepare o pacote com PREPARAR.ps1 antes de iniciar o MCP. Consulte o diagnostico --diagnose.\n');
  process.exit(2);
}
await import(pathToFileURL(path.join(root, 'index.js')).href);
