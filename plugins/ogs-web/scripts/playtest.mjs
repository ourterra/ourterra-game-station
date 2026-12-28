#!/usr/bin/env node
/**
 * Automated browser playtest.
 *
 *   node playtest.mjs --dir dist [--keys "ArrowRight:900,Space:200"] [--expect-change]
 *   node playtest.mjs --url http://localhost:5173 --measure 5
 *
 * For each viewport it loads the game, records console errors and failed requests,
 * checks the screen is not blank, plays the key sequence (and a drag on phones),
 * takes screenshots and writes report.json. Exit 1 on any failure.
 * A Godot web export is detected by its loading bar, and the test waits until the game starts.
 * Needs Playwright in the project: npm i -D playwright && npx playwright install chromium
 */
import { createServer } from 'node:http';
import { createReadStream, existsSync, mkdirSync, statSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';

const HELP = `Options:
  --url URL            test a running server
  --dir FOLDER         serve a built game (dist, Godot web export)
  --out FOLDER         screenshots and report (default playtest-results)
  --keys LIST          "Key:ms,..." using KeyboardEvent codes, e.g. ArrowRight:800,Space:150
  --viewports LIST     desktop,phone (default both), or WIDTHxHEIGHT such as 320x180
  --expect-change      fail if window.__game.state() is unchanged after input
  --seconds N          frame-rate sample length (default 2)
  --measure N          record N seconds with the starters' measuring panel (perf.js) into report.json
  --load-timeout N     seconds to wait for a slow load or screenshot (default 60)
  --ignore REGEX       console messages to ignore
  --channel NAME       browser channel, e.g. chrome or msedge`;

function parseArgs(argv) {
  const options = { out: 'playtest-results', keys: '', viewports: 'desktop,phone', seconds: 2, loadTimeout: 60, expectChange: false };
  for (let i = 0; i < argv.length; i += 1) {
    const flag = argv[i];
    const value = () => argv[(i += 1)];
    if (flag === '--url') options.url = value();
    else if (flag === '--dir') options.dir = value();
    else if (flag === '--out') options.out = value();
    else if (flag === '--keys') options.keys = value();
    else if (flag === '--viewports') options.viewports = value();
    else if (flag === '--seconds') options.seconds = Number(value());
    else if (flag === '--measure') options.measure = Number(value());
    else if (flag === '--load-timeout') options.loadTimeout = Number(value());
    else if (flag === '--ignore') options.ignore = new RegExp(value());
    else if (flag === '--channel') options.channel = value();
    else if (flag === '--expect-change') options.expectChange = true;
    else throw new Error(`Unknown option ${flag}\n${HELP}`);
  }
  if (Boolean(options.url) === Boolean(options.dir)) throw new Error(`Give either --url or --dir.\n${HELP}`);
  return options;
}

function loadPlaywright() {
  const require = createRequire(path.join(process.cwd(), 'noop.js'));
  for (const name of ['playwright', 'playwright-core', process.env.PLAYWRIGHT_PATH].filter(Boolean)) {
    try {
      return require(name);
    } catch {
      // try the next name
    }
  }
  console.error('Playwright is not installed here: npm i -D playwright && npx playwright install chromium');
  process.exit(2);
}

const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css',
  '.json': 'application/json', '.wasm': 'application/wasm', '.pck': 'application/octet-stream',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.ico': 'image/x-icon',
  '.ogg': 'audio/ogg', '.mp3': 'audio/mpeg', '.wav': 'audio/wav', '.glb': 'model/gltf-binary', '.gltf': 'model/gltf+json',
  '.ktx2': 'image/ktx2', '.hdr': 'application/octet-stream', '.woff2': 'font/woff2',
};

function serve(folder) {
  const root = path.resolve(folder);
  if (!existsSync(path.join(root, 'index.html'))) throw new Error(`${folder} has no index.html`);
  const server = createServer((request, response) => {
    const pathname = decodeURIComponent(new URL(request.url, 'http://localhost').pathname);
    let file = path.join(root, pathname);
    if (file !== root && !file.startsWith(root + path.sep)) {
      response.writeHead(403).end();
      return;
    }
    if (existsSync(file) && statSync(file).isDirectory()) file = path.join(file, 'index.html');
    if (!existsSync(file)) {
      response.writeHead(pathname === '/favicon.ico' ? 204 : 404).end();
      return;
    }
    response.writeHead(200, { 'Content-Type': MIME[path.extname(file)] ?? 'application/octet-stream' });
    createReadStream(file).pipe(response);
  });
  return new Promise((resolve) => {
    server.listen(0, '127.0.0.1', () => resolve({ server, url: `http://127.0.0.1:${server.address().port}/` }));
  });
}

const VIEWPORTS = {
  desktop: { viewport: { width: 1280, height: 720 } },
  phone: { viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true },
};

function viewport(name) {
  const size = /^(\d+)x(\d+)$/.exec(name);
  if (size) return { viewport: { width: Number(size[1]), height: Number(size[2]) } };
  if (!VIEWPORTS[name]) throw new Error(`Unknown viewport ${name}`);
  return VIEWPORTS[name];
}

/** Share of pixels that differ from the most common colour; near zero means a blank screen. */
async function screenVariety(page, png) {
  return page.evaluate(async (data) => {
    const image = new Image();
    image.src = `data:image/png;base64,${data}`;
    await image.decode();
    const canvas = document.createElement('canvas');
    canvas.width = 160;
    canvas.height = 90;
    const context = canvas.getContext('2d');
    context.drawImage(image, 0, 0, 160, 90);
    const pixels = context.getImageData(0, 0, 160, 90).data;
    const counts = new Map();
    for (let i = 0; i < pixels.length; i += 4) {
      const key = ((pixels[i] >> 3) << 10) | ((pixels[i + 1] >> 3) << 5) | (pixels[i + 2] >> 3);
      counts.set(key, (counts.get(key) ?? 0) + 1);
    }
    return 1 - Math.max(...counts.values()) / (160 * 90);
  }, png.toString('base64'));
}

