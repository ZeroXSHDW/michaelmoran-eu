import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

describe('Page Integration Tests', () => {
  const pagesDir = path.join(__dirname, '..', 'src', 'pages');

  it('should have index.astro page', () => {
    const indexPath = path.join(pagesDir, 'index.astro');
    assert.ok(fs.existsSync(indexPath), 'index.astro should exist');
  });

  it('should have 404.astro page', () => {
    const notFoundPath = path.join(pagesDir, '404.astro');
    assert.ok(fs.existsSync(notFoundPath), '404.astro should exist');
  });

  it('should have cv.astro page', () => {
    const cvPath = path.join(pagesDir, 'cv.astro');
    assert.ok(fs.existsSync(cvPath), 'cv.astro should exist');
  });

  it('index.astro should have valid Astro frontmatter', () => {
    const indexPath = path.join(pagesDir, 'index.astro');
    const content = fs.readFileSync(indexPath, 'utf-8');
    assert.ok(content.includes('---'), 'index.astro should have frontmatter');
    assert.ok(content.includes('import'), 'index.astro should import components');
  });

  it('404.astro should have valid Astro frontmatter', () => {
    const notFoundPath = path.join(pagesDir, '404.astro');
    const content = fs.readFileSync(notFoundPath, 'utf-8');
    assert.ok(content.includes('---'), '404.astro should have frontmatter');
  });

  it('cv.astro should have valid Astro frontmatter', () => {
    const cvPath = path.join(pagesDir, 'cv.astro');
    const content = fs.readFileSync(cvPath, 'utf-8');
    assert.ok(content.includes('---'), 'cv.astro should have frontmatter');
  });

  it('pages directory should exist', () => {
    assert.ok(fs.existsSync(pagesDir), 'src/pages directory should exist');
    const entries = fs.readdirSync(pagesDir);
    assert.ok(entries.length > 0, 'pages directory should have files');
  });

  it('each page file should be valid TypeScript/Astro', () => {
    const pages = fs.readdirSync(pagesDir).filter(f => f.endsWith('.astro'));
    pages.forEach(page => {
      const content = fs.readFileSync(path.join(pagesDir, page), 'utf-8');
      // Basic validation: file should have some content
      assert.ok(content.length > 0, `${page} should not be empty`);
    });
  });
});

describe('Layout Integration Tests', () => {
  const layoutsDir = path.join(__dirname, '..', 'src', 'layouts');

  it('should have Layout.astro', () => {
    const layoutPath = path.join(layoutsDir, 'Layout.astro');
    assert.ok(fs.existsSync(layoutPath), 'Layout.astro should exist');
  });

  it('Layout.astro should have HTML structure', () => {
    const layoutPath = path.join(layoutsDir, 'Layout.astro');
    const content = fs.readFileSync(layoutPath, 'utf-8');
    assert.ok(content.includes('<html'), 'Layout should have html tag');
    assert.ok(content.includes('<head'), 'Layout should have head tag');
    assert.ok(content.includes('<body'), 'Layout should have body tag');
  });

  it('Layout.astro should include head element', () => {
    const layoutPath = path.join(layoutsDir, 'Layout.astro');
    const content = fs.readFileSync(layoutPath, 'utf-8');
    // Check for head element or Astro head component
    assert.ok(content.includes('<Head') || content.includes('<head'), 'Layout should have head component');
  });
});

describe('Component Integration Tests', () => {
  const componentsDir = path.join(__dirname, '..', 'src', 'components');

  it('components directory should exist', () => {
    assert.ok(fs.existsSync(componentsDir), 'src/components directory should exist');
  });

  it('should have Footer component', () => {
    const footerPath = path.join(componentsDir, 'Footer.astro');
    assert.ok(fs.existsSync(footerPath), 'Footer.astro should exist');
  });

  it('should have DarkModeToggle component', () => {
    const togglePath = path.join(componentsDir, 'DarkModeToggle.astro');
    assert.ok(fs.existsSync(togglePath), 'DarkModeToggle.astro should exist');
  });

  it('each component should be valid Astro files', () => {
    const components = fs.readdirSync(componentsDir).filter(f => f.endsWith('.astro'));
    components.forEach(component => {
      const content = fs.readFileSync(path.join(componentsDir, component), 'utf-8');
      assert.ok(content.length > 0, `${component} should not be empty`);
    });
  });

  it('all components should have consistent naming pattern', () => {
    const components = fs.readdirSync(componentsDir).filter(f => f.endsWith('.astro'));
    components.forEach(component => {
      // PascalCase naming pattern: ComponentName.astro
      const nameWithoutExt = component.replace('.astro', '');
      const pascalCasePattern = /^[A-Z][a-zA-Z0-9]*$/;
      assert.ok(pascalCasePattern.test(nameWithoutExt), 
        `${component} should use PascalCase naming`);
    });
  });
});

