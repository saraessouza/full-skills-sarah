/*
 * motion.js — motor de motion design da skill motion-dinamico (InsidersAI).
 * Vanilla JS, sem dependências. Tudo é função do tempo: m.desenhar(t) é determinístico.
 *   Prévia ao vivo: m.tocar()      Render quadro a quadro: scripts/render.mjs chama m.desenhar(t)
 */
(function (global) {
  'use strict';

  // ---------- utilidades ----------
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const suave = (x) => { x = clamp(x); return x * x * x * (x * (x * 6 - 15) + 10); };
  // ease in-out com quique: chega, passa um pouco do ponto e assenta
  const mola = (amp) => (x) => { x = clamp(x); return suave(x) - amp * Math.sin(2 * Math.PI * x) * x * x * x; };
  const EASINGS = {
    linear: (x) => clamp(x),
    inOutMola: mola(0.3),
    inOutMolaSuave: mola(0.14),
    inOutMolaForte: mola(0.55),
  };
  const norm = (s) => String(s).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]/g, '');
  function hash(n) { n = Math.sin(n * 127.1 + 311.7) * 43758.5453; return n - Math.floor(n); }
  function semente(a) { return function () { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  function el(tag, css, txt) {
    const e = document.createElement(tag);
    if (css) Object.assign(e.style, css);
    if (txt != null) e.textContent = txt;
    return e;
  }
  const fmtNum = (v, dec) => v.toLocaleString('pt-BR', { minimumFractionDigits: dec, maximumFractionDigits: dec });

  // ---------- temas ----------
  const TEMAS = {
    brasa: { fundo: '#0b0705', fundo2: '#1a0d07', cor: '#ff5a1f', cor2: '#ffb347', texto: '#fff4e8', suave: 'rgba(255,244,232,.6)' },
    neon:  { fundo: '#05070d', fundo2: '#0a1020', cor: '#19e3c3', cor2: '#6c7bff', texto: '#f0fbff', suave: 'rgba(240,251,255,.6)' },
    rosa:  { fundo: '#0d0610', fundo2: '#1c0a1f', cor: '#ff3d9a', cor2: '#ffb3dc', texto: '#fff0f8', suave: 'rgba(255,240,248,.6)' },
  };
  const FONTE = "'Helvetica Neue', 'Inter', 'Segoe UI', Arial, sans-serif";
  const FONTE_DEST = "Georgia, 'Playfair Display', 'Times New Roman', serif";
  function resolverTema(t) {
    const base = typeof t === 'string' ? (TEMAS[t] || TEMAS.brasa) : Object.assign({}, TEMAS.brasa, t || {});
    return Object.assign({ fonte: FONTE, fonteDestaque: FONTE_DEST, peso: 900 }, base);
  }

  // ---------- ícones (SVG, viewBox 24) ----------
  const ICONES = {
    raio: '<path d="M13 2 3 14h9l-1 8 10-12h-9l1-8z"/>',
    check: '<path d="M20 6 9 17l-5-5"/>',
    estrela: '<path d="M12 2l3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z"/>',
    seta: '<path d="M5 12h14M13 6l6 6-6 6"/>',
    play: '<path d="M7 4l13 8-13 8z"/>',
    coracao: '<path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8l1 1L12 21l7.8-7.6 1-1a5.5 5.5 0 0 0 0-7.8z"/>',
    camera: '<path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/>',
    relogio: '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    alvo: '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    foguete: '<path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2.1-.1-2.9a2.2 2.2 0 0 0-2.9-.1z"/><path d="M12 15l-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.8 7.5-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3 2-4c1.6-1 5 0 5 0M12 15v5s3-.5 4-2c1-1.6 0-5 0-5"/>',
    dinheiro: '<circle cx="12" cy="12" r="10"/><path d="M12 6v12M15.5 9.5a3 3 0 0 0-3-2h-1a2.5 2.5 0 0 0 0 5h1a2.5 2.5 0 0 1 0 5h-1a3 3 0 0 1-3-2"/>',
  };

  function criar(cfg) {
    cfg = cfg || {};
    if (!document.body) throw new Error('Motion.criar: chame depois de <body> existir (script no fim do body).');
    const W = cfg.largura || 1080, H = cfg.altura || 1920, FPS = cfg.fps || 30;
    const U = W / 1080;
    const tema = resolverTema(cfg.tema);
    const RENDER = !!global.__MOTION_RENDER;
    const PRE = 0.25, TR = 0.6; // janela da transição de câmera: [t0-PRE, t0-PRE+TR]
    const DIR = { direita: { x: 1, y: 0 }, esquerda: { x: -1, y: 0 }, baixo: { x: 0, y: 1 }, cima: { x: 0, y: -1 } };

    const m = { largura: W, altura: H, fps: FPS, tema, sons: [], cenas: [], filmagens: [], easings: EASINGS };
    const cargas = [];
    const cenas = m.cenas;
    let sujo = true, legendaObj = null, filme = null, audios = [], tAtual = 0;
    Object.defineProperty(m, 'pronto', { get() { return Promise.all([(document.fonts && document.fonts.ready) || 0].concat(cargas)); } });
    Object.defineProperty(m, 'duracao', {
      get() {
        let d = cfg.duracao || 0;
        cenas.forEach((s) => { d = Math.max(d, s.t1); });
        if (legendaObj) d = Math.max(d, legendaObj.fim);
        return d;
      },
    });

    // ---------- DOM ----------
    const css = el('style');
    css.textContent = 'html,body{margin:0;padding:0;background:#000;overflow:hidden}#motion-raiz *{box-sizing:border-box}';
    document.head.appendChild(css);
    const raiz = el('div', { position: 'fixed', left: 0, top: 0, right: 0, bottom: 0, background: '#000', overflow: 'hidden' });
    raiz.id = 'motion-raiz';
    const palco = el('div', { position: 'absolute', left: 0, top: 0, width: W + 'px', height: H + 'px', transformOrigin: '0 0', overflow: 'hidden', background: tema.fundo, fontFamily: tema.fonte, color: tema.texto });
    const canvas = el('canvas', { position: 'absolute', left: 0, top: 0, width: W + 'px', height: H + 'px', zIndex: 0 });
    canvas.width = W; canvas.height = H;
    const camadaFilme = el('div', { position: 'absolute', left: 0, top: 0, width: W + 'px', height: H + 'px', zIndex: 1, overflow: 'hidden', display: 'none' });
    const mundo = el('div', { position: 'absolute', left: 0, top: 0, width: W + 'px', height: H + 'px', zIndex: 2, perspective: Math.round(1400 * U) + 'px', perspectiveOrigin: '50% 50%' });
    const camadaLegenda = el('div', { position: 'absolute', left: 0, top: 0, width: W + 'px', height: H + 'px', zIndex: 3, pointerEvents: 'none' });
    palco.append(canvas, camadaFilme, mundo, camadaLegenda);
    raiz.appendChild(palco);
    document.body.appendChild(raiz);
    const ctx = canvas.getContext('2d');

    function ajustarEscala() {
      if (RENDER) { palco.style.transform = 'none'; return; }
      const barra = m._barra ? 56 : 0;
      const s = Math.min(innerWidth / W, (innerHeight - barra) / H);
      palco.style.transform = 'scale(' + s + ')';
      palco.style.left = Math.max(0, (innerWidth - W * s) / 2) + 'px';
      palco.style.top = Math.max(0, (innerHeight - barra - H * s) / 2) + 'px';
    }
    addEventListener('resize', ajustarEscala);
    ajustarEscala();

    // ---------- fundo vivo ----------
    const rnd = semente(7);
    const particulas = Array.from({ length: 70 }, () => ({ x: rnd() * W, y: rnd() * H, v: 8 + rnd() * 26, r: (1.2 + rnd() * 3.2) * U, f: 0.4 + rnd() * 1.2, ph: rnd() * 6.28, z: 0.2 + rnd() * 0.8, c: rnd() > 0.6 }));
    function hexRgb(h) {
      h = String(h).replace('#', '');
      if (h.length === 3) h = h.split('').map((c) => c + c).join('');
      const n = parseInt(h.slice(0, 6), 16);
      return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
    }
    const RGB = hexRgb(tema.cor), RGB2 = hexRgb(tema.cor2 || tema.cor);
    function desenharFundo(t, camX, camY) {
      const g = ctx.createLinearGradient(0, 0, 0, H);
      g.addColorStop(0, tema.fundo); g.addColorStop(1, tema.fundo2 || tema.fundo);
      ctx.globalCompositeOperation = 'source-over';
      ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
      const brilhos = [
        { x: 0.5 + 0.28 * Math.sin(t * 0.45), y: 0.3 + 0.12 * Math.cos(t * 0.37), r: 0.95, a: 0.30 },
        { x: 0.5 + 0.3 * Math.cos(t * 0.31 + 2), y: 0.78 + 0.1 * Math.sin(t * 0.5), r: 0.85, a: 0.20 },
      ];
      brilhos.forEach((b, i) => {
        const cx = W * b.x - camX * W * 0.12, cy = H * b.y - camY * H * 0.1, r = W * b.r;
        const rg = ctx.createRadialGradient(cx, cy, 0, cx, cy, r);
        const c = i ? RGB2 : RGB;
        rg.addColorStop(0, 'rgba(' + c.join(',') + ',' + b.a + ')');
        rg.addColorStop(1, 'rgba(' + c.join(',') + ',0)');
        ctx.fillStyle = rg; ctx.fillRect(0, 0, W, H);
      });
      particulas.forEach((p) => {
        const par = p.z;
        let y = (p.y - t * p.v * 2.2 * par - camY * H * 0.2 * par) % (H + 40);
        if (y < -20) y += H + 40;
        let x = (p.x + Math.sin(t * p.f + p.ph) * 36 * U - camX * W * 0.25 * par) % (W + 40);
        if (x < -20) x += W + 40;
        const a = (0.25 + 0.55 * (0.5 + 0.5 * Math.sin(t * p.f * 2 + p.ph))) * par;
        const c = p.c ? RGB2 : RGB;
        ctx.fillStyle = 'rgba(' + c.join(',') + ',' + a.toFixed(3) + ')';
        ctx.beginPath(); ctx.arc(x, y, p.r * (0.6 + par), 0, 6.2832); ctx.fill();
      });
      const vg = ctx.createRadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.78);
      vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.55)');
      ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
    }

    // ---------- cenas ----------
    m.cena = function (t0, t1, opts, fn) {
      if (typeof opts === 'function') { fn = opts; opts = {}; }
      opts = opts || {};
      const s = { t0, t1, opts, itens: [], idx: -1, visivel: false };
      s.el = el('div', { position: 'absolute', left: 0, top: 0, width: W + 'px', height: H + 'px', display: 'block', visibility: 'hidden', transformOrigin: '50% 50%', willChange: 'transform,opacity' });
      mundo.appendChild(s.el);
      const primeira = cenas.length === 0;
      cenas.push(s); sujo = true;
      if (!primeira && opts.som !== null) m.sons.push({ nome: opts.som || 'obturador', t: Math.max(0, t0 - 0.05), volume: 0.7, auto: true });
      const c = montarContexto(s);
      if (fn) fn(c);
      s.el.style.display = 'none'; s.el.style.visibility = 'visible';
      return s;
    };

    function preparar() {
      if (!sujo) return;
      cenas.sort((a, b) => a.t0 - b.t0).forEach((s, i) => { s.idx = i; });
      sujo = false;
    }

    function estadoCena(s, t) {
      const nxt = cenas[s.idx + 1];
      const orb = s.opts.orbita !== false;
      let tx = 0, ty = 0, pull = 0, rx = 0, ry = 0, op = 1;
      const tl = t - s.t0, dur = Math.max(0.01, s.t1 - s.t0);
      const trIn = s.idx > 0 && s.opts.transicao;
      let ini = trIn ? s.t0 - PRE : s.t0;
      let fim = Infinity;
      if (trIn) {
        const p = (t - ini) / TR;
        if (p >= 0 && p <= 1) {
          const e = EASINGS.inOutMola(p), d = DIR[s.opts.transicao] || DIR.direita, sn = Math.sin(Math.PI * p);
          tx += d.x * W * (1 - e); ty += d.y * H * (1 - e);
          pull += sn; ry += -d.x * 9 * sn; rx += d.y * 7 * sn;
        }
        op *= clamp((t - ini) / 0.4);
      } else if (s.idx > 0) {
        op *= clamp((t - ini) / 0.1);
      }
      if (nxt) {
        if (nxt.opts.transicao) {
          const ini2 = nxt.t0 - PRE;
          const p = (t - ini2) / TR;
          if (p >= 0 && p <= 1) {
            const e = EASINGS.inOutMola(p), d = DIR[nxt.opts.transicao] || DIR.direita, sn = Math.sin(Math.PI * p);
            tx -= d.x * W * e; ty -= d.y * H * e;
            pull += sn; ry += -d.x * 9 * sn; rx += d.y * 7 * sn;
          }
          fim = ini2 + TR;
          if (s.opts.sai !== false && s.opts.sai !== 'nenhum') op *= 1 - clamp((t - (s.t1 - 0.4)) / 0.5);
        } else {
          fim = s.t1;
          if (s.opts.sai !== false && s.opts.sai !== 'nenhum') op *= 1 - clamp((t - (s.t1 - 0.15)) / 0.15);
        }
      } else {
        fim = s.t1 + 0.001;
      }
      const vis = t >= ini && t <= fim;
      let esc = 1 + 0.06 * Math.min(tl / dur, 1.2);
      if (orb) { ry += 2.2 * Math.sin(tl * 0.9 + s.idx); rx += 1.4 * Math.sin(tl * 0.7 + s.idx * 1.3); }
      esc *= 1 - 0.13 * pull;
      return { vis, op, tx, ty, rx, ry, esc, tl };
    }

    function atualizarCena(s, t) {
      const st = estadoCena(s, t);
      if (!st.vis || st.op <= 0.001) { if (s.visivel) { s.el.style.display = 'none'; s.visivel = false; } return; }
      if (!s.visivel) { s.el.style.display = 'block'; s.visivel = true; }
      s.el.style.opacity = st.op.toFixed(4);
      s.el.style.transform = 'translate3d(' + st.tx.toFixed(2) + 'px,' + st.ty.toFixed(2) + 'px,0) rotateX(' + st.rx.toFixed(3) + 'deg) rotateY(' + st.ry.toFixed(3) + 'deg) scale(' + st.esc.toFixed(4) + ')';
      const tlE = st.tl + (s.idx > 0 && s.opts.transicao ? PRE : 0);
      for (let i = 0; i < s.itens.length; i++) s.itens[i](st.tl, tlE);
    }

    // ---------- contexto da cena (c) ----------
    function montarContexto(s) {
      const c = { t0: s.t0, t1: s.t1, dur: s.t1 - s.t0, largura: W, altura: H, tema, easings: EASINGS };
      const reg = (f) => s.itens.push(f);
      const caixa = (css, o) => {
        const e = el('div', Object.assign({ position: 'absolute', left: ((o.x == null ? 0.5 : o.x) * 100) + '%', top: ((o.y == null ? 0.5 : o.y) * 100) + '%', transform: 'translate(-50%,-50%)', willChange: 'transform,opacity' }, css));
        s.el.appendChild(e);
        return e;
      };
      const pos = (e, dx, dy, sc, rot) => { e.style.transform = 'translate(-50%,-50%) translate(' + dx.toFixed(2) + 'px,' + dy.toFixed(2) + 'px) rotate(' + (rot || 0).toFixed(2) + 'deg) scale(' + sc.toFixed(4) + ')'; };
      const ease = (o, padrao) => (typeof o.easing === 'function' ? o.easing : EASINGS[o.easing] || EASINGS[padrao]);

      // texto palavra a palavra
      c.texto = function (frase, o) {
        o = o || {};
        const tam = (o.tamanho || 118) * U;
        const box = caixa({ width: ((o.largura || 0.86) * 100) + '%', display: 'flex', flexWrap: 'wrap', justifyContent: o.alinhar === 'esquerda' ? 'flex-start' : 'center', alignItems: 'baseline', columnGap: '0.26em', rowGap: '0.02em', fontSize: tam + 'px', lineHeight: 1.1, fontWeight: tema.peso, textAlign: 'center', letterSpacing: '-0.02em', color: o.cor || tema.texto, textShadow: '0 4px 30px rgba(0,0,0,.45)' }, o);
        const palavras = [];
        String(frase).split('\n').forEach((linha, li) => {
          if (li > 0) box.appendChild(el('div', { flexBasis: '100%', height: 0 }));
          linha.split(/\s+/).filter(Boolean).forEach((w) => {
            const sp = el('span', { display: 'inline-block', opacity: 0, willChange: 'transform,opacity' }, w);
            box.appendChild(sp);
            palavras.push({ txt: w, n: norm(w), el: sp });
          });
        });
        // destaque
        const dest = o.destaque;
        const setD = new Set(), idxD = new Set();
        (Array.isArray(dest) ? dest : dest == null ? [] : [dest]).forEach((d) => {
          if (typeof d === 'number') idxD.add(d < 0 ? palavras.length + d : d);
          else String(d).split(/\s+/).forEach((x) => setD.add(norm(x)));
        });
        palavras.forEach((p, i) => {
          p.dest = idxD.has(i) || (p.n && setD.has(p.n));
          if (!p.dest) return;
          if (o.marca) {
            Object.assign(p.el.style, { color: tema.fundo, backgroundImage: 'linear-gradient(' + tema.cor + ',' + tema.cor + ')', backgroundRepeat: 'no-repeat', backgroundPosition: '0 88%', backgroundSize: '0% 78%', padding: '0 .14em', borderRadius: '.1em' });
          } else {
            Object.assign(p.el.style, { color: tema.cor, fontStyle: 'italic', fontFamily: tema.fonteDestaque, fontWeight: 700 });
          }
        });
        // ajuste automático
        let tent = 0, fs = tam;
        const estoura = () => box.offsetHeight > H * 0.78 || palavras.some((p) => p.el.offsetWidth > box.clientWidth + 1);
        while (tent++ < 16 && estoura()) { fs *= 0.92; box.style.fontSize = fs + 'px'; }
        // tempos
        let tempos = null;
        if (o.tempos && o.tempos.length) tempos = palavras.map((_, i) => (o.tempos[i] != null ? o.tempos[i] : (o.tempos[o.tempos.length - 1] + 0.17 * (i - o.tempos.length + 1))));
        else if (o.falas && o.falas.length) tempos = temposDeFalas(palavras, o.falas, s.t0, s.t1);
        if (!tempos) { const t = o.t == null ? 0.15 : o.t; tempos = palavras.map((_, i) => t + i * (o.passo || 0.17)); }
        const ez = ease(o, 'inOutMolaSuave'), ef = EASINGS.inOutMolaForte;
        reg((tl0, tlE) => {
          const tl = tl0;
          for (let i = 0; i < palavras.length; i++) {
            const tl = tempos[i] <= 0.3 ? tlE : tl0;
            const p = palavras[i], q = (tl - tempos[i]) / 0.45;
            if (q <= 0) { p.el.style.opacity = 0; continue; }
            const e = ez(q);
            let sc = 0.86 + 0.14 * e;
            if (p.dest) sc *= 1 + 0.1 * Math.sin(Math.PI * clamp((tl - tempos[i] - 0.05) / 0.55)) * (ef(clamp(q)) > 0 ? 1 : 0);
            p.el.style.opacity = clamp((tl - tempos[i]) / 0.16).toFixed(3);
            p.el.style.transform = 'translateY(' + ((1 - e) * 36 * U).toFixed(2) + 'px) scale(' + sc.toFixed(4) + ')';
            if (p.dest && o.marca) p.el.style.backgroundSize = (100 * ez(clamp((tl - tempos[i] - 0.12) / 0.4))).toFixed(1) + '% 78%';
          }
          pos(box, 0, Math.sin(tl0 * 1.3) * 5 * U, 1 + 0.012 * tl0, 0);
        });
        return { fim: tempos[tempos.length - 1] + 0.45, tempos };
      };

      function temposDeFalas(palavras, falas, t0, t1) {
        const idx = [];
        falas.forEach((f, i) => { if (f.i >= t0 - 0.4 && f.i <= t1 + 0.2) idx.push(i); });
        let st = -1;
        for (const i of idx) { if (norm(falas[i].p) === palavras[0].n) { st = i; break; } }
        if (st < 0) return null;
        const out = []; let cur = st;
        palavras.forEach((p, k) => {
          let achou = -1;
          for (let j = cur; j < Math.min(falas.length, cur + 3); j++) if (norm(falas[j].p) === p.n) { achou = j; break; }
          if (achou >= 0) { out.push(falas[achou].i - t0); cur = achou + 1; }
          else out.push(k ? out[k - 1] + 0.18 : falas[st].i - t0);
        });
        return out;
      }

      // ícone
      c.icone = function (nome, o) {
        o = o || {};
        const tam = (o.tamanho || 230) * U;
        const cor = o.cor || tema.cor;
        const e = caixa({ width: tam + 'px', height: tam + 'px', display: 'flex', alignItems: 'center', justifyContent: 'center' }, o);
        if (o.fundo !== false) Object.assign(e.style, { borderRadius: '50%', background: 'rgba(' + hexRgb(cor).join(',') + ',.16)', border: (3 * U) + 'px solid rgba(' + hexRgb(cor).join(',') + ',.55)', boxShadow: '0 0 ' + (60 * U) + 'px rgba(' + hexRgb(cor).join(',') + ',.35)' });
        if (ICONES[nome]) {
          const fill = nome === 'play' ? cor : 'none';
          e.innerHTML = '<svg viewBox="0 0 24 24" width="' + (tam * 0.52) + '" height="' + (tam * 0.52) + '" fill="' + fill + '" stroke="' + cor + '" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">' + ICONES[nome] + '</svg>';
        } else {
          e.textContent = nome; e.style.fontSize = (tam * 0.5) + 'px';
        }
        const t = o.t == null ? 0.3 : o.t, ef = ease(o, 'inOutMolaForte');
        reg((tl0, tlE) => {
          const tl = t <= 0.3 ? tlE : tl0;
          const q = (tl - t) / 0.55;
          if (q <= 0) { e.style.opacity = 0; return; }
          const k = ef(q);
          e.style.opacity = clamp(q * 4).toFixed(3);
          pos(e, 0, Math.sin(tl * 2) * 8 * U, Math.max(0.001, k), (1 - k) * -25 + Math.sin(tl * 1.4) * 3);
        });
      };

      // imagem (prints de tela)
      c.imagem = function (src, o) {
        o = o || {};
        const img = new Image();
        img.src = src;
        cargas.push(img.decode ? img.decode().catch(() => {}) : Promise.resolve());
        const e = caixa({ width: ((o.largura || 0.8) * W) + 'px', borderRadius: (o.raio == null ? 36 : o.raio) * U + 'px', overflow: 'hidden', boxShadow: '0 ' + (40 * U) + 'px ' + (110 * U) + 'px rgba(0,0,0,.65), 0 0 0 ' + (2 * U) + 'px rgba(255,255,255,.12), 0 0 ' + (90 * U) + 'px rgba(' + RGB.join(',') + ',.22)', lineHeight: 0, background: '#111' }, o);
        Object.assign(img.style, { width: '100%', height: 'auto', display: 'block' });
        e.appendChild(img);
        const t = o.t == null ? 0.2 : o.t, ez = ease(o, 'inOutMola'), rot = o.rotacao || 0;
        const dy0 = o.de === 'cima' ? -1 : 1;
        reg((tl0, tlE) => {
          const tl = t <= 0.3 ? tlE : tl0;
          const q = (tl - t) / 0.7;
          if (q <= 0) { e.style.opacity = 0; return; }
          const k = ez(q);
          e.style.opacity = clamp(q * 3).toFixed(3);
          pos(e, 0, (1 - k) * 160 * U * dy0 + Math.sin(tl * 1.1) * 9 * U, (0.88 + 0.12 * k) * (1 + 0.012 * tl), rot * k + Math.sin(tl * 0.8) * 0.5);
        });
      };

      // número que sobe
      c.numero = function (valor, o) {
        o = o || {};
        const dec = o.decimais || 0, tam = (o.tamanho || 240) * U;
        const e = caixa({ fontSize: tam + 'px', fontWeight: 900, letterSpacing: '-0.03em', color: o.cor || tema.cor, textShadow: '0 0 ' + (70 * U) + 'px rgba(' + RGB.join(',') + ',.45)', whiteSpace: 'nowrap', textAlign: 'center', lineHeight: 1 }, o);
        const num = el('div');
        e.appendChild(num);
        let rot = null;
        if (o.rotulo) { rot = el('div', { fontSize: (tam * 0.2) + 'px', fontWeight: 700, color: tema.suave, letterSpacing: '0.02em', marginTop: (10 * U) + 'px', textShadow: 'none' }, o.rotulo); e.appendChild(rot); }
        const t = o.t == null ? 0.2 : o.t, d = o.duracao || 1.2, ef = EASINGS.inOutMolaForte;
        reg((tl0, tlE) => {
          const tl = t <= 0.3 ? tlE : tl0;
          const q = (tl - t) / d;
          if (q <= 0) { e.style.opacity = 0; return; }
          const k = suave(q);
          num.textContent = (o.prefixo || '') + fmtNum(valor * k, dec) + (o.sufixo || '');
          e.style.opacity = clamp(q * 8).toFixed(3);
          const pulso = 1 + 0.08 * Math.sin(Math.PI * clamp((tl - t - d) / 0.4));
          pos(e, 0, Math.sin(tl * 1.5) * 6 * U, (0.8 + 0.2 * ef(clamp(q * 2))) * pulso, 0);
        });
      };

      // pílula / botão
      function chip(txt, o, botao) {
        o = o || {};
        const tam = (o.tamanho || (botao ? 66 : 54)) * U, cor = o.cor || tema.cor;
        const e = caixa({ padding: (botao ? 0.5 : 0.4) + 'em ' + (botao ? 1.4 : 1.1) + 'em', borderRadius: '999px', fontSize: tam + 'px', fontWeight: 800, whiteSpace: 'nowrap', letterSpacing: '-0.01em' }, o);
        if (botao || o.cheio) Object.assign(e.style, { background: 'linear-gradient(135deg,' + cor + ',' + (tema.cor2 || cor) + ')', color: tema.fundo, boxShadow: '0 ' + (14 * U) + 'px ' + (60 * U) + 'px rgba(' + hexRgb(cor).join(',') + ',.5)' });
        else Object.assign(e.style, { background: 'rgba(' + hexRgb(cor).join(',') + ',.14)', color: cor, border: (3 * U) + 'px solid ' + cor });
        e.textContent = txt;
        const anel = botao ? caixa({ width: (tam * 2) + 'px', height: (tam * 2) + 'px', borderRadius: '50%', border: (4 * U) + 'px solid ' + cor, opacity: 0, pointerEvents: 'none' }, o) : null;
        const t = o.t == null ? 0.3 : o.t, ef = ease(o, 'inOutMolaForte');
        const cl = o.clique;
        if (cl != null) c.som('obturador', cl, 0.4);
        reg((tl0, tlE) => {
          const tl = t <= 0.3 ? tlE : tl0;
          const q = (tl - t) / 0.5;
          if (q <= 0) { e.style.opacity = 0; return; }
          let sc = Math.max(0.001, ef(q));
          if (cl != null) { const d = (tl - cl) / 0.35; if (d > 0 && d < 1) sc *= 1 - 0.1 * Math.sin(Math.PI * d); if (anel) { anel.style.opacity = d > 0 && d < 1 ? (0.7 * (1 - d)).toFixed(3) : 0; anel.style.transform = 'translate(-50%,-50%) scale(' + (0.4 + d * 1.4).toFixed(3) + ')'; } }
          e.style.opacity = clamp(q * 4).toFixed(3);
          pos(e, 0, Math.sin(tl * 2.2) * 6 * U, sc, Math.sin(tl * 1.2) * 1.2);
        });
      }
      c.pilula = (txt, o) => chip(txt, o, false);
      c.botao = (txt, o) => chip(txt, o, true);

      // logo com glitch (texto ou caminho de imagem)
      c.logo = function (conteudo, o) {
        o = o || {};
        const tam = (o.tamanho || 150) * U, ehImg = /\.(png|jpe?g|svg|webp)$|^data:image/i.test(conteudo);
        const e = caixa({ fontSize: tam + 'px', fontWeight: 900, letterSpacing: '-0.03em', color: o.cor || tema.texto, whiteSpace: 'nowrap', lineHeight: 1 }, o);
        const mk = () => {
          if (ehImg) { const i = new Image(); i.src = conteudo; i.style.height = (tam * 1.4) + 'px'; i.style.display = 'block'; if (!e.firstChild) cargas.push(i.decode ? i.decode().catch(() => {}) : Promise.resolve()); return i; }
          return el('div', null, conteudo);
        };
        const base = mk(); e.appendChild(base);
        const clones = [];
        if (o.glitch !== false) {
          [['#00f0ff', -1], ['#ff2a6d', 1]].forEach(([cor, sg]) => {
            const cl = mk(); Object.assign(cl.style, { position: 'absolute', left: 0, top: 0, mixBlendMode: 'screen', opacity: 0, color: cor }); if (ehImg) cl.style.filter = 'drop-shadow(0 0 0 ' + cor + ')';
            cl._sg = sg; e.appendChild(cl); clones.push(cl);
          });
        }
        const t = o.t == null ? 0.2 : o.t, ef = ease(o, 'inOutMolaForte');
        reg((tl0, tlE) => {
          const tl = t <= 0.3 ? tlE : tl0;
          const q = (tl - t) / 0.5;
          if (q <= 0) { e.style.opacity = 0; return; }
          const k = Math.max(0.001, ef(q));
          let g = 0;
          const l = tl - t;
          if (o.glitch !== false) { if (l < 0.5) g = 1 - l / 0.5 * 0.4; else { const ciclo = (l - 0.5) % 1.8; if (ciclo < 0.14) g = 0.7; } }
          const r = hash(Math.floor(tl * 24));
          const r2 = hash(Math.floor(tl * 24) + 99);
          e.style.opacity = clamp(q * 5).toFixed(3);
          const jx = g ? (r - 0.5) * 26 * g * U : 0;
          pos(e, jx, Math.sin(tl * 1.7) * 5 * U, k * (g ? 1 + (r2 - 0.5) * 0.05 * g : 1), g ? (r2 - 0.5) * 3 * g : 0);
          clones.forEach((cl) => {
            cl.style.opacity = g ? (0.85 * g).toFixed(2) : 0;
            cl.style.transform = 'translate(' + (cl._sg * (6 + r * 22) * g * U).toFixed(1) + 'px,' + ((r2 - 0.5) * 8 * g * U).toFixed(1) + 'px)';
            const a = Math.floor(r * 60), b = a + 10 + Math.floor(r2 * 30);
            cl.style.clipPath = g ? 'inset(' + a + '% 0 ' + Math.max(0, 100 - b) + '% 0)' : 'none';
          });
        });
      };

      // som relativo ao início da cena
      c.som = function (nome, t, volume) { m.sons.push({ nome, t: s.t0 + (t || 0), volume: volume == null ? 1 : volume }); };
      return c;
    }

    // ---------- legenda cinética ----------
    m.legenda = function (falas, o) {
      o = o || {};
      const dest = new Set((o.destaques || []).map(norm));
      const max = o.palavras || 3;
      const grupos = []; let g = [];
      (falas || []).forEach((f, i) => {
        if (g.length && (g.length >= max || f.i - g[g.length - 1].f > 0.4)) { grupos.push(g); g = []; }
        g.push(f);
        if (/[.!?]$/.test(f.p)) { grupos.push(g); g = []; }
      });
      if (g.length) grupos.push(g);
      const tam = (o.tamanho || 84) * U;
      const itens = grupos.map((gr) => {
        const box = el('div', { position: 'absolute', left: '50%', top: ((o.y == null ? 0.74 : o.y) * 100) + '%', width: '88%', transform: 'translate(-50%,-50%)', display: 'none', textAlign: 'center', fontSize: tam + 'px', fontWeight: 900, lineHeight: 1.1, textTransform: o.maiuscula === false ? 'none' : 'uppercase', textShadow: '0 ' + (4 * U) + 'px ' + (24 * U) + 'px rgba(0,0,0,.85), 0 0 ' + (4 * U) + 'px rgba(0,0,0,.9)', letterSpacing: '-0.01em' });
        const ws = gr.map((f) => {
          const sp = el('span', { display: 'inline-block', margin: '0 .14em' }, f.p);
          if (dest.has(norm(f.p))) Object.assign(sp.style, { color: tema.cor, fontStyle: 'italic', fontFamily: tema.fonteDestaque });
          box.appendChild(sp); return { f, sp };
        });
        camadaLegenda.appendChild(box);
        return { box, ws, ini: gr[0].i, fim: gr[gr.length - 1].f };
      });
      legendaObj = {
        fim: itens.length ? itens[itens.length - 1].fim : 0,
        atualizar(t) {
          itens.forEach((it) => {
            const on = t >= it.ini - 0.04 && t <= it.fim + 0.25;
            if (!on) { if (it.vis) { it.box.style.display = 'none'; it.vis = false; } return; }
            if (!it.vis) { it.box.style.display = 'block'; it.vis = true; }
            const q = (t - it.ini + 0.04) / 0.28, e = EASINGS.inOutMolaForte(q);
            it.box.style.opacity = clamp(q * 3).toFixed(3);
            it.box.style.transform = 'translate(-50%,-50%) translateY(' + ((1 - e) * 30 * U).toFixed(1) + 'px) scale(' + (0.9 + 0.1 * e).toFixed(3) + ')';
            it.ws.forEach(({ f, sp }) => {
              const atual = t >= f.i && t < f.f + 0.02, passou = t >= f.i;
              sp.style.opacity = passou ? 1 : 0.35;
              const pop = atual ? 1 + 0.12 * Math.sin(Math.PI * clamp((t - f.i) / Math.max(0.12, f.f - f.i))) : 1;
              sp.style.transform = 'scale(' + pop.toFixed(3) + ')';
            });
          });
        },
      };
      return legendaObj;
    };

    // ---------- filmagem (vídeo gravado na camada de baixo) ----------
    m.filmagem = function (o) {
      o = o || {};
      const inicio = o.inicio || 0;
      camadaFilme.style.display = 'block';
      const idx = m.filmagens.length;
      const wrap = el('div', { position: 'absolute', left: 0, top: 0, width: '100%', height: '100%', transformOrigin: '50% 50%', willChange: 'transform' });
      const vid = el('video'); vid.src = o.src; vid.muted = true; vid.playsInline = true; vid.preload = 'auto';
      Object.assign(vid.style, { position: 'absolute', left: 0, top: 0, width: '100%', height: '100%', objectFit: 'cover' });
      const img = el('img', { position: 'absolute', left: 0, top: 0, width: '100%', height: '100%', objectFit: 'cover', display: 'none' });
      wrap.append(vid, img); camadaFilme.appendChild(wrap);
      if (!RENDER) cargas.push(new Promise((r) => { vid.addEventListener('loadedmetadata', r, { once: true }); vid.addEventListener('error', r, { once: true }); }));
      const f = { src: o.src, inicio, el: wrap, video: vid, zooms: [], idx };
      f.zoom = function (t, escala, opc) {
        opc = opc || {};
        f.zooms.push({ t, escala, ate: opc.ate == null ? t + 1.2 : opc.ate, x: opc.x == null ? 0.5 : opc.x, y: opc.y == null ? 0.4 : opc.y });
        return f;
      };
      f.atualizar = function (t) {
        let sc = 1 + 0.03 * Math.min(t / Math.max(1, m.duracao || 10), 1), ox = 0.5, oy = 0.4;
        f.zooms.forEach((z) => {
          if (t < z.t || t > z.ate + 0.4) return;
          const k = t <= z.ate ? EASINGS.inOutMolaForte((t - z.t) / 0.3) : 1 - EASINGS.inOutMolaSuave((t - z.ate) / 0.4);
          sc *= 1 + (z.escala - 1) * k; ox = z.x; oy = z.y;
        });
        wrap.style.transformOrigin = (ox * 100) + '% ' + (oy * 100) + '%';
        wrap.style.transform = 'scale(' + sc.toFixed(4) + ')';
        const FF = global.__FILM_FRAMES && global.__FILM_FRAMES[idx];
        if (FF) {
          vid.style.display = 'none'; img.style.display = 'block';
          let url;
          if (FF.porTempo) url = FF.porTempo[Math.round(t * 1000)];
          else { const k = Math.min(FF.n || 1e9, Math.max(1, Math.round(t * FF.fps) + 1)); url = FF.dir + '/' + String(k).padStart(6, '0') + '.jpg'; }
          if (url && img._u !== url) { img._u = url; return new Promise((r) => { img.onload = r; img.onerror = r; img.src = 'file://' + url; }); }
        }
      };
      m.filmagens.push(f); filme = filme || f;
      return f;
    };

    m.audio = function (src, o) { const a = new Audio(src); a.preload = 'auto'; a.volume = (o && o.volume) || 1; audios.push(a); return a; };

    // ---------- desenhar(t): determinístico ----------
    m.desenhar = function (t) {
      tAtual = t;
      preparar();
      let camX = 0, camY = 0;
      cenas.forEach((s) => {
        if (s.idx > 0 && s.opts.transicao) {
          const e = EASINGS.inOutMola((t - (s.t0 - PRE)) / TR), d = DIR[s.opts.transicao] || DIR.direita;
          camX += d.x * e; camY += d.y * e;
        }
      });
      if (!m.filmagens.length || cfg.fundo) desenharFundo(t, camX, camY);
      else ctx.clearRect(0, 0, W, H);
      const pend = [];
      m.filmagens.forEach((f) => { const p = f.atualizar(t); if (p) pend.push(p); });
      cenas.forEach((s) => atualizarCena(s, t));
      if (legendaObj) legendaObj.atualizar(t);
      return pend.length ? Promise.all(pend) : Promise.resolve();
    };

    // ---------- prévia ao vivo ----------
    m.tocar = function () {
      if (RENDER) return m;
      let tocando = false, base = 0, rel0 = 0, gesto = false;
      m._barra = true; ajustarEscala();
      const barra = el('div', { position: 'fixed', left: 0, right: 0, bottom: 0, height: '56px', background: '#111', display: 'flex', alignItems: 'center', gap: '12px', padding: '0 16px', zIndex: 10, color: '#fff', font: '14px system-ui' });
      const bt = el('button', { width: '40px', height: '36px', cursor: 'pointer', fontSize: '16px' }, '▶');
      const rg = el('input', { flex: 1 }); rg.type = 'range'; rg.min = 0; rg.max = 1; rg.step = 0.01; rg.value = 0;
      const lb = el('span', { minWidth: '110px', textAlign: 'right', fontVariantNumeric: 'tabular-nums' }, '0.00 / 0.00');
      barra.append(bt, rg, lb); raiz.appendChild(barra);
      const dur = () => m.duracao || 1;
      const sinc = (t, play) => {
        m.filmagens.forEach((f) => { const v = f.video; v.muted = !gesto; const alvo = t + f.inicio; if (Math.abs(v.currentTime - alvo) > 0.3 || !play) { try { v.currentTime = alvo; } catch (e) {} } if (play && v.paused) v.play().catch(() => {}); if (!play && !v.paused) v.pause(); });
        audios.forEach((a) => { if (Math.abs(a.currentTime - t) > 0.3 || !play) { try { a.currentTime = t; } catch (e) {} } if (play && a.paused) a.play().catch(() => {}); if (!play && !a.paused) a.pause(); });
      };
      const mostrar = (t) => { rg.max = dur(); rg.value = t; lb.textContent = t.toFixed(2) + ' / ' + dur().toFixed(2); };
      function passo(now) {
        if (!tocando) return;
        let t = (now - rel0) / 1000 + base;
        if (t > dur()) { t = 0; base = 0; rel0 = now; sinc(0, true); }
        m.desenhar(t); mostrar(t); requestAnimationFrame(passo);
      }
      function play(v) {
        tocando = v; bt.textContent = v ? '❚❚' : '▶';
        if (v) { gesto = true; base = tAtual >= dur() - 0.05 ? 0 : tAtual; rel0 = performance.now(); sinc(base, true); requestAnimationFrame(passo); } else sinc(tAtual, false);
      }
      bt.onclick = () => play(!tocando);
      rg.oninput = () => { const t = parseFloat(rg.value); tAtual = t; base = t; rel0 = performance.now(); m.desenhar(t); mostrar(t); sinc(t, tocando); };
      addEventListener('keydown', (e) => { if (e.code === 'Space') { e.preventDefault(); play(!tocando); } });
      m.pronto.then(() => { m.desenhar(0); mostrar(0); });
      return m;
    };

    global.Motion.atual = m;
    return m;
  }

  global.Motion = { criar, easings: EASINGS, temas: TEMAS, atual: null };
})(typeof window !== 'undefined' ? window : globalThis);
