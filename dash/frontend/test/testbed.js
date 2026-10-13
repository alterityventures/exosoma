/* Exosoma — Phone Testbed engine (local-first closed loop).
 *
 * Mirrors the Python loop in the browser so the SENSE→MODEL→REGULATE stack is
 * fully testable on a phone with no server:
 *
 *   SENSE    camera PPG (finger on lens) -> HR + HRV-RMSSD
 *   MODEL    SlidingModel (HRV/HR window -> band)
 *   REGULATE breath/binaural/bilateral/haptic/flash, auto-driven by band
 *
 * Local-first: all computation + state here. No cloud. The backend session
 * bridge is a later step; "Save session" currently logs to console + sessionStorage.
 */
'use strict';

/* ---------- helpers ---------- */
const $ = (id) => document.getElementById(id);
const log = (...a) => {
  const el = $('log');
  const line = `[${new Date().toTimeString().slice(0,8)}] ${a.join(' ')}`;
  el.innerHTML += `<div>${line}</div>`;
  while (el.children.length > 60) el.removeChild(el.firstChild);
};

const STAT = {
  setHR: v => $('sHR').textContent = v ?? '—',
  setHRV: v => $('sHRV').textContent = v ?? '—',
  setBand: v => $('sBand').textContent = v ?? '—',
  setLat: v => $('sLAT').textContent = v ?? '0',
  setQual: v => $('sQual').textContent = v ?? '—',
  setBreath: v => $('sBreath').textContent = v ?? '—',
  setRSA: v => $('sRSA').textContent = v ?? '—',
};

/* ---------- 1. CAMERA PPG ---------- */
const PPG = {
  video: null, canvas: null, ctx: null,
  running: false, rafId: null,
  win: [],            // red-channel intensity series (low-passed)
  rr: [],             // inter-beat intervals (ms)
  lastPeak: 0, lastPeakAt: null,
  tStart: 0,
  // signal-quality: how periodic the peaks look
  HRV_WIN: 20,

  async start() {
    if (this.running) return;
    if (!navigator.mediaDevices?.getUserMedia) {
      log('✗ Camera API not available — phone/HTTPS required'); return;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: { ideal: 'environment' }, width: 128, height: 128 },
        audio: false,
      });
      this.video = $('video');
      this.video.srcObject = stream;
      await this.video.play();
      this.canvas = document.createElement('canvas');
      this.canvas.width = 128; this.canvas.height = 128;
      this.ctx = this.canvas.getContext('2d');
      this.running = true;
      this.tStart = performance.now();
      $('camHint').textContent = 'Cover the lens with your finger — red channel only';
      $('camWrap').classList.add('capture');
      $('camStart').disabled = true; $('camStop').disabled = false;
      log('▶ Camera PPG on. Cover lens with a fingertip.');
      this._loop();
    } catch (e) {
      log('✗ Camera blocked:', e.name);
    }
  },
  stop() {
    this.running = false;
    if (this.video?.srcObject) this.video.srcObject.getTracks().forEach(t => t.stop());
    cancelAnimationFrame(this.rafId);
    $('camWrap').classList.remove('capture');
    $('camHint').textContent = 'Tap start, then cover the lens with a finger';
    $('camStart').disabled = false; $('camStop').disabled = true;
    log('■ Camera off');
  },
  _loop() {
    if (!this.running) return;
    this.rafId = requestAnimationFrame(() => this._loop());
    try {
      this.ctx.drawImage(this.video, 0, 0, 128, 128);
      const d = this.ctx.getImageData(0, 0, 128, 128).data;
      // mean red channel over center region (finger covers lens)
      let r = 0, n = 0;
      for (let i = 0; i < d.length; i += 4) { r += d[i]; n++; }
      this._feed(r / n);
    } catch (e) { /* ignore */ }
  },
  _feed(raw) {
    const now = performance.now();
    // 1) Heavy low-pass to kill sensor noise.
    const w = this.win;
    if (!w.length) w.push(raw);
    else w.push(0.92 * w[w.length-1] + 0.08 * raw);   // smoother LP (~0.5 Hz corner)
    if (w.length > 400) w.shift();

    // 2) Running baseline to remove the DC/red-channel drift from finger
    //    pressure changes. Baseline = slow EMA far behind the signal.
    const b = (this.baseline = this.baseline === undefined ? raw : 0.995 * this.baseline + 0.005 * raw);

    // 3) AC-coupled value (signal minus baseline) = true pulse ripple.
    const ac = w[w.length-1] - b;

    // Adaptive amplitude gate: only accept a beat when the ripple swings
    // above a threshold that tracks recent amplitude — rejects micro-wiggle.
    if (this.ampl === undefined) this.ampl = Math.abs(ac);
    else this.ampl = 0.95 * this.ampl + 0.05 * Math.abs(ac);
    const gate = Math.max(Math.abs(this.ampl) * 0.45, 0.5);

    // 4) Peak detect on the AC signal with threshold + refractory.
    //    Detect a rising edge crossing the gate (real beat onset).
    if (this._armed === undefined) this._armed = true;
    if (ac > gate && this._prevAC !== undefined && this._prevAC <= gate && this._armed) {
      if (this.lastPeakAt !== null) {
        const rrms = now - this.lastPeakAt;
        // physiological band + reject double-counted ~halves (anomalous)
        if (rrms > 300 && rrms < 2000) {
          this.rr.push(rrms);
          if (this.rr.length > this.HRV_WIN) this.rr.shift();
        }
      }
      this.lastPeakAt = now;
      this._armed = false;           // refractory until signal falls back below
    }
    if (ac < -gate) this._armed = true;   // re-arm after a real downstroke
    this._prevAC = ac;

    // throttle: update stats ~2Hz
    if (!this._lastStat || now - this._lastStat > 500) {
      this._lastStat = now;
      this._publishStats();
    }
  },
  // median-based RR sanity gate: drop intervals far from the running median
  _plausibleRR(rr) {
    const med = rr.slice().sort((a,b)=>a-b)[rr.length>>1] || rr[rr.length-1] || 900;
    return Math.abs(rr - med) / med < 0.35;   // within 35% of median
  },
  _publishStats() {
    // drop outlier intervals to kill the 65->140->65 bpm jumps
    this.rr = this.rr.filter(this._plausibleRR);
    const rr = this.rr;
    if (rr.length < 4) { STAT.setHR(null); STAT.setHRV(null); return; }
    const hr = 60000 / (rr[rr.length-1] || 1000);
    STAT.setHR(hr.toFixed(0));
    const diffs = [];
    for (let i = 1; i < rr.length; i++) diffs.push(rr[i]-rr[i-1]);
    if (!diffs.length) return;
    const rms = Math.sqrt(diffs.reduce((s,d)=>s+d*d,0) / diffs.length);
    STAT.setHRV(rms.toFixed(1));
    STAT.setLat(rr.length);
    MODEL.ingest({ hr: hr, hrv_rmssd: rms });
  },
};

