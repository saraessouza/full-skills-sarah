#!/usr/bin/env node
// Render quadro a quadro do motion-dinamico.
// Uso: node scripts/render.mjs projeto.html --saida final.mp4 [--sub 4] [--fps 30]
//        [--audio narracao.wav] [--trilha musica.mp3] [--ate 6] [--quadros 1.2,3.4]
import { spawn, spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { pathToFileURL, fileURLToPath } from 'node:url';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const AQUI = path.dirname(fileURLToPath(import.meta.url));

// ---------- argumentos ----------
const args = process.argv.slice(2);
const pos = args.filter((a, i) => !a.startsWith('--') && !(i > 0 && args[i - 1].startsWith('--') && !['--help'].includes(args[i - 1])));
const opt = (nome, padrao) => { const i = args.indexOf('--' + nome); return i >= 0 && args[i + 1] && !args[i + 1].startsWith('--') ? args[i + 1] : padrao; };
const html = pos[0];
if (!html || args.includes('--help')) {
  console.log('Uso: node scripts/render.mjs projeto.html --saida final.mp4 [--sub 4] [--fps 30] [--audio narracao.wav] [--trilha musica.mp3] [--ate seg] [--quadros 1.2,3.4]');
  process.exit(html ? 0 : 1);
}
const htmlAbs = path.resolve(html);
if (!fs.existsSync(htmlAbs)) { console.error('Arquivo não encontrado: ' + htmlAbs); process.exit(1); }
const saida = path.resolve(opt('saida', 'final.mp4'));
const sub = Math.max(1, parseInt(opt('sub', '4'), 10));
const audioArq = opt('audio') && path.resolve(opt('audio'));
const trilhaArq = opt('trilha') && path.resolve(opt('trilha'));
const quadros = opt('quadros') ? opt('quadros').split(',').map(Number).filter((x) => !isNaN(x)) : null;
const shutter = parseFloat(opt('shutter', '0.5'));

function sh(cmd, argv, o = {}) {
  const r = spawnSync(cmd, argv, { encoding: 'utf8', maxBuffer: 1 << 28, ...o });
  if (r.status !== 0) throw new Error(cmd + ' falhou:\n' + (r.stderr || '').split('\n').slice(-15).join('\n'));
  return r;
}
try { sh('ffmpeg', ['-version']); } catch { console.error('ffmpeg não encontrado. Instale (brew install ffmpeg).'); process.exit(1); }

// ---------- playwright (resolve a partir da pasta atual) ----------
async function carregarPlaywright() {
  const tentativas = [() => createRequire(path.join(process.cwd(), 'x.js')).resolve('playwright'), () => createRequire(path.join(path.dirname(htmlAbs), 'x.js')).resolve('playwright')];
  for (const t of tentativas) { try { return await import(pathToFileURL(t()).href); } catch { /* próxima */ } }
  try { return await import('playwright'); } catch { /* sem playwright */ }
  console.error('Playwright não encontrado. Na pasta do projeto rode:\n  npm i -D playwright && npx playwright install chromium');
  process.exit(1);
}
const pw = await carregarPlaywright();
const chromium = pw.chromium || (pw.default && pw.default.chromium);

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'motion-'));
const limpar = () => { try { fs.rmSync(tmp, { recursive: true, force: true }); } catch { /* ok */ } };

