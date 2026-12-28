/**
 * Measures the game on the device it runs on and makes a report to send back.
 *
 *   import { installPerf } from './perf.js';
 *   installPerf({ canvas: renderer.domElement, name: 'My Game' }); // after the engine made its renderer
 *
 * Show or hide it with F3, four quick taps in the top left corner, or "?perf" in the address;
 * "?perf=20" also records 20 seconds at once. While it is hidden it measures nothing and costs nothing.
 * The report stays on the device until the person shares it. It is JSON in the same form as the Godot
 * version (ogs-godot, perf_overlay.gd). Works with any WebGL engine: it counts the draw calls itself.
 */
const FORMAT = 'ogs-perf 1';
/** WebGL draw functions: position of the vertex count and of the instance count in their arguments. */
const DRAW_FUNCTIONS = {
  drawArrays: [2], drawElements: [1], drawRangeElements: [3], drawArraysInstanced: [2, 3], drawElementsInstanced: [1, 4],
};
const DISPLAY_RATES = [30, 48, 50, 60, 72, 75, 90, 100, 120, 144, 165, 240];

const round = (value, digits = 0) => Math.round(value * 10 ** digits) / 10 ** digits;

export function installPerf({ canvas, name = document.title, seconds = 20 }) {
  const gl = canvas.getContext('webgl2') ?? canvas.getContext('webgl');
  const counted = { calls: 0, triangles: 0 };
  let device = {};
  let running = false;
  let shown = false;
  let request = 0;
  let last = 0;
  let smooth = 0;
  let nextText = 0;
  let recording = null;
  let report = null;

  navigator.userAgentData?.getHighEntropyValues?.(['model', 'platformVersion'])
    .then((values) => { device = values; }).catch(() => {});

  function countDrawCalls(on) {
    for (const [method, [vertices, instances]] of Object.entries(DRAW_FUNCTIONS)) {
      if (!gl?.[method]) continue;
      delete gl[method]; // back to the browser's own function
      if (!on) continue;
      const draw = gl[method];
      gl[method] = (...args) => {
        const copies = instances === undefined ? 1 : args[instances];
        counted.calls += 1;
        if (args[0] === gl.TRIANGLES) counted.triangles += (args[vertices] / 3) * copies;
        else if (args[0] > gl.TRIANGLES) counted.triangles += (args[vertices] - 2) * copies;
        return draw.apply(gl, args);
      };
    }
  }

  function update() {
    const on = shown || recording !== null;
    if (on === running) return;
    running = on;
    countDrawCalls(on);
    last = 0;
    if (on) request = requestAnimationFrame(tick);
    else cancelAnimationFrame(request);
  }

  function tick(now) {
    request = requestAnimationFrame(tick);
    const ms = now - last;
    if (last > 0) {
      smooth = smooth > 0 ? smooth + (ms - smooth) * 0.1 : ms;
      if (recording) {
        recording.ms.push(ms);
        recording.calls.push(counted.calls);
        recording.triangles.push(counted.triangles);
        recording.left -= ms;
        if (recording.left <= 0) finish();
      }
      if (shown && now > nextText) {
        nextText = now + 250;
        showText();
      }
    }
    last = now;
    counted.calls = 0;
    counted.triangles = 0;
  }
  // The browser stops a hidden page: the pause is not a slow frame.
  document.addEventListener('visibilitychange', () => { last = 0; });

  /** Measures for the given time and resolves with the report. */
  function record(time = seconds) {
    return new Promise((resolve) => {
      report = null;
      recording = { ms: [], calls: [], triangles: [], left: time * 1000, resolve };
      buttons.record.disabled = true;
      for (const button of [buttons.share, buttons.copy, buttons.save]) button.hidden = true;
      update();
    });
  }

  function finish() {
    const done = recording;
    recording = null;
    report = makeReport(done);
    buttons.record.disabled = false;
    buttons.share.hidden = !navigator.canShare?.({ files: [reportFile('txt')] });
    buttons.copy.hidden = false;
    buttons.save.hidden = false;
    nextText = 0;
    update();
    done.resolve(report);
  }

  function makeReport({ ms, calls, triangles }) {
    const missing = [];
    const sorted = [...ms].sort((a, b) => a - b);
    const at = (share) => round(sorted[Math.min(Math.floor(share * sorted.length), sorted.length - 1)], 2);
    const total = ms.reduce((sum, value) => sum + value, 0);
    const peak = (values) => ({
      average: round(values.reduce((sum, value) => sum + value, 0) / values.length), most: round(Math.max(...values)),
    });
    const heap = performance.memory?.usedJSHeapSize; // Chrome and Edge only; Safari and Firefox do not tell
    if (!heap) missing.push('memory (this browser does not tell)');
    if (!gl) missing.push('draw calls (not a WebGL game)');
    const gpuInfo = gl?.getExtension('WEBGL_debug_renderer_info');
    const files = [...performance.getEntriesByType('navigation'), ...performance.getEntriesByType('resource')];
    const fastest = 1000 / at(0.1);
    return {
      report: FORMAT,
      game: name,
      engine: gl ? gl.getParameter(gl.VERSION) : 'not WebGL',
      date: new Date().toISOString(),
      device: {
        system: navigator.userAgent,
        model: device.model || '',
        gpu: gl ? gl.getParameter(gpuInfo ? gpuInfo.UNMASKED_RENDERER_WEBGL : gl.RENDERER) : '',
        cores: navigator.hardwareConcurrency ?? null,
        // The browser does not tell the display's rate: this is the usual rate nearest to the fast frames.
        refresh_rate: DISPLAY_RATES.reduce((best, rate) => (Math.abs(rate - fastest) < Math.abs(best - fastest) ? rate : best)),
      },
      screen: {
        pixels: [canvas.width, canvas.height],
        page: [window.innerWidth, window.innerHeight],
        pixel_ratio: window.devicePixelRatio,
      },
      seconds: round(total / 1000, 2),
      frames: ms.length,
      fps_average: round((ms.length * 1000) / total, 1),
      frame_ms: { median: at(0.5), p95: at(0.95), p99: at(0.99), worst: at(1) },
      draw_calls: gl ? peak(calls) : null,
      triangles: gl ? peak(triangles) : null,
      memory_mb: heap ? round(heap / 1048576, 1) : null,
      download_mb: round(files.reduce((sum, file) => sum + (file.encodedBodySize || 0), 0) / 1048576, 2),
      not_available: missing,
    };
  }

  const reportText = () => JSON.stringify(report, null, 2);
  const reportFile = (type) => new File([reportText()], `perf-${report.date.replace(/[:.]/g, '-')}.${type}`,
    { type: type === 'txt' ? 'text/plain' : 'application/json' });

  // --- the panel ---
  const panel = document.createElement('div');
  Object.assign(panel.style, {
    position: 'fixed', zIndex: '2147483000', top: 'calc(env(safe-area-inset-top) + 8px)', right: 'calc(env(safe-area-inset-right) + 8px)',
    maxWidth: 'min(340px, 90vw)', padding: '10px 12px', borderRadius: '12px', background: 'rgba(10, 13, 22, 0.86)', color: '#fff',
    font: '14px/1.45 system-ui, sans-serif', whiteSpace: 'pre-line', display: 'none',
  });
  const text = panel.appendChild(document.createElement('div'));
  text.setAttribute('role', 'status');
  const row = panel.appendChild(document.createElement('div'));
  Object.assign(row.style, { display: 'flex', flexWrap: 'wrap', gap: '8px', marginTop: '8px' });
  const button = (label, action) => {
    const element = row.appendChild(document.createElement('button'));
    element.type = 'button';
    element.textContent = label;
    Object.assign(element.style, {
      minHeight: '44px', minWidth: '64px', padding: '0 14px', border: '0', borderRadius: '10px', background: '#3a59c7', color: '#fff', font: 'inherit',
    });
    element.addEventListener('click', () => { action(); element.blur(); });
    return element;
  };
  const buttons = {
    record: button(`Record ${seconds} s`, () => record()),
    share: button('Share', () => navigator.share({ files: [reportFile('txt')] }).catch(() => {})),
    copy: button('Copy', copy),
    save: button('Save', save),
    hide: button('Hide', () => show(false)),
  };
  for (const key of ['share', 'copy', 'save']) buttons[key].hidden = true;
  for (const type of ['pointerdown', 'pointermove', 'pointerup', 'touchstart']) {
    panel.addEventListener(type, (event) => event.stopPropagation()); // not a move in the game
  }
  document.body.appendChild(panel);

  function showText() {
    if (report && !recording) {
      const { frame_ms: frame, draw_calls: calls } = report;
      text.textContent = `${report.fps_average} fps on average, worst frame ${frame.worst} ms\n`
        + `95 % of the frames under ${frame.p95} ms\n${calls ? `up to ${calls.most} draw calls` : ''}`;
      return;
    }
    const heap = performance.memory?.usedJSHeapSize;
    text.textContent = `${round(1000 / smooth)} fps, ${smooth.toFixed(1)} ms\n${canvas.width} x ${canvas.height} pixels\n`
      + `${gl ? `${counted.calls} draw calls, ${round(counted.triangles / 1000, 1)}k triangles` : 'draw calls not available'}`
      + `${heap ? `\n${round(heap / 1048576)} MB of script memory` : ''}`
      + `${recording ? `\nrecording: ${Math.ceil(recording.left / 1000)} s` : ''}`;
  }

  async function copy() {
    try {
      await navigator.clipboard.writeText(reportText());
      text.textContent = 'Copied. Paste it into a message.';
      nextText = performance.now() + 2500;
    } catch { // no permission, for example inside a frame: show the text to copy by hand
      const area = panel.querySelector('textarea') ?? panel.insertBefore(document.createElement('textarea'), row);
      Object.assign(area.style, { width: '100%', height: '120px', marginTop: '8px', font: '11px monospace' });
      area.value = reportText();
      area.select();
    }
  }

  function save() {
    const link = document.createElement('a');
    link.href = URL.createObjectURL(reportFile('json'));
    link.download = `perf-${report.date.replace(/[:.]/g, '-')}.json`;
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 10000);
  }

  function show(on = true) {
    shown = on;
    panel.style.display = on ? 'block' : 'none';
    nextText = 0;
    update();
  }

  addEventListener('keydown', (event) => {
    if (event.code !== 'F3' || event.repeat) return;
    event.preventDefault();
    show(!shown);
  });
  let taps = 0;
  let lastTap = 0;
  addEventListener('pointerdown', (event) => {
    const inCorner = event.clientX < 90 && event.clientY < 90;
    taps = inCorner ? (event.timeStamp - lastTap < 500 ? taps + 1 : 1) : 0;
    lastTap = event.timeStamp;
    if (taps < 4) return;
    taps = 0;
    show(!shown);
  }, true);

  const wish = new URLSearchParams(location.search).get('perf');
  if (wish !== null) {
    show();
    if (Number(wish) > 0) record(Number(wish));
  }
  const perf = { show, record, report: () => report };
  window.__perf = perf; // read by the automated playtest (playtest.mjs --measure)
  return perf;
}