/* ---------- 1b. CAMERA BREATH (chest-pointed) ---------- */
/* Same camera, different use: point the lens at the chest; a slow luminance
 * oscillation in the ROI tracks the respiratory cycle (~0.1-0.5 Hz). Keeps its
 * own video/canvas so it can run independently of the PPG finger-on-lens mode. */
const CAMBREATH = {
  video: null, canvas: null, ctx: null,
  running: false, rafId: null,
  win: [],             // luminance series (low-passed)
  breathRate: null, phaseAt: null, lastPeakAt: null,
  ROI_SCALE: 40,       // downscale for cheap mean
  BREATH_MIN_MS: 2000, BREATH_MAX_MS: 10000,  // 6-30 bpm
  async start() {
    if (this.running) return;
    if (!navigator.mediaDevices?.getUserMedia) { log('✗ Camera API unavailable'); return; }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: { ideal: 'environment' }, width: 160, height: 120 },
        audio: false,
      });
      this.video = $('breathVideo');   // hidden video reused for this mode
      this.video.srcObject = stream; await this.video.play();
      this.canvas = document.createElement('canvas');
      this.canvas.width = this.ROI_SCALE; this.canvas.height = this.ROI_SCALE;
      this.ctx = this.canvas.getContext('2d');
      this.running = true; this.lastPeakAt = null;
      $('breathHint').textContent = 'Point the lens at your chest/torso';
      log('🌬 Camera breath on. Point at chest.');
      this._loop();
    } catch (e) { log('✗ Breath camera blocked:', e.name); }
  },
  stop() {
    this.running = false;
    if (this.video?.srcObject) this.video.srcObject.getTracks().forEach(t => t.stop());
    cancelAnimationFrame(this.rafId);
    $('breathHint').textContent = 'Camera breath: point at chest';
    log('🌬 Camera breath off');
  },
  _loop() {
    if (!this.running) return;
    this.rafId = requestAnimationFrame(() => this._loop());
    try {
      this.ctx.drawImage(this.video, 0, 0, this.ROI_SCALE, this.ROI_SCALE);
      const d = this.ctx.getImageData(0, 0, this.ROI_SCALE, this.ROI_SCALE).data;
      // mean brightness (chest movement changes light on the shirt/body)
      let lum = 0, n = 0;
      for (let i = 0; i < d.length; i += 4) { lum += 0.3*d[i] + 0.59*d[i+1] + 0.11*d[i+2]; n++; }
      this._feed(lum / n);
    } catch (e) { /* ignore */ }
  },
  _feed(lum) {
    if (!this.win.length) this.win.push(lum);
    else this.win.push(0.85 * this.win[this.win.length-1] + 0.15 * lum);  // heavier LP
    if (this.win.length > 300) this.win.shift();
    // peak detect on the slow oscillation
    const now = performance.now();
    const w = this.win;
    if (w.length > 3) {
      const i = w.length - 1;
      if (w[i] < w[i-1] && w[i-1] > w[i-2]) {
        if (this.lastPeakAt !== null) {
          const periodMs = now - this.lastPeakAt;
          if (periodMs > this.BREATH_MIN_MS && periodMs < this.BREATH_MAX_MS) {
            this.breathRate = Math.round(60000 / periodMs);
          }
        }
        this.lastPeakAt = now;
      }
    }
    // throttle stat update ~1 Hz
    if (!this._lastStat || now - this._lastStat > 1000) {
      this._lastStat = now;
      STAT.setBreath(this.breathRate);
      if (this.breathRate) MODEL.ingestBreath(this.breathRate);
      RSA.update();
    }
  },
};