const browser = await chromium.launch();
try {
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.addInitScript(() => { window.__MOTION_RENDER = true; });
  page.on('pageerror', (e) => { console.error('Erro na página: ' + e.message); });
  page.on('console', (msg) => { if (msg.type() === 'error') console.error('[console] ' + msg.text()); });
  await page.goto(pathToFileURL(htmlAbs).href);
  await page.waitForFunction(() => window.Motion && window.Motion.atual, null, { timeout: 15000 }).catch(() => {
    throw new Error('O HTML não criou um motor (Motion.criar). Abra no navegador e veja o console.');
  });
  await page.evaluate(() => window.Motion.atual.pronto);
  const info = await page.evaluate(() => { const m = window.Motion.atual; return { W: m.largura, H: m.altura, fps: m.fps, duracao: m.duracao, sons: m.sons, filmagens: m.filmagens.map((f) => ({ src: f.src, inicio: f.inicio })) }; });
  await page.setViewportSize({ width: info.W, height: info.H });
  const fps = parseInt(opt('fps', String(info.fps || 30)), 10);
  const htmlDir = path.dirname(htmlAbs);

  // duração: do motor; se for só filmagem, da duração do vídeo
  let dur = info.duracao;
  const filmes = info.filmagens.map((f) => ({ ...f, abs: path.resolve(htmlDir, f.src) }));
  if (filmes.length) {
    const r = sh('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', filmes[0].abs]);
    const dv = parseFloat(r.stdout) - (filmes[0].inicio || 0);
    if (!dur || dur < 0.1) dur = dv;
  }
  if (opt('ate')) dur = Math.min(dur || Infinity, parseFloat(opt('ate')));
  if (!dur || !isFinite(dur)) throw new Error('Não consegui descobrir a duração (cenas vazias?). Use --ate.');

  // ---------- modo quadros parados ----------
  if (quadros) {
    const pasta = path.join(htmlDir, 'quadros');
    fs.mkdirSync(pasta, { recursive: true });
    if (filmes.length) {
      const porTempo = {};
      quadros.forEach((t) => {
        const arq = path.join(tmp, 'f_' + Math.round(t * 1000) + '.jpg');
        sh('ffmpeg', ['-y', '-ss', String(t + (filmes[0].inicio || 0)), '-i', filmes[0].abs, '-frames:v', '1', '-vf', `scale=${info.W}:${info.H}:force_original_aspect_ratio=increase,crop=${info.W}:${info.H}`, '-q:v', '2', arq]);
        porTempo[Math.round(t * 1000)] = arq;
      });
      await page.evaluate((p) => { window.__FILM_FRAMES = [{ porTempo: p }]; }, porTempo);
    }
    for (const t of quadros) {
      await page.evaluate((x) => window.Motion.atual.desenhar(x), t);
      const arq = path.join(pasta, 'q_' + t.toFixed(2) + '.jpg');
      await page.screenshot({ path: arq, type: 'jpeg', quality: 92 });
      console.log(arq);
    }
    limpar();
    await browser.close();
    process.exit(0);
  }

  // ---------- frames da filmagem ----------
  if (filmes.length) {
    const dir = path.join(tmp, 'film0'); fs.mkdirSync(dir);
    console.log('Extraindo quadros da filmagem...');
    sh('ffmpeg', ['-y', '-ss', String(filmes[0].inicio || 0), '-t', String(dur + 0.5), '-i', filmes[0].abs, '-vf', `fps=${fps},scale=${info.W}:${info.H}:force_original_aspect_ratio=increase,crop=${info.W}:${info.H}`, '-q:v', '3', path.join(dir, '%06d.jpg')]);
    const n = fs.readdirSync(dir).length;
    await page.evaluate((o) => { window.__FILM_FRAMES = [o]; }, { dir, fps, n });
  }

  // ---------- render dos subquadros -> ffmpeg (motion blur por média) ----------
  const total = Math.ceil(dur * fps);
  const videoTmp = path.join(tmp, 'video.mp4');
  const R = fps * sub;
  const vf = sub > 1 ? `tmix=frames=${sub}:weights=${Array(sub).fill(1).join(' ')},select=eq(mod(n\\,${sub})\\,${sub - 1}),setpts=N/(${fps}*TB)` : 'null';
