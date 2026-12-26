'use strict';
let last = performance.now(), acc = 0, frT = 0, frN = 0, lvl = 0, fail = 0; G.rt = .001;
// five presets. art direction stays, resolution, density and sampling change
const TIER = [
  { id: 'cinematic', scale: 1, detail: 1, grass: 15000, props: 230, far: 400, dpr: 2, shadow: true, sh: 2048, casc: 3, rays: true, taa: true, ao: true, patch: 256, flakes: 9000, lod: 2, pk: 1 },
  { id: 'ultra', scale: 1, detail: 1, grass: 10000, props: 200, far: 380, dpr: 1.75, shadow: true, sh: 2048, casc: 3, rays: true, taa: true, ao: true, patch: 224, flakes: 6000, lod: 1.5, pk: 1 },
  { id: 'high', scale: 1, detail: 1, grass: 6000, props: 165, far: 330, dpr: 1.7, shadow: true, sh: 1536, casc: 2, rays: true, taa: true, ao: true, patch: 176, flakes: 4200, lod: 1.15, pk: .9 },
  { id: 'quality', scale: 1, detail: 1, grass: 3400, props: 130, far: 280, dpr: 1.4, shadow: true, sh: 1024, casc: 2, rays: true, taa: true, ao: true, patch: 128, flakes: 2600, lod: .85, pk: .75 },
  { id: 'performance', scale: 1, detail: 0, grass: 1700, props: 95, far: 220, dpr: 1.05, shadow: true, sh: 1024, casc: 2, rays: false, taa: true, ao: false, patch: 88, flakes: 1300, lod: .6, pk: .55 },
  { id: 'fallback', scale: .82, detail: 0, grass: 900, props: 75, far: 180, dpr: .85, shadow: false, sh: 1024, casc: 2, rays: false, taa: false, ao: false, patch: 0, flakes: 700, lod: .45, pk: .4 }];
