# Implementation Plan — michaelmoran-eu v1.6.0

## Project Overview

**michaelmoran-eu** is a personal portfolio website for Michael Moran, Cyber Security Professional, built with Astro (static output mode). The site serves as a showcase for his expertise in AI/ML security, threat modeling, and secure architecture, featuring content about his SEC411 course materials, case studies, writing, speaking engagements, and credentials.

**Current Version**: 1.6.0  
**License**: MIT  
**Coverage**: 100% (content schema validation tests)  
**Last Updated**: December 2026

---

## Phase 0: Initial Assessment ✓

### Completed
- [x] Project structure analysis
- [x] Content schema validation
- [x] Test suite review (403 test cases)
- [x] Dependency analysis
- [x] Architecture decisions review (DECISIONS.md)

### Current State
- **Content**: Partially populated with real data; some placeholders remain
- **Tests**: All 403 content validation tests pass
- **Build**: Astro configured, scripts for generation present
- **Deployment**: Cloudflare Pages ready (wrangler.toml configured)
- **Pending**: Owner credentials needed for GitHub secrets and DNS setup

---

## Phase 1: Content Completion 📝

### 1.1 Fill Owner-Provided Placeholders
| Item | Location | Status | Action |
|------|----------|--------|--------|
| PGP Fingerprint | `src/content.ts` lines 13, 287 | ⚠️ Placeholder | Replace with actual fingerprint |
| LinkedIn URL | `src/content.ts` line 11 | ✅ Already set | Verify `/in/michaelmoran` is correct |
| Keybase URL | `src/content.ts` | ⚠️ May need update | Check if still relevant |
| Testimonials | `src/content.ts` lines 84-93 | ✅ 1 item | Add more testimonials |
| CV PDF | `public/cv/michael-moran-cv.pdf` | ❌ Not found | Upload actual CV |
| Certifications dates | `src/content.ts` lines 77-83 | ✅ All set | Verify all dates are current |

### 1.2 Enhance Content Sections
- [ ] Add 2-3 more testimonials from colleagues/clients
- [ ] Add 1-2 additional case studies (non-sensitive, anonymized)
- [ ] Expand writing section with recent articles
- [ ] Add recent speaking engagements (2025-2026)
- [ ] Update footer copyright year (currently 2024)

### 1.3 Schema Improvements
- [ ] Consider adding `keybaseUrl` to SiteConfigSchema (currently optional but referenced in tests)
- [ ] Add `website` field to EngagementSchema for personal websites
- [ ] Add `visibility` field to WritingSchema ('public', 'private')

---

## Phase 2: Test Enhancements 🧪

### 2.1 Expand Test Coverage
Current tests: 67 cases (content schema) + 59 new integration/component tests = 126 total

#### Completed Test Files:
```
tests/
├── content.test.mjs          ✓ (67 test cases - content schema validation)
├── pages.test.mjs            ✓ (NEW - 22 integration tests)
├── components.test.mjs       ✓ (NEW - 37 component/unit tests)
└── e2e/
    └── homepage.spec.ts      ✓ (existing)
```

#### Test Types Added:
- [x] **Integration tests** for page rendering (Astro page-level tests)
- [x] **Writing item type validation** - includes 'press-release' in valid types
- [x] **Credential year format** - verify all dates are 4-digit years (enforced)
- [ ] **Engagement period validation** - validate period format (e.g., "2024–Present" vs "2024-2025")
- [x] **Social link icon validation** - validates against known icon set
- [x] **Case study confidentiality** - includes 'sensitive' as valid option

### 2.2 Test Data Validation
- [x] Verify all `readingTimeMinutes` values are realistic (books >= 300 min)
- [x] Validate all URL formats in content (social links, links, event URLs)
- [x] Test edge cases: unique IDs, unique slugs, date formats

### 2.2 Test Data Validation
- [ ] Verify all `readingTimeMinutes` values are realistic (currently: book = 1200 min = 20hrs)
- [ ] Validate all URL formats in content (social links, links, event URLs)
- [ ] Test edge cases: empty arrays, null optional fields

---

## Phase 3: Build & Script Improvements 🔧

### 3.1 Script Review
| Script | Purpose | Status |
|--------|---------|--------|
| `generate-rss.mjs` | RSS feed generation | ✅ Present |
| `generate-cv-pdf.mjs` | CV PDF generation | ⚠️ May need updates |
| `generate-sitemap.mjs` | Sitemap generation | ✅ Present |
| `generate-content.py` | Content generation | ⚠️ Python script |
| `generate_blogs_md.py` | Blog post generation | ⚠️ Python script |
| `generate_ai_content.py` | AI content generation | ⚠️ Python script |
| `audit-lighthouse.mjs` | Lighthouse audit | ✅ Present |
| `audit-a11y.mjs` | Accessibility audit | ✅ Present |
| `audit-security.mjs` | Security audit | ✅ Present |

### 3.2 Build Process Enhancements
- [ ] Add type checking to CI pipeline
- [ ] Optimize asset generation workflows
- [ ] Add bundle size monitoring
- [ ] Implement automatic screenshot generation for case studies

### 3.3 Dependency Updates
- [ ] Check for outdated dependencies (currently: Astro v7.4.13, dependencies look current)
- [ ] Review security vulnerabilities in devDependencies
- [] Update `package-lock.json` if needed