describe('Content Module Integration Tests', () => {
  it('source/content.ts should exist', () => {
    const contentPath = path.join(__dirname, '..', 'src', 'content.ts');
    assert.ok(fs.existsSync(contentPath), 'src/content.ts should exist');
    const content = fs.readFileSync(contentPath, 'utf-8');
    assert.ok(content.includes('export'), 'content.ts should export content');
  });

  it('source/content-schema.ts should exist', () => {
    const schemaPath = path.join(__dirname, '..', 'src', 'content-schema.ts');
    assert.ok(fs.existsSync(schemaPath), 'src/content-schema.ts should exist');
    const schema = fs.readFileSync(schemaPath, 'utf-8');
    assert.ok(schema.includes('z.'), 'content-schema.ts should use Zod');
  });
});

describe('Static Asset Integration Tests', () => {
  const publicDir = path.join(__dirname, '..', 'public');

  it('public directory should exist', () => {
    assert.ok(fs.existsSync(publicDir), 'public directory should exist');
  });

  it('should have images directory', () => {
    const imagesDir = path.join(publicDir, 'images');
    assert.ok(fs.existsSync(imagesDir), 'public/images directory should exist');
  });

  it('should have logo files', () => {
    const logosDir = path.join(publicDir, 'images', 'logos');
    if (fs.existsSync(logosDir)) {
      const logos = fs.readdirSync(logosDir);
      assert.ok(logos.length > 0, 'logos directory should have at least one file');
    }
  });

  it('should have OG image', () => {
    const ogImagePath = path.join(publicDir, 'images', 'og-image.svg');
    assert.ok(fs.existsSync(ogImagePath), 'og-image.svg should exist');
  });

  it('should serve valid self-hosted WOFF2 fonts with URL-safe filenames', () => {
    const fontsDir = path.join(publicDir, 'fonts');
    assert.ok(fs.existsSync(fontsDir), 'public/fonts directory should exist');

    const referencedFonts = new Set();
    const layoutContent = fs.readFileSync(path.join(__dirname, '..', 'src', 'layouts', 'Layout.astro'), 'utf-8');
    const srcCss = fs.readFileSync(path.join(__dirname, '..', 'src', 'styles', 'global.css'), 'utf-8');
    const publicCss = fs.readFileSync(path.join(publicDir, 'styles', 'global.css'), 'utf-8');
    assert.strictEqual(srcCss, publicCss, 'src/styles/global.css and public/styles/global.css must stay in sync');

    for (const source of [layoutContent, publicCss]) {
      for (const match of source.matchAll(/\/fonts\/([^'")\s]+\.woff2)/g)) {
        referencedFonts.add(match[1]);
      }
    }

    assert.ok(referencedFonts.size >= 3, 'Expected Fraunces, Inter, and JetBrains Mono font references');
    for (const fontFile of referencedFonts) {
      assert.ok(!/[\[\]\s]/.test(fontFile), `Font filename should avoid brackets/spaces: ${fontFile}`);
      const fullPath = path.join(fontsDir, fontFile);
      assert.ok(fs.existsSync(fullPath), `Referenced font should exist: ${fontFile}`);
      const buf = fs.readFileSync(fullPath);
      assert.strictEqual(buf.subarray(0, 4).toString('ascii'), 'wOF2', `${fontFile} must be a valid WOFF2 binary`);
      assert.ok(buf.length < 150 * 1024, `${fontFile} should remain a lean Latin WOFF2 subset (<150 KB)`);
    }
  });
});

describe('Build Output Integration Tests', () => {
  it('package.json should have build script', () => {
    const packageJsonPath = path.join(__dirname, '..', 'package.json');
    const packageJson = JSON.parse(fs.readFileSync(packageJsonPath, 'utf-8'));
    assert.ok(packageJson.scripts?.build, 'package.json should have build script');
  });

  it('package.json should have dev script', () => {
    const packageJsonPath = path.join(__dirname, '..', 'package.json');
    const packageJson = JSON.parse(fs.readFileSync(packageJsonPath, 'utf-8'));
    assert.ok(packageJson.scripts?.dev, 'package.json should have dev script');
  });

  it('package.json should have preview script', () => {
    const packageJsonPath = path.join(__dirname, '..', 'package.json');
    const packageJson = JSON.parse(fs.readFileSync(packageJsonPath, 'utf-8'));
    assert.ok(packageJson.scripts?.preview, 'package.json should have preview script');
  });

  it('astro.config.mjs or astro.config.js or astro.config.ts should exist', () => {
    const astroConfigMjs = path.join(__dirname, '..', 'astro.config.mjs');
    const astroConfigJs = path.join(__dirname, '..', 'astro.config.js');
    const astroConfigTs = path.join(__dirname, '..', 'astro.config.ts');
    const exists = fs.existsSync(astroConfigMjs) || fs.existsSync(astroConfigJs) || fs.existsSync(astroConfigTs);
    assert.ok(exists, 'Astro config file should exist');
  });

  it('tsconfig.json should exist', () => {
    const tsconfigPath = path.join(__dirname, '..', 'tsconfig.json');
    assert.ok(fs.existsSync(tsconfigPath), 'tsconfig.json should exist');
  });
});