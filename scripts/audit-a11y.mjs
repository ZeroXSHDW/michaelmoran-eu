import { AxePuppeteer } from '@axe-core/puppeteer';
import puppeteer from 'puppeteer';
import { ensurePreviewServer, findBrowserExecutable } from './browser-utils.mjs';

const urls = ['/', '/cv'];
const themes = ['light', 'dark'];
const { url: baseUrl, stop: stopPreviewServer } = await ensurePreviewServer();
const executablePath = findBrowserExecutable();
const browser = await puppeteer.launch({
  headless: true,
  ...(executablePath ? { executablePath } : {}),
  args: ['--no-sandbox', '--disable-setuid-sandbox'],
});
let hasViolations = false;

try {
  for (const theme of themes) {
    const page = await browser.newPage();
    try {
      await page.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: theme }]);
      await page.evaluateOnNewDocument((selectedTheme) => {
        try {
          localStorage.setItem('theme', selectedTheme);
        } catch {
          // Ignore storage restrictions on non-HTTP origins.
        }
      }, theme);

      for (const url of urls) {
        await page.goto(`${baseUrl}${url}`, { waitUntil: 'networkidle0' });
        const results = await new AxePuppeteer(page).analyze();

        const violations = results.violations.filter(v => v.impact === 'critical' || v.impact === 'serious');
        if (violations.length > 0) {
          console.error(`\n❌ ${url} [${theme}] - ${violations.length} serious/critical violations:`);
          for (const v of violations) {
            console.error(`  [${v.impact}] ${v.id}: ${v.help}`);
            for (const node of v.nodes.slice(0, 3)) {
              console.error(`    → ${node.html}`);
            }
          }
          hasViolations = true;
        } else {
          console.log(`✅ ${url} [${theme}] - No serious violations`);
        }
      }
    } finally {
      await page.close();
    }
  }
} finally {
  await browser.close();
  await stopPreviewServer();
}

process.exit(hasViolations ? 1 : 0);