/* ---------- 1c. RSA / breath coherence (spontaneous breathing) ---------- */
/* RSA = HR rises on inhale, falls on exhale. Coherence 0-1 = R² of detrended
 * HR regressed on a cos+sin basis at the current breath frequency (phase-
 * invariant harmonic fit). A healthy parasympathetic response shows high RSA. */
const RSA = {
  WINDOW_S: 30,
  update() {
    const h = SESSION.history;
    const ageT0 = performance.now() - window._sessionStart; // age (ms) of ts=0
    // Gather paired (ts, hr) and (ts, breath_rate) within the window.
    const hrPts = [], brPts = [];
    for (const s of h) {
      const age = ageT0 - s.ts * 1000;
      if (age > this.WINDOW_S * 1000 || age < 0) continue;
      if (s.hr != null) hrPts.push({ t: s.ts, v: s.hr });
      if (s.breath_rate != null && s.breath_rate > 0) brPts.push({ t: s.ts, v: s.breath_rate });
    }
    if (hrPts.length < 12 || brPts.length < 3) { STAT.setRSA(null); return; }
    // Median breath rate (Hz), clamp to plausible 0.08–0.5 Hz (1.7–30 bpm).
    const rates = brPts.map(b => b.v / 60);
    const f = rates.slice().sort((a,b)=>a-b)[rates.length >> 1];
    if (!f || f < 0.08 || f > 0.5) { STAT.setRSA(null); return; }
    // Interpolate HR onto a uniform 2 Hz grid over the window.
    hrPts.sort((a,b)=>a.t-b.t);
    const t0 = hrPts[0].t, t1 = hrPts[hrPts.length-1].t;
    const grid = []; for (let t=t0; t<=t1; t+=0.5) grid.push(t);
    let j = 0; const hrGrid = [];
    for (const t of grid) {
      while (j < hrPts.length-2 && hrPts[j+1].t < t) j++;
      const a = hrPts[j], b = hrPts[j+1];
      const w = (b.t-a.t)===0 ? 0 : (t-a.t)/(b.t-a.t);
      hrGrid.push(a.v + w*(b.v-a.v));
    }
    if (hrGrid.length < 12) { STAT.setRSA(null); return; }
    // Detrend (linear).
    const n = hrGrid.length, ym = hrGrid.reduce((s,v)=>s+v,0)/n;
    let num=0, den=0;
    for (let i=0;i<n;i++){ num += (i-(n-1)/2)*(hrGrid[i]-ym); den += (i-(n-1)/2)**2; }
    const slope = den? num/den : 0;
    const det = hrGrid.map((v,i)=> v - (ym + slope*(i-(n-1)/2)));
    // Harmonic regression: det = a*cos(wt) + b*sin(wt) + err. R² = 1 - SSE/SST.
    const w = 2*Math.PI*f, tRef = grid[0];
    let aS=0, bS=0, cS=0, dS=0, eS=0;
    for (let i=0;i<n;i++){
      const c = Math.cos(w*(grid[i]-tRef)), s = Math.sin(w*(grid[i]-tRef)), v = det[i];
      aS+=c*c; bS+=c*s; cS+=s*s; dS+=c*v; eS+=s*v;
    }
    const A = (aS*cS - bS*bS);   // determinant (positive for a valid 2x2)
    const aCoef = (dS*cS - bS*eS)/A, bCoef = (aS*eS - bS*dS)/A; // least squares
    let sse=0, sst=0;
    for (let i=0;i<n;i++){
      const fit = aCoef*Math.cos(w*(grid[i]-tRef)) + bCoef*Math.sin(w*(grid[i]-tRef));
      sse += (det[i]-fit)**2; sst += det[i]**2;
    }
    const r2 = sst>1e-6 ? Math.max(0, Math.min(1, 1 - sse/sst)) : null;
    STAT.setRSA(r2==null? null : r2.toFixed(2));
  },
};