async function frameRate(page, seconds) {
  return page.evaluate((ms) => new Promise((resolve) => {
    let frames = 0;
    const start = performance.now();
    const tick = (now) => {
      frames += 1;
      if (now - start < ms) requestAnimationFrame(tick);
      else resolve(Math.round((frames * 1000) / (now - start)));
    };
    requestAnimationFrame(tick);
  }), seconds * 1000);
}

async function play(page, options, name) {
  for (const step of options.keys.split(',').filter(Boolean)) {
    const [key, ms] = step.split(':');
    await page.keyboard.down(key);
    await page.waitForTimeout(Number(ms ?? 200));
    await page.keyboard.up(key);
  }
  if (name === 'phone') {
    const { width, height } = page.viewportSize();
    await page.mouse.move(width * 0.5, height * 0.6);
    await page.mouse.down();
    await page.mouse.move(width * 0.85, height * 0.6, { steps: 5 });
    await page.waitForTimeout(700);
    await page.mouse.up();
  }
}

async function testViewport(browser, url, options, name) {
  const context = await browser.newContext(viewport(name));
  const page = await context.newPage();
  const problems = [];
  const ignored = (text) => options.ignore?.test(text);
  page.on('console', (message) => {
    if (message.type() === 'error' && !ignored(message.text())) problems.push(`console: ${message.text()}`);
  });
  page.on('pageerror', (error) => problems.push(`exception: ${error.message}`));
  page.on('requestfailed', (request) => problems.push(`request failed: ${request.url()}`));
  page.on('response', (response) => {
    if (response.status() >= 400 && !ignored(response.url())) problems.push(`HTTP ${response.status()}: ${response.url()}`);
  });

  const result = { viewport: name, problems, screenshots: [] };
  const timeout = options.loadTimeout * 1000;
  try {
    await page.goto(url, { waitUntil: 'load', timeout });
    // Godot's default web page shows #status-progress and removes it once the game runs.
    const started = Date.now();
    await page.waitForFunction(() => !document.getElementById('status-progress'), null, { timeout, polling: 500 })
      .catch(async () => {
        const notice = await page.evaluate(() => document.getElementById('status-notice')?.innerText ?? '');
        problems.push(`the game did not finish loading in ${options.loadTimeout} s ${notice}`.trim());
      });
    result.loadSeconds = Math.round((Date.now() - started) / 100) / 10;
    await page.waitForTimeout(1500);
    const shot = async (label) => {
      const file = path.join(options.out, `${name}-${label}.png`);
      const png = await page.screenshot({ path: file, timeout });
      result.screenshots.push(file);
      return png;
    };
    result.variety = Number((await screenVariety(page, await shot('start'))).toFixed(4));
    if (result.variety < 0.005) problems.push('the screen looks blank after loading');
    const state = () => page.evaluate(() => window.__game?.state?.() ?? null);
    result.before = await state();
    await play(page, options, name);
    result.after = await state();
    await shot('after-input');
    if (options.expectChange) {
      if (result.before === null) problems.push('window.__game.state() is missing');
      else if (JSON.stringify(result.before) === JSON.stringify(result.after)) problems.push('input changed nothing');
    }
    result.fps = await frameRate(page, options.seconds);
    if (options.measure) {
      result.perf = await page.evaluate((seconds) => window.__perf?.record(seconds) ?? null, options.measure);
      if (!result.perf) problems.push('window.__perf is missing: the game does not install perf.js');
      else if (result.perf.draw_calls?.most === 0) problems.push('the measuring panel counted no draw calls');
    }
  } catch (error) {
    problems.push(`test failed: ${error.message.split('\n')[0]}`);
  }
  await context.close();
  return result;
}

async function launch(chromium, channel) {
  const args = ['--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required', '--disable-background-networking'];
  if (channel) return chromium.launch({ channel, args });
  try {
    return await chromium.launch({ args });
  } catch {
    return chromium.launch({ channel: 'chrome', args });
  }
}

async function main() {
  const options = parseArgs(process.argv.slice(2));
  const viewports = options.viewports.split(',');
  viewports.forEach(viewport); // fail on a typo before the browser starts
  const { chromium } = loadPlaywright();
  mkdirSync(options.out, { recursive: true });
  const local = options.dir ? await serve(options.dir) : null;
  const browser = await launch(chromium, options.channel);
  const results = [];
  for (const name of viewports) {
    results.push(await testViewport(browser, options.url ?? local.url, options, name));
  }
  await browser.close();
  local?.server.close();
  writeFileSync(path.join(options.out, 'report.json'), JSON.stringify(results, null, 2));
  let failed = 0;
  for (const result of results) {
    failed += result.problems.length;
    console.log(`${result.viewport}: ${result.problems.length ? 'FAIL' : 'OK'} fps=${result.fps ?? '?'} `
      + `state ${JSON.stringify(result.before)} -> ${JSON.stringify(result.after)}`
      + (result.perf ? ` draw calls ${result.perf.draw_calls?.most ?? '?'} triangles ${result.perf.triangles?.most ?? '?'}` : ''));
    for (const problem of result.problems.slice(0, 20)) console.log(`  ${problem}`);
  }
  console.log(`Screenshots and report.json in ${options.out}. Frame rate from a headless browser is not device performance.`);
  process.exit(failed ? 1 : 0);
}

main().catch((error) => {
  console.error(error.message);
  process.exit(2);
});
