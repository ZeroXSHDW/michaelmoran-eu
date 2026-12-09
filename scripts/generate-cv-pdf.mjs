#!/usr/bin/env node

import puppeteer from 'puppeteer';
import { existsSync, readdirSync } from 'fs';
import { homedir } from 'os';
import { fileURLToPath } from 'url';
import { dirname, join } from 'path';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

function findBrowserExecutable() {
  if (process.env.PUPPETEER_EXECUTABLE_PATH && existsSync(process.env.PUPPETEER_EXECUTABLE_PATH)) {
    return process.env.PUPPETEER_EXECUTABLE_PATH;
  }
  try {
    const defaultPath = puppeteer.executablePath();
    if (typeof defaultPath === 'string' && defaultPath && existsSync(defaultPath)) return defaultPath;
  } catch {
    // Ignore when Puppeteer cache has not been downloaded.
  }
  const candidates = [
    '/Applications/Brave Browser.app/Contents/MacOS/Brave Browser',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Chromium.app/Contents/MacOS/Chromium',
    '/usr/bin/chromium',
    '/usr/bin/chromium-browser',
    '/usr/bin/google-chrome',
  ];
  const pwRoot = join(homedir(), 'Library', 'Caches', 'ms-playwright');
  if (existsSync(pwRoot)) {
    for (const entry of readdirSync(pwRoot).sort().reverse()) {
      if (entry.startsWith('chromium-')) {
        candidates.push(join(pwRoot, entry, 'chrome-mac-arm64', 'Google Chrome for Testing.app', 'Contents', 'MacOS', 'Google Chrome for Testing'));
        candidates.push(join(pwRoot, entry, 'chrome-mac', 'Chromium.app', 'Contents', 'MacOS', 'Chromium'));
      }
      if (entry.startsWith('chromium_headless_shell-')) {
        candidates.push(join(pwRoot, entry, 'chrome-headless-shell-mac-arm64', 'chrome-headless-shell'));
        candidates.push(join(pwRoot, entry, 'chrome-headless-shell-mac', 'chrome-headless-shell'));
      }
    }
  }
  return candidates.find((candidate) => typeof candidate === 'string' && existsSync(candidate));
}

async function generatePDF() {
  const executablePath = findBrowserExecutable();
  const browser = await puppeteer.launch({ 
    headless: true,
    ...(executablePath ? { executablePath } : {}),
    args: ['--no-sandbox', '--disable-setuid-sandbox']
  });
  
  try {
    const page = await browser.newPage();
    
    // Load the built CV page
    const cvPath = join(__dirname, '..', 'dist', 'cv', 'index.html');
    const fileUrl = `file://${cvPath}`;
    
    await page.goto(fileUrl, { waitUntil: 'networkidle0' });
    
    // Wait for fonts to load
    await page.evaluateHandle('document.fonts.ready');
    
    // Generate PDF
    const outputPath = join(__dirname, '..', 'public', 'cv', 'michael-moran-cv.pdf');
    
    await page.pdf({
      path: outputPath,
      format: 'A4',
      printBackground: true,
      margin: {
        top: '20mm',
        right: '20mm',
        bottom: '20mm',
        left: '20mm'
      },
      displayHeaderFooter: false
    });
    
    console.log(`✓ CV PDF generated at: ${outputPath}`);
  } catch (error) {
    console.error('Error generating PDF:', error);
    process.exit(1);
  } finally {
    await browser.close();
  }
}

generatePDF();