/* ---------- 1d. WEB BLUETOOTH H10 (strap → phone → central point) ---------- */
/* Path 1 capture: any Android/Chrome phone streams a Polar H10 directly via
 * Web Bluetooth (standard GATT 0x2A37 — no app, no SDK, no root). The phone
 * is a DUMB PIPE: parse HR + RR intervals, feed the local MODEL (same loop
 * as camera PPG), and relay raw frames over an authed WebSocket to the
 * central point. Feature extraction stays central, per the architecture. */
const WB_H10 = {
  device: null, server: null, char: null, running: false,
  ws: null, wsReady: false, framesSent: 0, deviceName: '',
  RR_WINDOW: 30, _rr: [], _lastRelay: 0,

  available() { return typeof navigator !== 'undefined' && !!navigator.bluetooth; },

  async start() {
    if (this.running) return;
    if (!this.available()) {
      log('✗ Web Bluetooth unavailable — Android Chrome + HTTPS required');
      return;
    }
    try {
      log('⌛ Requesting BLE device (pick your Polar H10)…');
      this.device = await navigator.bluetooth.requestDevice({
        filters: [{ namePrefix: 'Polar H10' }],
        optionalServices: ['heart_rate']
      });
      this.deviceName = this.device.name || 'h10';
      this.device.addEventListener('gattserverdisconnected', () => {
        log('✗ H10 disconnected'); this.running = false; this.wsReady = false;
      });
      log(`🔗 Connecting to ${this.deviceName}…`);
      this.server = await this.device.gatt.connect();
      const svc = await this.server.getPrimaryService('heart_rate');
      this.char = await svc.getCharacteristic('heart_rate_measurement');
      await this.char.startNotifications();
      this.char.addEventListener('characteristicvaluechanged', (e) => this._onHR(e));
      this.running = true;
      this._relayConnect();
      log(`ⓘ H10 live via Web Bluetooth (${this.deviceName})`);
    } catch (e) {
      log(`✗ H10 BLE error: ${e.message || e}`);
    }
  },

  stop() {
    this.running = false; this.wsReady = false;
    try { this.device?.gatt?.disconnect(); } catch (e) {}
    try { this.ws?.close(); } catch (e) {}
    this.ws = null;
    log('■ H10 BLE off');
  },

  // Standard Heart Rate Measurement parse (GATT spec 0x2A37):
  // flags byte 0: bit0=uint16 HR, bit4=RR-intervals-present.
  // RR values are uint16 in 1/1024s units.
  _firstHR: true,
  _onHR(event) {
    const dv = event.target.value;
    const flags = dv.getUint8(0);
    if (this._firstHR) { this._firstHR = false;
      log(`H10 raw first frame: flags=0x${flags.toString(16)} len=${dv.byteLength} hex=${Array.from(new Uint8Array(dv.buffer, dv.byteOffset, dv.byteLength)).map(b=>b.toString(16).padStart(2,'0')).join('')}`);
    }
    let idx = 1;
    let hr;
    if (flags & 0x01) { hr = dv.getUint16(idx, true); idx += 2; }
    else { hr = dv.getUint8(idx); idx += 1; }
    const rr_ms = [];
    if (flags & 0x10) {
      while (idx + 2 <= dv.byteLength) {
        const raw = dv.getUint16(idx, true);
        idx += 2;
        rr_ms.push(Math.round(raw / 1.024));
      }
    }
    // rolling RR history for RMSSD (same as the python adapters)
    for (const ms of rr_ms) {
      if (ms >= 250 && ms <= 2000) {
        this._rr.push(ms);
        if (this._rr.length > this.RR_WINDOW) this._rr.shift();
      }
    }
    // live stats: HR + sample count (RR beats seen) + HRV when computable
    const hrv = this._rmssd();
    STAT.setLat(this._rr.length);
    STAT.setHRV(hrv !== undefined ? hrv.toFixed(1) : null);
    // feed the SAME model pipeline camera PPG uses
    MODEL.ingest({ hr: hr, hrv_rmssd: hrv });
    // relay raw frame (device is dumb pipe; central does the rest)
    this._relay({ type: 'frame', device: 'h10-wb', ts: Date.now()/1000, hr: hr, rr_ms: rr_ms });
  },

  _rmssd() {
    if (this._rr.length < 2) return undefined;
    let s = 0;
    for (let i = 1; i < this._rr.length; i++) { const d = this._rr[i]-this._rr[i-1]; s += d*d; }
    return Math.sqrt(s / (this._rr.length-1));
  },

  _relayConnect() {
    const token = sessionStorage.getItem('exo_token');
    if (!token) { log('⚠ no auth token — relay off (login first); local loop still works'); return; }
    const base = apiBase().replace(/^http/, 'ws');
    try {
      this.ws = new WebSocket(`${base}/ws/relay?token=${encodeURIComponent(token)}&role=device`);
      this.ws.onopen = () => { this.wsReady = true; log('🛰 relay connected — frames streaming to central'); };
      this.ws.onclose = () => { this.wsReady = false;
        if (this.running) setTimeout(() => this._relayConnect(), 3000); };
      this.ws.onerror = () => { this.wsReady = false; };
    } catch (e) { log(`⚠ relay error: ${e.message}`); }
  },

  _relay(frame) {
    // throttle: at most ~2 frames/s to the relay (H10 notifies ~1/s anyway)
    const now = performance.now();
    if (now - this._lastRelay < 450) return;
    this._lastRelay = now;
    this.framesSent++;
    STAT.setHR(frame.hr);
    if (this.wsReady && this.ws?.readyState === 1) {
      try { this.ws.send(JSON.stringify(frame)); } catch (e) {}
    }
  },
};