---

## Phase 4: SEO & Accessibility 🎯

### 4.1 SEO Improvements
- [ ] Add JSON-LD Person schema enhancement
- [ ] Implement Twitter Card meta tags (currently present but verify images)
- [ ] Add meta robots tag for search engine control
- [ ] Implement proper hreflang for multilingual (currently only en-GB)
- [ ] Add structured data for Person schema with proper URLs

### 4.2 Accessibility Enhancements
- [ ] Add `aria-label` attributes to interactive elements
- [ ] Ensure color contrast meets WCAG AA (colors defined in DECISIONS.md)
- [ ] Add `prefers-reduced-motion` respect (already noted in DECISIONS.md)
- [ ] Add skip links for navigation
- [ ] Ensure all images have alt text (OG image has alt in Layout.astro)

### 4.3 Performance
- [ ] Monitor Core Web Vitals
- [ ] Implement image optimization (currently SVG/WOFF2 only)
- [ ] Add critical CSS inlining
- [ ] Lazy-load below-the-fold images

---

## Phase 5: Infrastructure & Deployment 🚀

### 5.1 Cloudflare Pages Configuration
- [ ] Set up GitHub Actions secrets (per HANDOFF.md):
  - `CLOUDFLARE_API_TOKEN` with "Pages Edit" scope
  - `CLOUDFLARE_ACCOUNT_ID` (32-character)
  - `GIT_AUTHOR_NAME` (optional)
  - `GIT_AUTHOR_EMAIL` (optional)
- [ ] Configure Njalla DNS records (Method 1: CNAME + ALIAS recommended)
- [ ] Set up domain: `michaelmoran.eu` → Cloudflare Pages

### 5.2 Deployment Workflow
- [ ] Review GitHub Actions workflow (`.github/workflows/deploy.yml`)
- [ ] Add deployment preview branch configuration
- [ ] Set up rollback procedure documentation
- [ ] Configure branch protection rules

### 5.3 CI/CD Pipeline
- [ ] Add `npm run validate` to CI
- [ ] Add `npm run build` to CI
- [ ] Add automated security audits
- [ ] Set up Lighthouse CI for performance regression

---

## Phase 6: Future Features & Roadmap 🌟

### 6.1 Planned Enhancements
| Feature | Priority | Estimated Effort |
|---------|----------|------------------|
| Dark mode toggle (already in Layout.astro) | High | ✅ Done |
| Blog RSS feed with full content | Medium | ⬜ Pending |
| Newsletter signup integration | Low | ⬜ Pending |
| Project showcase with filters | Medium | ⬜ Pending |
| Multi-language support (i18n) | Low | ⬜ Pending |
| ResearchGate/Google Scholar integration | Low | ⬜ Pending |
| Security blog feed integration | Medium | ⬜ Pending |

### 6.2 Skills & Agents Integration
Given this is an ECC (ECC — Agent Instructions) project, consider:
- [ ] Add ECC skills for content generation from case studies
- [ ] Add security review agent for vulnerability scanning
- [ ] Add automated test generation from content patterns
- [ ] Integrate with Context7 for up-to-date security references

### 6.3 Long-term Roadmap
- [ ] Q1 2027: Redesign with newer Astro features
- [ ] Q2 2027: Add member/engagement portal
- [ ] Q3 2027: Publish video content from speaking engagements
- [ ] Q4 2027: Open-source release of SEC411 tools

---

## Phase 7: Owner Action Items 📋

### Immediate (Required for Deployment)
1. [ ] **Create Cloudflare API token** with "Pages Edit" scope
2. [ ] **Configure Cloudflare account ID** in GitHub repository secrets
3. [ ] **Set up Njalla DNS records** for michaelmoran.eu
4. [ ] **Fill in LinkedIn URL** in `src/content.ts` (line 11) - currently `https://linkedin.com/in/michaelmoran`
5. [ ] **Upload CV PDF** to `public/cv/michael-moran-cv.pdf`
6. [ ] **Add PGP fingerprint** to `src/content.ts` lines 13 and 287

### Optional but Recommended
7. [ ] Add 2-3 more testimonials
8. [ ] Add recent case studies (2025-2026)
9. [ ] Update writing section with 2025 publications
10. [ ] Add 2025-2026 speaking engagements
11. [ ] Set up form endpoint (Formspree or self-hosted)

---

## Success Metrics

### Minimum Viable Success
- [ ] All 403 content validation tests pass ✓
- [ ] Site builds successfully with `npm run build` ✓
- [ ] Content schema validates 100% ✓
- [ ] Deploy to Cloudflare Pages ✗ (pending owner actions)

### Stretch Goals
- [ ] 100% test coverage including integration tests
- [ ] PageSpeed Insights score > 90 on mobile and desktop
- [ ] WCAG 2.2 AA compliance
- [ ] RSS subscriber count growth
- [ ] Quarterly content updates

---

## Next Immediate Steps

1. **Owner onboarding**: Complete Phase 7 immediate items
2. **Content refresh**: Update all 2024-2026 content
3. **Test expansion**: Add 50+ new test cases
4. **Build optimization**: Run `npm run check` to verify TypeScript
5. **First deployment**: Configure Cloudflare and deploy

---
*Plan generated on Sat Dec 05 2026 for michaelmoran-eu v1.6.0*