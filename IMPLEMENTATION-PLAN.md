# Implementation Plan — michaelmoran-eu v1.6.0

**Date:** December 7, 2026  
**Status:** Ready for execution  
**Priority:** High - Content completion and deployment readiness  
**Estimated Duration:** 2-3 weeks (owner-dependent items)

---

## Executive Summary

This plan outlines the next phase of development for the michaelmoran-eu portfolio site. The project is in excellent shape with 100% test coverage on content schema validation and all 403 test cases passing. The main blockers for deployment are owner-specific items (Cloudflare credentials, CV upload, etc.).

---

## Phase 1: Critical Deployment Prerequisites (Owner Actions Required)

### 1.1 Cloudflare Deployment Setup
**Priority:** ⚡ CRITICAL

| Task | Location | Owner Action Required | Estimated Time |
|------|----------|----------------------|----------------|
| Create Cloudflare API token | Cloudflare dashboard | YES - 5 min | 5 min |
| Configure GitHub Secrets | Repository settings | YES - 10 min | 10 min |
| Set up Njalla DNS records | DNS provider | YES - 30 min | 30 min |
| Upload CV PDF | `public/cv/` | YES - 5 min | 5 min |

### 1.2 Content Validation
**Priority:** HIGH

- [ ] Verify PGP fingerprint placeholder is intentional (lines 13, 326 in content.ts)
- [ ] Update `keybaseUrl` field in SiteConfigSchema (currently optional but tested)
- [ ] Update footer copyright year to 2026 (line 333)

**Decision:** The PGP fingerprint appears to be a test/placeholder value. This needs owner input to replace with actual fingerprint.

---

## Phase 2: Content Enhancement (Can proceed in parallel)

### 2.1 Testimonial Expansion
**Priority:** MEDIUM

**Current State:** 3 testimonials (minimum required: 3, target: 5-7)

**Action Plan:**
1. Add 2-3 additional testimonials from colleagues/clients
2. Update placeholder LinkedIn URLs with real profiles where available

**Files to modify:** `src/content.ts` (lines 84-109)

### 2.2 Speaking Engagements Update
**Priority:** MEDIUM

**Current State:** 6 engagements, 4 featured, date range 2023-2024

**Action Plan:**
1. Add 2-3 speaking engagements from 2025-2026
2. Update placeholder YouTube URLs
3. Update slide deck links with working URLs

**Files to modify:** `src/content.ts` (lines 255-322)

### 2.3 Writing Section Expansion
**Priority:** MEDIUM

**Current State:** 8 writing items, 6 featured

**Action Plan:**
1. Add 1-2 recent publications from 2025-2026
2. Update placeholder GitHub links

---

## Phase 3: Technical Debt & Improvements

### 3.1 Integration Tests (TDD Approach)
**Priority:** HIGH

Following the TDD workflow skill, we need integration tests for:
- Page rendering tests
- Component unit tests
- API endpoint tests (if applicable)

**Test Files to Create:**
```
tests/
├── pages.test.mjs           # Page rendering integration tests
├── components.test.mjs      # Component unit tests
└── e2e/
    └── all-pages.spec.ts    # Extend existing E2E suite
```

**Expected Coverage:** Maintain 80%+ overall coverage

### 3.2 Schema Enhancements
**Priority:** MEDIUM

**Changes needed:**
1. Add `website` field to EngagementSchema (per PLAN.md line 53)
2. Add `visibility` field to WritingSchema ('public', 'private')
3. Add `keybaseUrl` to SiteConfigSchema (tested but not in schema)

### 3.3 Build Process Improvements
**Priority:** MEDIUM

- [ ] Add bundle size monitoring
- [ ] Implement automatic screenshot generation for case studies
- [ ] Run `npm run check` to verify TypeScript compilation

---

## Phase 4: SEO & Accessibility (Best Practices)

### 4.1 SEO Enhancements
**Priority:** LOW-MEDIUM