const MODEL = {
  WINDOW: 12,
  buf: {},
  FEATURES: ['hr', 'hrv_rmssd', 'breath_rate'],
  HRV_HI: 38, HRV_LO: 22, HR_HI: 95,
  ingestBreath(r){ this.ingest({ breath_rate: r }); },
  ingest(m) {
    for (const f of this.FEATURES) {
      if (m[f] != null) {
        (this.buf[f] = this.buf[f] || []).push(m[f]);
        if (this.buf[f].length > this.WINDOW) this.buf[f].shift();
      }
    }
    const band = this.classify();
    STAT.setBand(band);
    REGULATE.onBand(band);
    return band;
  },
  med(f) { const a = this.buf[f]; return a && a.length ? a.slice().sort((x,y)=>x-y)[a.length>>1] : undefined; },
  classify() {
    const hrv = this.med('hrv_rmssd'), hr = this.med('hr');
    if (hrv==null) return 'settled';
    if (hrv < this.HRV_LO && hr > this.HR_HI) return 'dysregulated';
    if (hr > this.HR_HI) return 'activated';
    if (hrv >= this.HRV_HI) return 'settled';
    return 'settled';
  },
  reset() { this.buf = {}; },
};

/* ---------- 3. NARRATIVE (deterministic template, mirrors guarded narrator) ---------- */
const NARRATIVE = {
  lines: {
    settled: "This quiet space is yours. Let it hold you for a moment.",
    activated: "Let's slow the pace together. There is no deadline here.",
    dysregulated: "Take the next breath with me. There is no rush.",
  },
  say(band) {
    const line = this.lines[band] || this.lines.settled;
    $('narrative').textContent = line;
    log('narr:', line.slice(0,46));
  },
};

/* ---------- 4. OUTPUTS ---------- */
const REGULATE = {
  loopMode: false,
  lastBand: null,
  onBand(band) {
    if (band !== this.lastBand) {
      this.lastBand = band;
      NARRATIVE.say(band);
      if (this.loopMode) {
        // auto-actuate: dysregulated/activated -> breath+binaural; settled -> gentle
        if (band === 'dysregulated') { Breath.start(); Binaural.start(4); Haptic.tap(4); }
        else if (band === 'activated') { Breath.start(); Binaural.start(10); Haptic.tap(2); }
        else { Breath.stop(); Binaural.stop(); }
      }
    }
  },
};

/* Binaural beats via WebAudio (real two-tone stereo oscillator)
   2026-09-17: BEAT_PAIRS — near-unison consonant carriers whose DIFFERENCE
   is the brain-band target (output-modality-map.md addendum). One fused,
   gently wavering tone; the beat is the state we invite. */
