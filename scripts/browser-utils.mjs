import puppeteer from 'puppeteer';
import { spawn } from 'child_process';
import { existsSync, readdirSync } from 'fs';
import { createServer } from 'net';
import { homedir } from 'os';
import { dirname, join } from 'path';
import { fileURLToPath } from 'url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const repoRoot = join(__dirname, '..');

function collectPlaywrightCandidates(cacheRoot, preferFullBrowser) {
  const found = [];
  if (!existsSync(cacheRoot)) return found;
  const entries = readdirSync(cacheRoot).sort().reverse();
  for (const entry of entries) {
    if (entry.startsWith('chromium-')) {
      found.push(
        join(cacheRoot, entry, 'chrome-mac-arm64', 'Google Chrome for Testing.app', 'Contents', 'MacOS', 'Google Chrome for Testing'),
        join(cacheRoot, entry, 'chrome-mac-x64', 'Google Chrome for Testing.app', 'Contents', 'MacOS', 'Google Chrome for Testing'),
        join(cacheRoot, entry, 'chrome-mac', 'Chromium.app', 'Contents', 'MacOS', 'Chromium'),
        join(cacheRoot, entry, 'chrome-linux64', 'chrome'),
        join(cacheRoot, entry, 'chrome-linux', 'chrome'),
      );
    }
  }
  if (!preferFullBrowser) {
    for (const entry of entries) {
      if (entry.startsWith('chromium_headless_shell-')) {
        found.push(
          join(cacheRoot, entry, 'chrome-headless-shell-mac-arm64', 'chrome-headless-shell'),
          join(cacheRoot, entry, 'chrome-headless-shell-mac', 'chrome-headless-shell'),
          join(cacheRoot, entry, 'chrome-headless-shell-linux64', 'chrome-headless-shell'),
        );
      }
    }
  }
  return found;
}

export function findBrowserExecutable({ preferFullBrowser = false } = {}) {
  for (const envVar of ['PUPPETEER_EXECUTABLE_PATH', 'CHROME_PATH']) {
    const value = process.env[envVar];
    if (value && existsSync(value)) return value;
  }
  try {
    const defaultPath = puppeteer.executablePath();
    if (typeof defaultPath === 'string' && defaultPath && existsSync(defaultPath)) {
      return defaultPath;
    }
  } catch {
    // Ignore when Puppeteer browser cache has not been downloaded.
  }

  const candidates = [
    ...collectPlaywrightCandidates('/tmp/playwright-browsers', preferFullBrowser),
    ...collectPlaywrightCandidates(join(homedir(), 'Library', 'Caches', 'ms-playwright'), preferFullBrowser),
    ...collectPlaywrightCandidates(join(homedir(), '.cache', 'ms-playwright'), preferFullBrowser),
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Brave Browser.app/Contents/MacOS/Brave Browser',
    '/Applications/Chromium.app/Contents/MacOS/Chromium',
    '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
    '/usr/bin/google-chrome',
    '/usr/bin/chromium',
    '/usr/bin/chromium-browser',
  ];

  return candidates.find((candidate) => typeof candidate === 'string' && existsSync(candidate));
}

async function findAvailablePort(host = '127.0.0.1') {
  return new Promise((resolve, reject) => {
    const server = createServer();
    server.unref();
    server.on('error', reject);
    server.listen(0, host, () => {
      const address = server.address();
      const port = typeof address === 'object' && address ? address.port : 0;
      server.close((closeErr) => {
        if (closeErr) reject(closeErr);
        else resolve(port);
      });
    });
  });
}

async function isReachable(url) {
  try {
    const response = await fetch(url, { signal: AbortSignal.timeout(1000) });
    return response.status < 500;
  } catch {
    return false;
  }
}

export async function ensurePreviewServer({ host = '127.0.0.1', port } = {}) {
  const resolvedPort = port ?? (await findAvailablePort(host));
  const url = `http://${host}:${resolvedPort}`;

  const astroBin = join(repoRoot, 'node_modules', 'astro', 'bin', 'astro.mjs');
  const child = spawn(process.execPath, [astroBin, 'preview', '--host', host, '--port', String(resolvedPort), '--ignore-lock'], {
    cwd: repoRoot,
    stdio: ['ignore', 'pipe', 'pipe'],
  });

  let exited = false;
  let output = '';
  child.stdout.on('data', (chunk) => {
    output += chunk.toString();
  });
  child.stderr.on('data', (chunk) => {
    output += chunk.toString();
  });
  const closePromise = new Promise((resolve) => {
    child.once('close', () => {
      exited = true;
      resolve();
    });
  });

  const stop = async () => {
    if (exited) return;
    child.kill('SIGTERM');
    const closed = await Promise.race([
      closePromise.then(() => true),
      new Promise((resolve) => setTimeout(() => resolve(false), 3000)),
    ]);
    if (!closed && !exited) {
      child.kill('SIGKILL');
      await closePromise;
    }
  };

  const deadline = Date.now() + 15000;
  while (Date.now() < deadline) {
    if (exited) {
      throw new Error(`Preview server exited before becoming ready${output ? `: ${output.trim()}` : ''}`);
    }
    if (await isReachable(url)) {
      return { url, port: resolvedPort, stop };
    }
    await new Promise((resolve) => setTimeout(resolve, 200));
  }

  await stop();
  throw new Error(`Timed out waiting for preview server at ${url}`);
}
