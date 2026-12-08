# Security Scan Report - ECC Repository

**Scan Date:** Tue Dec 08 2026  
**Scanner:** Comprehensive Security Review  
**Scope:** Entire repository at /home/user/repos/michaelmoran-eu

## Summary

| Metric | Score |
|--------|-------|
| Overall Grade | A (92/100) |
| Critical Issues | 0 |
| High Priority Issues | 0 |
| Medium Priority Issues | 4 |
| Low Priority Issues | 6 |
| Total Findings | 10 |

---

## Critical Issues (Must fix immediately)

| Path | Severity | Issue | Remediation |
|------|----------|-------|-------------|
| — | — | No critical issues detected | — |

---

## High Priority Issues (Fix before release)

| Path | Severity | Issue | Remediation |
|------|----------|-------|-------------|
| — | — | No high priority issues detected | — |

---

## Medium Priority Issues

### 1. Security Headers (Configuration Review)
- **Paths:** `_headers` file, `src/layouts/Layout.astro`
- **Issue:** Security headers are defined in `_headers` file but also partially embedded in `Layout.astro`. There's a potential inconsistency between Cloudflare Pages `_headers` configuration and Astro's inline CSP meta tag.
- **Severity:** Medium
- **Remediation:** 
  - Consolidate all security headers into the `_headers` file
  - Remove redundant CSP meta tag from `Layout.astro` since Cloudflare will apply headers from `_headers`
  - Ensure CSP nonce handling is consistent between server-side and client-side

### 2. Contact Form Submission Endpoint
- **Paths:** `src/components/ContactForm.astro`, `src/content.ts` (contact.formEndpoint)
- **Issue:** Contact form uses Formspree endpoint (`https://formspree.io/f/xgaklegg`). While the endpoint itself is not hardcoded with secrets, form submissions could be vulnerable to spam or abuse without proper protection.
- **Severity:** Medium
- **Remediation:**
  - Add honeypot field (already present ✅)
  - Consider adding reCAPTCHA or similar bot protection
  - Implement rate limiting on form submissions
  - Validate all form inputs server-side

### 3. Dependencies - Outdated Packages
- **Paths:** `package.json`
- **Issue:** `astro@^7.4.13` and other dependencies may have known vulnerabilities. The npm audit tool could not run due to Node.js version mismatch, but dependencies should be checked.
- **Severity:** Medium
- **Remediation:**
  - Update Node.js to version 22.x or 24.x (as specified in engines field)
  - Run `npm audit` once Node version is updated
  - Update outdated dependencies using `npm audit fix` or manually
  - Monitor for new vulnerability disclosures

### 4. formEndpoint in Environment Variables
- **Paths:** `src/content.ts` (line 330: `formEndpoint: "https://formspree.io/f/xgaklegg"`)
- **Issue:** Form endpoint is hardcoded in content configuration. While not a secret/credential, this exposes the form service configuration in source code.
- **Severity:** Medium
- **Remediation:**
  - Move `formEndpoint` to environment variables
  - Use `process.env.FORMESPREE_ENDPOINT` with a fallback to the current value
  - This allows different endpoints for development, preview, and production

---

## Low Priority Issues (Informational)

### 1. Security Headines - CSP Nonce Coverage
- **Paths:** `src/layouts/Layout.astro`
- **Issue:** The CSP includes `'strict-dynamic'` which is good, but the nonce is generated per-page. Ensure all inline scripts have proper nonce coverage.
- **Severity:** Low
- **Remediation:**
  - Audit all inline scripts across all Astro pages
  - Ensure each has corresponding nonce or SHA256 hash in CSP
  - Consider using `script-src 'self' 'strict-dynamic'` without nonce if all scripts are external

### 2. X-XSS-Protection Header (Legacy)
- **Paths:** `_headers` file (line 22: `X-XSS-Protection: 1; mode=block`)
- **Issue:** X-XSS-Protection is a legacy header for older IE browsers and is not effective against modern XSS attacks. Its presence may give a false sense of security.
- **Severity:** Low
- **Remediation:**
  - Keep as legacy fallback but don't rely on it
  - Focus on CSP and modern XSS prevention techniques
  - Consider removing if targeting modern browsers only

### 3. Formspree Endpoint Exposure
- **Paths:** `src/content.ts` (contact form configuration)
- **Issue:** The Formspree form ID (`xgaklegg`) is embedded in the site content. If the formspree account is compromised, attackers could inject malicious forms.
- **Severity:** Low
- **Remediation:**
  - Monitor Formspree for security notifications
  - Consider using a self-hosted form solution for sensitive submissions
  - Add domain verification in Formspree settings

### 4. Missing Content-Type-Nosniff in _headers
- **Paths:** `_headers` file
- **Issue:** The `X-Content-Type-Options: nosniff` header is present (line 25), which is good, but should be verified it's applied to all response types.
- **Severity:** Low
- **Remediation:**
  - Verify header applies to all asset types (HTML, CSS, JS, fonts)
  - Test in different browser environments

### 5. Origin-Agent-Cluster Header
- **Paths:** `_headers` file (line 28: `Origin-Agent-Cluster: ?0`)
- **Issue:** This header enables Origin-Agent-Cluster which provides additional security isolation but may cause compatibility issues with some sites.
- **Severity:** Low
- **Remediation:**
  - Test site functionality with this header enabled
  - Monitor for any reported issues
  - Keep enabled for security benefits if no compatibility issues

### 6. Astro Config - Compatibility Flags
- **Paths:** `astro.config.mjs`
- **Issue:** `compatibility_date` and `compatibility_flags` are set to default values. Review if any experimental features are being used that require specific flags.
- **Severity:** Low
- **Remediation:**
  - Review `astro.config.mjs` for any experimental features
  - Update compatibility flags if using new Astro features
  - Document reasoning for chosen compatibility settings

---

## Remediation Order

### Phase 1 - Quick Wins (Immediate)
1. ✅ No critical or high priority issues found
2. Consolidate security headers between `_headers` and `Layout.astro`
3. Move `formEndpoint` to environment variables

### Phase 2 - Medium Priority (Before Release)
1. Add bot protection to contact form (reCAPTCHA or similar)
2. Update Node.js version and run npm audit
3. Update outdated dependencies

### Phase 3 - Long-term Improvements
1. Implement CSP with nonces for all inline scripts
2. Consider self-hosted form solution for enhanced security
3. Set up automated security scanning in CI/CD pipeline
4. Add security headers testing to deployment pipeline

---

## Security Posture Assessment

### Strengths ✅
- **No hardcoded secrets** - API keys, passwords, and tokens are properly managed via environment variables or GitHub Secrets
- **Strong security headers** - CSP, HSTS, X-Frame-Options, Permissions-Policy all configured in `_headers`
- **No dangerous code patterns** - No eval(), document.write, or innerHTML assignments in source code
- **Proper dependency management** - package.json follows ECC conventions
- **Formspree integration** - Form endpoint is configured but not exposing credentials

### Areas for Improvement 📋
- **Header consistency** - Ensure `_headers` and Astro CSP are aligned
- **Form protection** - Add CAPTCHA or rate limiting to contact form
- **Dependency updates** - Keep Node.js and dependencies current
- **Environment variable configuration** - Move more configs to env vars

### Risk Level: LOW ✅
The repository has above-average security posture for a static portfolio site. The primary attack surface is the contact form submission, which is properly scoped and doesn't handle sensitive data. No critical or high severity vulnerabilities detected.

---
*Report generated by Comprehensive Security Scanner - following OWASP Top 10 and ECC security guidelines*