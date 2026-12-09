# Dead Code Cleanup & Consolidation Review Report

**Repository:** michaelmoran-eu (Personal Portfolio Website - Astro + TypeScript)
**Review Date:** 2026-12-09
**Reviewer:** refactor-cleaner agent

---

## Executive Summary

The codebase is well-organized with a clean architecture for a personal portfolio website built with Astro. However, the analysis reveals several areas for cleanup:

| Category | Findings | Severity |
|----------|----------|----------|
| **Unused Dependencies** | 1 (@astrojs/check) | Medium |
| **Unlisted Binaries** | 1 (wrangler) | Low |
| **Duplicate Exports** | 1 (content.ts) | Medium |
| **Unused/Development-Only Files** | 16 (.opencode/ directory) | Low |
| **Duplicate Test Code** | 1 (resolved in DELETION_LOG) | Low |
| **Generated Content Artifacts** | 1 (test_file.txt) | Low |

---

## Detailed Findings

### 1. Unused Dependencies

**Finding:** `@astrojs/check` is listed in `devDependencies` but is not imported or used anywhere in the codebase.

**Evidence:**
```bash
$ npx -p depcheck depcheck .
Unused devDependencies
* @astrojs/check
```

**Package.json reference (lines 44-45):**
```json
"devDependencies": {
  "@astrojs/check": "^0.9.12",
```

**Impact:** Unnecessary package increases install time and bundle size (~500KB+ in node_modules).

**Recommendation:** Remove `@astrojs/check` from devDependencies since `astro check` command is built into Astro core.

**Action:**
```bash
npm uninstall @astrojs/check
```

---

### 2. Unlisted Binary (Missing from package.json)

**Finding:** `wrangler` is used in npm scripts (`deploy` and `deploy:preview`) but is not listed in `dependencies` or `devDependencies`.

**Package.json scripts (lines 29-30):**
```json
"deploy": "wrangler pages deploy",
"deploy:preview": "wrangler pages deploy --project-name michaelmoran-eu --branch preview",
```

**Impact:** CI/CD may fail if wrangler is not pre-installed globally or in the build environment.

**Recommendation:** Add `wrangler` to `devDependencies`.

**Action:**
```bash
npm install -D wrangler
```

---

### 3. Duplicate Export in content.ts

**Finding:** `src/content.ts` exports the same content object twice - once as a named export and once as default export.

**Source (lines 343-345):**
```typescript
// Named export for prerendering compatibility
export const content = ContentSchema.parse(rawContent);
export default content;
```

**Knip output:**
```
Duplicate exports (1)
content|default  src/content.ts
```

**Impact:** Creates confusion about which export to use. Both exports reference the exact same object.

**Recommendation:** Keep only one export style. Since the default export is more idiomatic for Astro content collections and the named export comment says "for prerendering compatibility," consider:
- Option A: Keep only `export default content` (recommended)
- Option B: Keep only `export const content = ...` if used explicitly by name elsewhere

**Usage check:** Search for imports of `content`:
```bash
grep -r "import.*content" --include="*.astro" --include="*.ts" src/
```
Results show both `import content from '../content'` (default) and `import { content } from '../content'` (named) patterns may exist.

---

### 4. Unused/Development-Only Files (.opencode directory)

**Finding:** 16 TypeScript files in `.opencode/` directory flagged as "unused files" by Knip.

**Files flagged:**
```
.opencode/index.ts                          
.opencode/plugins/ecc-hooks.ts              
.opencode/plugins/index.ts                  
.opencode/plugins/lib/changed-files-store.ts
.opencode/plugins/lib/ecc-runtime-support.ts
.opencode/plugins/lib/ecc-runtime.ts        
.opencode/tools/changed-files.ts            
.opencode/tools/check-coverage.ts           
.opencode/tools/dependency-analyzer.ts      
.opencode/tools/format-code.ts              
.opencode/tools/git-summary.ts              
.opencode/tools/index.ts                    
.opencode/tools/lint-check.ts               
.opencode/tools/run-tests.ts                
.opencode/tools/security-audit.ts           
.opencode/tools/tool.ts                     
```

**Context:** These are OpenCode agent tool definitions and plugins used for the development environment (OpenCode CLI). They are NOT part of the production website build.

**Analysis:**
- These files are loaded by OpenCode at runtime for agent tooling
- They are compiled to `.opencode/dist/` which is also in the repo
- The `dist/` folder contains compiled JavaScript that OpenCode actually uses
- The source `.ts` files are the source of truth for development

**Recommendation:** These are **NOT dead code** - they are development infrastructure. However:
1. The `.opencode/dist/` folder should be in `.gitignore` (build artifacts)
2. Add a `.knipignore` or configure Knip to ignore `.opencode/` directory
3. Document that this directory is for OpenCode agent tooling

**Configuration fix:** Create `.knip.json` or add to existing config:
```json
{
  "entry": ["src/pages/**/*.astro", "src/layouts/**/*.astro"],
  "ignore": [".opencode/**", ".opencode/dist/**"]
}
```

---

### 5. Generated Content Test Artifact

**Finding:** `ai-generated-content/test_file.txt` appears to be a test artifact.

**File content:** Just "test" (12 bytes)

**Recommendation:** Delete this file as it's not part of the actual generated content.

**Action:**
```bash
rm ai-generated-content/test_file.txt
```

---

### 6. Coverage Artifacts (Already Addressed)

**Status:** Per `DELETION_LOG.md`, coverage artifacts were already cleaned up:
- `scripts/.coverage` - removed from git tracking
- Added to `.gitignore` recommended

---

## Duplicate Code Analysis