const Binaural = {
  ctx: null, left: null, right: null, gain: null, running: false,
  carrier: 200,
  /* L/R carrier pairs; beat = R-L = brain-band target */
  BEAT_PAIRS: {
    schumann: [220.00, 227.83],   // 7.83 Hz
    alpha:    [220.00, 230.00],   // 10 Hz
    theta:    [192.00, 196.00],   // 4 Hz
    delta:    [128.00, 130.00],   // 2 Hz
  },
  freq() { return parseFloat($('bnFreq').value); },
  startPair(name, fadeS = 3) {
    const [l, r] = this.BEAT_PAIRS[name] || this.BEAT_PAIRS.alpha;
    const beat = r - l;
    if (this.running) return this.setPairFreqs(l, r);
    this.ctx = this.ctx || new (window.AudioContext || window.webkitAudioContext)();
    if (this.ctx.state === 'suspended') this.ctx.resume();
    this.left = this.ctx.createOscillator();
    this.right = this.ctx.createOscillator();
    this.gain = this.ctx.createGain();
    this.gain.gain.value = 0;            // fade in from silence — never a click
    this.left.frequency.value = l;
    this.right.frequency.value = r;
    const panL = this.ctx.createStereoPanner(); panL.pan.value = -1;
    const panR = this.ctx.createStereoPanner(); panR.pan.value = 1;
    this.left.connect(this.gain).connect(panL).connect(this.ctx.destination);
    this.right.connect(this.gain).connect(panR).connect(this.ctx.destination);
    this.left.start(); this.right.start(); this.running = true;
    this.gain.gain.linearRampToValueAtTime(0.05, this.ctx.currentTime + fadeS); // slow attack
    log(`🎧 Beat-pair "${name}": ${l}/${r} Hz — beat ${beat.toFixed(2)} Hz (near-unison, wavering)`);
  },
  setPairFreqs(l, r) {
    if (!this.running) return;
    // glide to the new pair — no restart, no click
    this.left.frequency.setTargetAtTime(l, this.ctx.currentTime, 0.5);
    this.right.frequency.setTargetAtTime(r, this.ctx.currentTime, 0.5);
    log(`🎧 glide to ${l}/${r} Hz (beat ${(r-l).toFixed(2)} Hz)`);
  },
  stop(fadeS = 3) { if (!this.running) return;
    // fade out, then stop — abrupt stop mid-wavering is its own dysregulator
    const t = this.ctx.currentTime;
    this.gain.gain.setValueAtTime(this.gain.gain.value, t);
    this.gain.gain.linearRampToValueAtTime(0.0001, t + fadeS);
    setTimeout(() => { try { this.left?.stop(); this.right?.stop(); } catch(e){} }, fadeS*1000 + 100);
    this.running = false; this.left=this.right=null; log('🎧 off (faded)');
  },
  /* legacy single-carrier API kept for the loop-mode auto-actuation */
  start(freq) {
    if (this.running) { this.setFreq(freq); return; }
    this.ctx = this.ctx || new (window.AudioContext || window.webkitAudioContext());
    if (this.ctx.state === 'suspended') this.ctx.resume();
    this.left = this.ctx.createOscillator();
    this.right = this.ctx.createOscillator();
    this.gain = this.ctx.createGain();
    this.gain.gain.value = 0.05;
    const panL = this.ctx.createStereoPanner(); panL.pan.value = -1;
    const panR = this.ctx.createStereoPanner(); panR.pan.value = 1;
    this.left.frequency.value = this.carrier;
    this.right.frequency.value = this.carrier + (freq ?? this.freq());
    this.left.connect(this.gain).connect(panL).connect(this.ctx.destination);
    this.right.connect(this.gain).connect(panR).connect(this.ctx.destination);
    this.left.start(); this.right.start(); this.running = true;
    log(`🎧 Binaural ${this.carrier}/${this.carrier+(freq??this.freq())}Hz beat ${freq??this.freq()}Hz`);
  },
  setFreq(freq) { if (this.running) this.right.frequency.value = this.carrier + freq; },
};

/* Bilateral visual: moving dot on canvas */
const Bilateral = {
  canvas: $('bilateralCanvas'), ctx: $('bilateralCanvas').getContext('2d'),
  running: false, rafId: null, x: 0, dir: 1,
  freq() { return parseFloat($('blFreq').value); },
  start() {
    $('pacerCanvas').style.display = 'none'; $('bilateralCanvas').style.display = 'block';
    if (this.running) return; this.running = true; this._loop(); log('⬒ bilateral on');
  },
  _loop() {
    if (!this.running) return;
    this.rafId = requestAnimationFrame(() => this._loop());
    const c = this.canvas, w = c.width, h = c.height;
    this.ctx.clearRect(0,0,w,h);
    const step = w * this.freq() / 60;   // px per frame ~60fps
    this.x += this.dir * step;
    if (this.x > w-20 || this.x < 20) this.dir *= -1;
    this.ctx.fillStyle = '#22d3ee';
    this.ctx.beginPath(); this.ctx.arc(this.x, h/2, 14, 0, Math.PI*2); this.ctx.fill();
  },
  stop(){ this.running=false; cancelAnimationFrame(this.rafId); this.ctx.clearRect(0,0,this.canvas.width,this.canvas.height); }
};