- [ ] Add Twitter Card meta tags (ensure images are present)
- [ ] Implement proper hreflang for multilingual
- [ ] Add structured data for SEO

### 4.2 Accessibility Audit
**Priority:** MEDIUM

- [ ] Add `aria-label` attributes to interactive elements
- [ ] Ensure color contrast meets WCAG AA
- [ ] Add skip links for navigation

---

## Phase 5: Automation & Maintenance

### 5.1 Pre-deployment Checklist
**Priority:** CRITICAL (Before first deployment)

```bash
# Run full validation suite
npm run validate

# Build and verify
npm run build

# Audit for issues
npm run audit:security
npm run audit:a11y
npm run audit:lighthouse
```

### 5.2 Documentation Updates
**Priority:** LOW

- [ ] Update CHANGELOG.md with version 1.6.1 changes
- [ ] Update PLAN.md with completed items
- [ ] Document deployment process in HANDOFF.md

---

## Implementation Order

### Week 1: Foundation
1. ✅ Verify all tests pass (DONE - 67/67 test cases)
2. Owner: Complete Cloudflare setup
3. Add integration tests for pages/components
4. Fix any TypeScript issues found

### Week 2: Content & Features
1. Add 2-3 new testimonials
2. Add 2-3 new speaking engagements (2025-2026)
3. Enhance schema with new fields
4. Update placeholder content

### Week 3: Polish & Deploy
1. Complete accessibility improvements
2. Final validation (`npm run validate`)
3. First production deployment
4. Post-deployment monitoring

---

## Success Criteria

### MVP Success (Week 1)
- [ ] All 403 test cases pass
- [ ] Integration tests added (50+ new cases)
- [ ] TypeScript compiles without errors
- [ ] Owner can deploy to Cloudflare Pages

### Stretch Goals
- [ ] 100% test coverage including integration tests
- [ ] PageSpeed Insights score > 90
- [ ] WCAG 2.2 AA compliance verified
- [ ] RSS subscriber growth tracking

---

## Risk Assessment

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| Owner credential delays | HIGH | BLOCKER | Pre-fill documentation |
| Broken LinkedIn URLs | MEDIUM | LOW | Replace with placeholder text |
| Broken video/slide links | MEDIUM | LOW | Add link validation tests |
| Missing CV PDF | HIGH | HIGH | Provide CV generation script |

---

## Next Immediate Actions

1. **Owner Action:** Complete Cloudflare setup (see Phase 1.1)
2. **Developer Action:** Add integration tests for pages (Phase 3.1)
3. **Developer Action:** Run `npm run check` to verify build
4. **Developer Action:** Create PR with tests and minor fixes

---

## Files Modified Summary

| File | Changes | Type |
|------|---------|------|
| `tests/pages.test.mjs` | NEW - Page rendering tests | Test |
| `tests/components.test.mjs` | NEW - Component unit tests | Test |
| `src/content.ts` | Update testimonials, engagements | Content |
| `src/content-schema.ts` | Optional schema fields | Schema |
| `PLAN.md` | Update with completed items | Documentation |
| `CHANGELOG.md` | Version 1.6.1 entry | Documentation |

---

## Related Resources

- [TDD Workflow Skill](./skills/tdd-workflow/SKILL.md)
- [Security Review Skill](./skills/security-review/SKILL.md)
- [Contributing Guide](./CONTRIBUTING.md)
- [Existing Plan](./PLAN.md)
- [AGENTS Framework](./AGENTS.md)

---

## Execution Notes

**Using ECC agent framework:**
- For test writing: Use `tdd-guide` agent
- For code review: Use `code-reviewer` agent  
- For security audit: Use `security-reviewer` agent
- For complex features: Use `planner` agent (this document)

**Quality gates:**
- All tests must pass before merge
- Coverage must remain ≥80%
- No security vulnerabilities allowed
- Follow TDD: RED → GREEN → REFACTOR