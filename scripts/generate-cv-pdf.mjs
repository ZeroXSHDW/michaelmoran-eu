#!/usr/bin/env node

import puppeteer from 'puppeteer';
import { execFileSync } from 'child_process';
import { writeFileSync } from 'fs';
import { fileURLToPath } from 'url';
import { dirname, join } from 'path';
import { findBrowserExecutable } from './browser-utils.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

function getDeterministicPdfDate() {
  let date;
  if (process.env.SOURCE_DATE_EPOCH) {
    const epoch = Number(process.env.SOURCE_DATE_EPOCH);
    if (Number.isFinite(epoch)) date = new Date(epoch * 1000);
  }
  if (!date) {
    try {
      const raw = execFileSync(
        'git',
        ['log', '-1', '--format=%ct', '--', 'src/content.ts', 'src/pages/cv.astro', 'package.json'],
        { cwd: join(__dirname, '..'), encoding: 'utf8' }
      ).trim();
      const epoch = Number(raw);
      if (Number.isFinite(epoch) && epoch > 0) date = new Date(epoch * 1000);
    } catch {
      // Fall back to current time if git history is unavailable.
    }
  }
  date ??= new Date();
  const pad = (n) => String(n).padStart(2, '0');
  return (
    `D:${date.getUTCFullYear()}${pad(date.getUTCMonth() + 1)}${pad(date.getUTCDate())}` +
    `${pad(date.getUTCHours())}${pad(date.getUTCMinutes())}${pad(date.getUTCSeconds())}+00'00'`
  );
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
    const pdfBuffer = Buffer.from(
      await page.pdf({
        format: 'A4',
        printBackground: true,
        margin: {
          top: '20mm',
          right: '20mm',
          bottom: '20mm',
          left: '20mm'
        },
        displayHeaderFooter: false
      })
    );
    const pdfDate = getDeterministicPdfDate();
    const normalizedPdf = Buffer.from(
      pdfBuffer
        .toString('latin1')
        .replace(/\/(CreationDate|ModDate) \(([^)]+)\)/g, (full, kind, prev) =>
          prev.length === pdfDate.length ? `/${kind} (${pdfDate})` : full
        ),
      'latin1'
    );
    writeFileSync(outputPath, normalizedPdf);
    
    console.log(`✓ CV PDF generated at: ${outputPath}`);
  } catch (error) {
    console.error('Error generating PDF:', error);
    process.exit(1);
  } finally {
    await browser.close();
  }
}

generatePDF();