/* Haptic (phone vibration) */
const Haptic = {
  tap(msArr){
    if (navigator.vibrate) { navigator.vibrate(Array.isArray(msArr)?msArr:[msArr]); log(`📳 vibrate ${msArr}`); }
    else log('📳 vibration not supported here');
  },
};

/* Screen flash (visual entrainment; NOT auto-driven for safety) */
const Flash = {
  div: null, running: false, to: null,
  start(freq=1){
    this.div = document.createElement('div'); this.div.className='flash'; document.body.appendChild(this.div);
    this.running=true; this.freq=freq; this._tick(); log('⚡ screen flash on (photo-sensitive warning)');
  },
  _tick(){ if(!this.running) return; this.div.style.opacity = this.div.style.opacity==='0'?'1':'0';
    this.to = setTimeout(()=>this._tick(), 500/this.freq); },
  stop(){ this.running=false; clearTimeout(this.to); this.div?.remove(); }
};

/* Breath pacer: pulsing circle */
const Breath = {
  canvas: $('pacerCanvas'), ctx: $('pacerCanvas').getContext('2d'),
  running:false, t:0, rafId:null,
  start(){
    $('bilateralCanvas').style.display='none'; $('pacerCanvas').style.display='block';
    if(this.running) return; this.running=true; this.t=0; this._loop(); log('🌬 breath pacer');
  },
  _loop(){ if(!this.running)return; this.rafId=requestAnimationFrame(()=>this._loop()); this.t+=0.016;
    const c=this.canvas,w=c.width,h=c.height; this.ctx.clearRect(0,0,w,h);
    const phase=(Math.sin(this.t*2*Math.PI/4)+1)/2; // 4s cycle
    const r=20+phase*(h/2-30); this.ctx.fillStyle='#34d399';
    this.ctx.beginPath(); this.ctx.arc(w/2,h/2,r,0,Math.PI*2); this.ctx.fill();
  },
  stop(){ this.running=false; cancelAnimationFrame(this.rafId); this.ctx.clearRect(0,0,this.canvas.width,this.canvas.height); }
};

/* Session save: real labeled telemetry to the backend; local fallback. */
function apiBase(){
  // Allow an explicit override, else derive from the page origin so the
  // phone hits the same host+protocol it loaded the page from (LAN IP
  // changes shouldn't need re-setting localStorage on every device).
  const override = localStorage.getItem("EXO_API_BASE");
  if (override) return override.replace(/\/$/, "");
  if (location.hostname) return `${location.protocol}//${location.hostname}:8000`;
  return "http://127.0.0.1:8000";
}
// Rolling telemetry history for the session snapshot (HRV window + breath).
// _sessionStart uses performance.now()'s timebase (ms since page load), NOT
// Date.now() — mixing the two made every frame ts hugely negative and every
// phone save 422 on the backend's ts >= 0 validation.
const SESSION = {
  history: [],          // {ts, hr, hrv_rmssd, breath_rate, band}
  push(m) {
    if (!m) return;
    this.history.push({
      ts: (performance.now()-window._sessionStart)/1000,
      hr: m.hr, hrv_rmssd: m.hrv_rmssd, breath_rate: m.breath_rate,
      band: $('sBand').textContent || 'settled',
    });
    if (this.history.length > 2000) this.history.shift();  // cap memory
  },
  band() { return $('sBand').textContent || 'settled'; },
  selfReport() {
    // Prompt user for a self-report label at save time (the ground-truth).
    return window.prompt('How did that session feel?  (settled / activated / dysregulated — or your words)', '') || '';
  },
};
// wire telemetry capture into the model
const _ingestOrig = MODEL.ingest;
MODEL.ingest = function(m){ const r = _ingestOrig.call(this, m); SESSION.push(m); return r; };

async function saveSession(){
  const payload = {
    started_at: window._sessionEpoch? window._sessionEpoch/1000 : (Date.now()-30000)/1000,
    ended_at: Date.now()/1000,
    source: 'phone-testbed',
    band: SESSION.band(),
    narrative: $('narrative').textContent || '',
    self_report: SESSION.selfReport(),
    frames: SESSION.history.map(f => ({ ts: f.ts, hr: f.hr, hrv_rmssd: f.hrv_rmssd })),
  };
  const token = sessionStorage.getItem('exo_token');
  try {
    if (token) {
      const r = await fetch(`${apiBase()}/sessions`, {
        method:'POST', headers:{'Content-Type':'application/json','Authorization':'Bearer '+token},
        body: JSON.stringify(payload),
      });
      if (!r.ok) throw new Error('HTTP '+r.status);
      const j = await r.json();
      log(`💾 saved to backend: ${j.session_id} (${payload.frames.length} frames, "${payload.self_report}")`);
      return;
    }
    throw new Error('no token');
  } catch(e){
    log(`⚠ save failed (${e.message}) — saved locally`);
    const all = JSON.parse(sessionStorage.getItem('exo-sessions')||'[]');
    all.push(payload); sessionStorage.setItem('exo-sessions', JSON.stringify(all));
    log(`💾 local session #${all.length}`);
  }
}
// Session epoch (Date.now() base) for backend started_at/ended_at, and the
// performance.now() t0 for frame timestamps — two different clocks, kept
// explicitly apart so ts stays in [0, session length] seconds.
window._sessionEpoch = Date.now();
window._sessionStart = performance.now();

