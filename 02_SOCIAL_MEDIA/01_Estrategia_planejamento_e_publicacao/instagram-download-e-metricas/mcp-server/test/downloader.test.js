import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { downloadInstagram } from '../downloader.js';

const url = 'https://www.instagram.com/p/DHvN6-xygmQ/';
const probe = { stdout: JSON.stringify({ streams: [
  { codec_type: 'video', width: 720, height: 1280 }, { codec_type: 'audio' },
], format: { duration: '39.8' } }) };

async function directory(t) {
  const dir = await fs.mkdtemp(path.join(os.tmpdir(), 'ig-downloader-test-'));
  t.after(() => fs.rm(dir, { recursive: true, force: true }));
  return dir;
}

function downloader(probeResult = probe) {
  return async (_command, args) => {
    if (args.includes('--output')) {
      const filename = args[args.indexOf('--output') + 1].replace('%(id)s', 'video').replace('%(ext)s', 'mp4');
      await fs.writeFile(filename, 'fixture data');
      return { stdout: filename + '\n' };
    }
    return probeResult;
  };
}

test('upstream 401 fails even when an older successful file exists', async t => {
  const dir = await directory(t);
  await fs.writeFile(path.join(dir, 'old.mp4'), 'old video');
  await assert.rejects(downloadInstagram(url, dir, { run: async () => {
    const error = new Error('exit code 1'); error.stderr = 'HTTP Error 401: Unauthorized'; throw error;
  } }), /401/);
  assert.deepEqual(await fs.readdir(dir), ['old.mp4']);
});

test('empty successful downloader output is still an error', async t => {
  const dir = await directory(t);
  await assert.rejects(downloadInstagram(url, dir, { run: async () => ({ stdout: '' }) }), /no saved video/);
  assert.deepEqual(await fs.readdir(dir), []);
});

test('files without a playable video stream are rejected and cleaned up', async t => {
  const dir = await directory(t);
  await assert.rejects(downloadInstagram(url, dir, { run: downloader({ stdout: JSON.stringify({
    streams: [{ codec_type: 'audio' }], format: { duration: '5' },
  }) }) }), /not a valid playable video/);
  assert.deepEqual(await fs.readdir(dir), []);
});

test('repeated downloads preserve the existing video and return distinct verified paths', async t => {
  const dir = await directory(t);
  await fs.writeFile(path.join(dir, 'video.mp4'), 'existing original');
  const [file] = await downloadInstagram(url, dir, { run: downloader() });
  assert.notEqual(file.path, path.join(dir, 'video.mp4'));
  assert.equal(await fs.readFile(path.join(dir, 'video.mp4'), 'utf8'), 'existing original');
  assert.equal(file.has_audio, true);
  assert.equal(file.duration_seconds, 39.8);
  assert.equal((await fs.readdir(dir)).length, 2);
});

test('unrelated URLs and relative destinations fail before starting a process', async t => {
  const dir = await directory(t);
  const run = () => assert.fail('must not start a process');
  await assert.rejects(downloadInstagram('https://www.instagram.com.evil.test/p/abc/', dir, { run }), /HTTPS Instagram/);
  await assert.rejects(downloadInstagram(url, 'relative-directory', { run }), /absolute path/);
});

test('downloader cannot publish files outside its unique working directory', async t => {
  const dir = await directory(t);
  await assert.rejects(downloadInstagram(url, dir, { run: async () => ({
    stdout: path.join(dir, 'outside.mp4'),
  }) }), /unexpected file path/);
  assert.deepEqual(await fs.readdir(dir), []);
});