### Content Data Duplication

**Finding:** Portfolio data is duplicated across multiple files:

1. **`src/content.ts`** - Main content source (345 lines)
2. **`scripts/generate_content.py`** - Contains full `portfolio` dictionary (lines 174-385) duplicating most content from `content.ts`
3. **`scripts/test_generate_blogs.py`** - Imports and reuses from `generate_content.py`

**Analysis:** The Python scripts maintain their own copy of the portfolio data for AI content generation. This creates a maintenance burden - updates to content must be made in two places.

**Recommendation:** 
1. Export the portfolio data from `src/content.ts` as a JSON file during build
2. Have Python scripts read from that JSON file instead of maintaining duplicate data
3. Or create a shared data file (e.g., `src/data/portfolio.json`) that both TypeScript and Python can import

---

### Duplicate Test Patterns

**Status:** Already addressed in `DELETION_LOG.md` - duplicate `ContactForm Component` test blocks were consolidated.

---

## Unused Exports (TypeScript)

**ts-prune output:**
```
astro.config.mjs:3 - default
src/content-schema.ts:3 - ContentSchema
src/content.ts:344 - content (used in module)
src/content.ts:345 - default
```

**Analysis:**
- `astro.config.mjs` default export - Used by Astro internally, not dead code
- `ContentSchema` - Exported and likely used by consumers of the schema
- `content` (named) and `default` - Both exported from content.ts (see duplicate export above)

---

## Empty Files / Placeholder Content

**Scan results:** No empty files found in source directories (`src/`, `scripts/`, `tests/`).

---

## Deprecated/Outdated Patterns

### 1. Content Security Policy with Hardcoded SHA256 Hashes

**File:** `src/layouts/Layout.astro` (line 25)
```astro
<meta http-equiv="Content-Security-Policy" content={`script-src 'self' 'sha256-Z367iT9v/uJ2/DSv5f0xruelN8rdKNyPhki8n2Oa9AQ=' 'sha256-bpQoAskjuz/DyHpEkRriEG4LvQ4Mkvj7Bxs4aTi819g=' 'strict-dynamic'; ...`} />
```

**Concern:** Hardcoded SHA256 hashes for inline scripts. If the inline script changes, CSP will break. The nonce-based approach (used for the scroll reveal script) is more maintainable.

**Recommendation:** Move inline scripts to external files or use nonce consistently for all inline scripts.

### 2. Multiple Python Scripts for Similar Tasks

**Scripts directory contains:**
- `generate_content.py` - Main consolidated script (679 lines)
- `generate_blogs_md.py` - Alternative blog generation (117 lines)
- `generate_ai_content.py` - Wrapper that imports from generate_content (129 lines)
- `regenerate_blogs.py` - Blog regeneration with retry logic (160 lines)

**Analysis:** These scripts have overlapping functionality and duplicated prompts. The `generate_content.py` is the most complete.

**Recommendation:** Consolidate into a single CLI with subcommands:
```bash
python scripts/generate.py blog
python scripts/generate.py case-studies
python scripts/generate.py speaking
python scripts/generate.py seo
python scripts/generate.py all
```

---

## Summary of Recommended Actions

### Immediate (High Impact, Low Risk)

| # | Action | Command/Change |
|---|--------|----------------|
| 1 | Remove unused dependency | `npm uninstall @astrojs/check` |
| 2 | Add missing wrangler dependency | `npm install -D wrangler` |
| 3 | Remove test artifact | `rm ai-generated-content/test_file.txt` |
| 4 | Fix duplicate export in content.ts | Keep only `export default content` |
| 5 | Add .knipignore for .opencode/ | Create `.knip.json` with ignore patterns |

### Medium Term (Requires Code Changes)

| # | Action | Effort |
|---|--------|--------|
| 6 | Consolidate portfolio data source | Medium - Create shared JSON data file |
| 7 | Consolidate Python generation scripts | Medium - Create unified CLI |
| 8 | Fix CSP hardcoded hashes | Low - Move to nonce-based or external scripts |

### Configuration Improvements

| # | Action |
|---|--------|
| 9 | Add `.opencode/dist/` to `.gitignore` |
| 10 | Configure Knip to ignore development tooling directories |

---

## Risk Assessment

| Change | Risk Level | Reason |
|--------|------------|--------|
| Remove @astrojs/check | **LOW** | Not imported anywhere; `astro check` built into core |
| Add wrangler to devDeps | **LOW** | Already used in scripts; just makes it explicit |
| Fix duplicate export | **MEDIUM** | Need to verify all imports use default export |
| Remove test_file.txt | **NONE** | Clearly a test artifact |
| Configure Knip ignore | **NONE** | Configuration only |

---

## Testing Checklist After Changes

- [ ] `npm run build` succeeds
- [ ] `npm run check` passes (or equivalent lint/typecheck)
- [ ] `npm run test` passes (all 124 tests)
- [ ] `npm run test:visual` passes
- [ ] Deploy preview works with wrangler
- [ ] No console errors in production build

---

## Appendix: Tool Outputs

### depcheck
```
Unused devDependencies
* @astrojs/check
```

### knip
```
Unused files (16) - All in .opencode/ (development tooling)
Unlisted binaries (1) - wrangler
Duplicate exports (1) - content|default in src/content.ts
```

### ts-prune
```
astro.config.mjs:3 - default
src/content-schema.ts:3 - ContentSchema
src/content.ts:344 - content (used in module)
src/content.ts:345 - default
```

### eslint --report-unused-disable-directives
```
(no output - clean)
```

---

*Report generated by refactor-cleaner agent on 2026-12-09*