/* ---------- wiring ---------- */
window.addEventListener('keydown', e=>{ if(e.key==='Escape'){ PPG.stop(); CAMBREATH.stop(); Bilateral.stop(); Breath.stop(); Binaural.stop(); Flash.stop(); }});
document.addEventListener('DOMContentLoaded', () => {
  // Responsive canvases: back the store to the element's on-screen size so
  // drawing coordinates match CSS pixels on any phone (and on DPR>1 screens).
  for (const c of [$('bilateralCanvas'), $('pacerCanvas')]) {
    if (!c) continue;
    const dpr = window.devicePixelRatio || 1;
    const fit = () => {
      const w = c.clientWidth || c.parentElement.clientWidth || 300;
      const h = c.clientHeight || 120;
      c.width = Math.round(w * dpr);
      c.height = Math.round(h * dpr);
      c.getContext('2d').setTransform(dpr, 0, 0, dpr, 0, 0);
    };
    fit();
    window.addEventListener('resize', fit);
  }
  $('camStart').onclick = () => PPG.start();
  $('camStop').onclick = () => PPG.stop();
  $('h10Start').onclick = async () => {
    $('h10Start').disabled = true;
    await WB_H10.start();
    if (WB_H10.running) {
      $('h10Start').disabled = true; $('h10Stop').disabled = false;
      $('h10Pill').style.display = 'inline-block';
      setInterval(() => { $('h10Pill').textContent = `frames: ${WB_H10.framesSent}${WB_H10.wsReady ? ' ⇄' : ''}`; }, 2000);
    } else { $('h10Start').disabled = false; }
  };
  $('h10Stop').onclick = () => {
    WB_H10.stop(); $('h10Start').disabled = false; $('h10Stop').disabled = true;
    $('h10Pill').style.display = 'none';
  };
  $('breathCamStart').onclick = function(){ CAMBREATH.running ? CAMBREATH.stop() : CAMBREATH.start(); };
  $('bnStart').onclick = function(){ this.textContent==='🎧 Binaural' ? (Binaural.start(), this.textContent='🎧 Stop') : (Binaural.stop(), this.textContent='🎧 Binaural'); };
  $('bnPair').onclick = function(){
    if (this.textContent === '🎵 Beat-pairs') {
      Binaural.startPair($('bnPairName').value);
      this.textContent = '🎵 Stop';
    } else {
      Binaural.stop();
      this.textContent = '🎵 Beat-pairs';
    }
  };
  $('blStart').onclick = function(){ this.textContent==='⬒ Bilateral visual' ? (Bilateral.start(), this.textContent='⬒ Stop') : (Bilateral.stop(), this.textContent='⬒ Bilateral visual'); };
  $('vibBtn').onclick = () => Haptic.tap([120,60,120]);
  $('flashBtn').onclick = function(){ Flash.running ? Flash.stop() : Flash.start(1); };
  $('breathBtn').onclick = function(){ Breath.running ? Breath.stop() : Breath.start(); };
  $('loopBtn').onclick = function(){ REGULATE.loopMode=!REGULATE.loopMode;
    this.textContent = REGULATE.loopMode?'■ Stop loop':'▶ Run loop';
    this.classList.toggle('off',REGULATE.loopMode);
    $('sessionInfo').textContent = REGULATE.loopMode?'Loop auto-actuates on state.':'Not auto-actuating.';
  };
  $('calmBtn').onclick = () => { PPG._publishStats = function(){}; MODEL.reset(); STAT.setBand('settled'); REGULATE.lastBand='settled'; NARRATIVE.say('settled'); log('😌 manual: settled'); };
  $('stressBtn').onclick = () => { STAT.setBand('activated'); REGULATE.lastBand='activated'; NARRATIVE.say('activated'); log('😰 manual: activated'); };
  $('saveBtn').onclick = saveSession;
  log('Exosoma testbed ready. Phone/HTTPS needed for camera+vibration.');
});