const touch = matchMedia('(pointer:coarse)').matches, START = touch ? 3 : 2; lvl = START;
function tier(i) { lvl = clamp(i, 0, 5); const t = TIER[lvl]; Object.assign(Q, t); partK = t.pk; gfxTune(); }
function applySet() { const s = META.set; AU.on = s.snd !== false; AU.mus = s.mus !== false; let q = s.q || 'auto'; if (q === 'low') q = s.q = 'performance'; const i = TIER.findIndex(t => t.id === q); tier(i >= 0 ? i : lvl); plusApply(); }
function placeHub() { const s = W.hub; if (!s) return; const l = hyp(s.x, s.z), ux = s.x / l, uz = s.z / l; P.x = s.x + ux * 3.4 + uz * .4; P.z = s.z + uz * 3.4 - ux * .4; P.y = gAt(P.x, P.z); P.yaw = Math.atan2(ux, uz) - .35; W.hubD = [ux, uz]; }
function toHub() { clearAll(); G.mode = 'hub'; G.phase = 'hub'; G.ring = null; G.day = 1; G.paused = false; G.isFinal = false; G.trial = null; FX.sat = 1.12; const wk = W.sites.filter(s => s.t === 'wick'); W.hub = wk.filter(s => s.b === 2)[0] || wk.sort((a, b) => Math.abs(hyp(a.x, a.z) - 190) - Math.abs(hyp(b.x, b.z) - 190))[0] || W.sites[1]; G.tod = .8; WE.b = -1; WE.snap = true; E.bio = [0, 0, 1, 0, 0]; cam.fov = 1; ui.hub(); }
function hubCam(dt) { const [ux, uz] = W.hubD, a = Math.sin(G.rt * .13) * .1, c = Math.cos(a), s = Math.sin(a), x = ux * c - uz * s, z = ux * s + uz * c, port = innerHeight > innerWidth, D = port ? 4.6 : 4.1; cam.fov = port ? .98 : .78; const p = [P.x + x * D, 0, P.z + z * D]; p[1] = Math.max(P.y + .75, gAt(p[0], p[2]) + .45); const sh = port ? 0 : 1.3; cam.p = [p[0], p[1], p[2]]; cam.t = [P.x + uz * sh, P.y + (port ? 1.2 : 1.55), P.z - ux * sh]; P.ph = 0; P.t += dt; P.mount = false; }
function frame(now) {
  requestAnimationFrame(frame); let rd = Math.min(.05, (now - last) / 1000); last = now; if (rd <= 0) return; if (fail > 4) return;
  try { step(rd); } catch (e) { fail++; console.error(e); }
  // adapt quality to the device
  frT += rd; frN++; if (frT > 2.5) { const ms = frT / frN * 1000; G.ms = ms; if ((META.set.q || 'auto') === 'auto' && !document.hidden && !window.NOADAPT) { if (ms > 27 && lvl < 5) tier(lvl + 1); else if (ms < 14 && lvl > 1 && !G.upd) { G.upd = 1; tier(lvl - 1); } } frT = frN = 0; }
}
function step(rd) {
  G.rt += rd; pollPad(rd); let dt = rd; if (G.stop > 0) { G.stop -= rd; dt = 0; } else if (G.slow > 0) { G.slow -= rd; dt *= G.ts; if (G.slow <= 0) G.ts = 1; } else G.ts = 1; dt *= S('spd') * DBG.spd; if (G.paused || Cine.on && !Cine.live) dt = 0; Haptic.tick(rd); G.dt = dt; G.hd = rd; G.t += dt; resize(); beginFrame();
  if (G.mode === 'run' && !G.paused) { if (dt > 0) { updPlayer(dt); if (G.mode === 'run') { for (const e of [...foes]) if (hyp(e.x - P.x, e.z - P.z) < 95 || e.dead) updFoe(e, dt); updShots(dt); updBodies(dt); updRun(dt); updPlusWorld(dt); moreTick(dt); } } updCam(rd); Tut.tick(dt); Cine.tick(rd); }
  if (G.mode === 'hub') hubCam(rd); if (G.lvFx && !G.paused) { G.lvFx = 0; burst(P.x, P.y + 1, P.z, 60, 7, EL.holy.c); wv(P.x, P.y + 1, P.z, .8); ringFx(P.x, P.z, 5, EL.holy.c, .8, 2); }
  updEnv(rd, P.x, P.z); if (G.phase === 'won') { G.tod = Math.max(.02, G.tod - rd * .35); } for (const w of waves) w.t += rd; while (waves.length && waves[waves.length - 1].t > waves[waves.length - 1].d) waves.pop(); G.shake = Math.max(0, G.shake - rd * 1.9);
  FX.ca = damp(FX.ca, 0 + (P.hp < P.max * .25 && G.mode === 'run' ? .008 * S('flash') : 0), 6, rd); FX.dmg = damp(FX.dmg, G.mode === 'run' && P.hp < P.max * .3 && P.st !== 'dead' ? .28 + Math.sin(G.rt * 5) * .12 : 0, 4, rd); FX.white = Math.max(0, FX.white - rd * 1.6); FX.black = Math.max(0, FX.black - rd * 1.3); FX.sat = damp(FX.sat, G.mode === 'run' && P.st === 'dead' ? .15 : G.slow > 0 && G.ts < .5 ? .7 : 1, 5, rd);
  setCam(); drawScene(G.mode === 'hub' ? rd : dt || .0001); if (G.mode === 'hub') FX.speed = 0; renderFrame(E, G.rt, G.paused ? 0 : G.mode === 'hub' ? rd : dt, G.ring, { x: P.x, y: P.y, z: P.z, push: P.mount ? 1.7 : .8, hub: G.mode === 'hub' }, W.star); updHud(rd); moreHud();
  AU.boss = damp(AU.boss, G.boss ? 1 : 0, 1, rd); AU.inten = damp(AU.inten, G.fight && G.mode === 'run' ? .8 : 0, .8, rd); AU.tick(); AU.air(G.paused ? .2 : hyp(WX.wx, WX.wz), WX.rain, 1);
}
document.addEventListener('visibilitychange', () => { last = performance.now(); if (document.hidden) { if (G.mode === 'run' && !G.paused && P.st !== 'dead' && G.phase !== 'won') { if (!G.boss) saveRun(); ui.pause(); } AU.c?.suspend?.(); } else if (AU.c) AU.c.resume(); });
(async () => {
  const bar = v => $('#bar').style.width = v * 100 + '%'; const nx = () => new Promise(r => setTimeout(r, 20));
  try { applySet(); Q.tex = lvl <= 1 ? 1024 : 512; bar(.04); await nx(); await loadAssets(v => bar(.05 + v * .7)); $('#loadt').textContent = 'Raising the forests'; await nx(); bakeImpostors(); bar(.82); $('#loadt').textContent = 'Carving the island'; await nx(); genWorld(20260); bar(.95); await nx(); newPlayer(META.pick); resize(); toHub(); bar(1); last = performance.now(); requestAnimationFrame(frame); unveil(); }
  catch (e) { console.error(e); $('#loadt').textContent = 'Something did not load. Check your connection and reopen the page.'; }
})();
// phones can drop the graphics context in the background: the run is saved, so start again cleanly
canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); fail = 9; setTimeout(() => location.reload(), 600); });