const vfFinal = vf + ',scale=in_range=pc:out_range=tv,format=yuv420p';
  const enc = spawn('ffmpeg', ['-y', '-f', 'image2pipe', '-framerate', String(R), '-c:v', 'mjpeg', '-i', '-', '-vf', vfFinal, '-r', String(fps), '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', videoTmp], { stdio: ['pipe', 'ignore', 'pipe'] });
  let errEnc = ''; enc.stderr.on('data', (d) => { errEnc += d; });
  const encFim = new Promise((res, rej) => { enc.on('close', (c) => (c === 0 ? res() : rej(new Error('ffmpeg (vídeo) falhou:\n' + errEnc.split('\n').slice(-12).join('\n'))))); });
  enc.stdin.on('error', () => { /* o erro real vem do close */ });
  console.log(`Renderizando ${total} quadros x ${sub} subquadros (${info.W}x${info.H}, ${fps} fps)...`);
  const t0 = Date.now();
  for (let f = 0; f < total; f++) {
    for (let k = 0; k < sub; k++) {
      const t = Math.max(0, f / fps + ((k + 0.5) / sub - 0.5) * (shutter / fps));
      await page.evaluate((x) => window.Motion.atual.desenhar(x), t);
      const buf = await page.screenshot({ type: 'jpeg', quality: 93 });
      if (!enc.stdin.write(buf)) await new Promise((r) => enc.stdin.once('drain', r));
    }
    if (f % 30 === 29) process.stdout.write(`  ${f + 1}/${total}\r`);
  }
  enc.stdin.end();
  await encFim;
  console.log(`Vídeo pronto em ${((Date.now() - t0) / 1000).toFixed(0)} s. Montando o áudio...`);

  // ---------- áudio ----------
  const sons = (info.sons || []).filter((s) => s.t < dur);
  const dirsSfx = [path.join(htmlDir, 'sfx'), path.join(AQUI, '..', 'assets', 'sfx')];
  const receitas = {
    obturador: ['aevalsrc=(random(0)*2-1)*(0.9*exp(-t*140)*lt(t\\,0.05)+0.7*exp(-(t-0.085)*60)*gt(t\\,0.085))+0.5*sin(2*PI*160*t)*exp(-t*45):d=0.3:s=44100', 'highpass=f=250,volume=0.9'],
    pop: ['aevalsrc=0.8*sin(2*PI*(500+900*t)*t)*exp(-t*22):d=0.25:s=44100', 'volume=0.9'],
    clique: ['aevalsrc=(random(0)*2-1)*exp(-t*300):d=0.1:s=44100', 'highpass=f=1200'],
    whoosh: ['anoisesrc=d=0.6:c=pink:r=44100', 'bandpass=f=1200:width_type=h:w=1500,afade=t=in:d=0.3,afade=t=out:st=0.3:d=0.3,volume=2.5'],
  };
  function arquivoSfx(nome) {
    for (const d of dirsSfx) for (const ext of ['wav', 'mp3', 'm4a', 'ogg']) { const p = path.join(d, nome + '.' + ext); if (fs.existsSync(p)) return p; }
    const r = receitas[nome] || receitas.pop;
    const p = path.join(tmp, 'sfx_' + nome + '.wav');
    if (!fs.existsSync(p)) sh('ffmpeg', ['-y', '-f', 'lavfi', '-i', r[0], '-af', r[1], '-ar', '44100', '-ac', '2', p]);
    return p;
  }
  const porNome = {};
  sons.forEach((s) => { (porNome[s.nome] = porNome[s.nome] || []).push(s); });

  let vozArq = audioArq, vozSs = 0;
  if (!vozArq && filmes.length) { vozArq = filmes[0].abs; vozSs = filmes[0].inicio || 0; }
  const entradas = ['-i', videoTmp, '-f', 'lavfi', '-t', String(dur), '-i', 'anullsrc=r=44100:cl=stereo'];
  let n = 2; const F = ['[1:a]anull[base]']; const mix = ['[base]'];
  let temVoz = false, temTrilha = false;
  const stereo = 'aresample=44100,aformat=channel_layouts=stereo';
  if (vozArq) {
    entradas.push(...(vozSs ? ['-ss', String(vozSs)] : []), '-t', String(dur), '-i', vozArq);
    const i = n++; temVoz = true;
    F.push(trilhaArq ? `[${i}:a]${stereo},asplit=2[voz][vozsc]` : `[${i}:a]${stereo}[voz]`); mix.push('[voz]');
  }
  if (trilhaArq) {
    entradas.push('-stream_loop', '-1', '-t', String(dur), '-i', trilhaArq);
    const i = n++; temTrilha = true;
    F.push(`[${i}:a]${stereo},volume=${vozArq ? 0.5 : 0.8}[tr]`);
    if (vozArq) { F.push('[tr][vozsc]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=500:makeup=1[trd]'); mix.push('[trd]'); } else mix.push('[tr]');
  }
  let ks = 0;
  Object.entries(porNome).forEach(([nome, lista]) => {
    entradas.push('-i', arquivoSfx(nome));
    const i = n++;
    F.push(lista.length > 1 ? `[${i}:a]${stereo},asplit=${lista.length}${lista.map((_, j) => `[x${i}_${j}]`).join('')}` : `[${i}:a]${stereo}[x${i}_0]`);
    lista.forEach((s, j) => {
      const ms = Math.round(Math.max(0, s.t) * 1000);
      F.push(`[x${i}_${j}]volume=${s.volume == null ? 1 : s.volume},adelay=${ms}|${ms}[s${ks}]`); mix.push(`[s${ks}]`); ks++;
    });
  });
  F.push(`${mix.join('')}amix=inputs=${mix.length}:normalize=0:duration=first[mix]`);
  F.push(temVoz || temTrilha ? '[mix]loudnorm=I=-14:TP=-1.5:LRA=11[aud]' : '[mix]alimiter=limit=0.95[aud]');
  sh('ffmpeg', ['-y', ...entradas, '-filter_complex', F.join(';'), '-map', '0:v', '-map', '[aud]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', String(dur), saida]);
  console.log('Pronto: ' + saida + (sons.length ? ` (${sons.length} SFX mixados)` : ''));
} catch (e) {
  console.error('ERRO: ' + e.message);
  limpar();
  await browser.close().catch(() => {});
  process.exit(1);
}
limpar();
await browser.close();
