# Security Audit Report

**Codebase:** michaelmoran-eu (Personal Portfolio Website)
**Framework:** Astro v7.4.13 (Static Site Generator)
**Review Date:** 2026-12-05
**Reviewer:** Security Reviewer Agent

---

## Executive Summary

This security audit reviewed the michaelmoran-eu personal portfolio website, a static site built with Astro for Michael Moran, a Cyber Security Professional. The site contains no database connections, no user authentication, and primarily serves as a public-facing portfolio and contact platform.

**Overall Risk Level:** ⚠️ **LOW**

The codebase is well-secured with appropriate security headers, no hardcoded secrets, and modern CSP implementation. The primary attack surface is limited to the contact form submission.

---

## Security Findings Summary

| Severity | Count | Status |
|----------|-------|--------|
| **CRITICAL** | 0 | ✅ No critical issues |
| **HIGH** | 0 | ✅ No high severity issues |
| **MEDIUM** | 2 | ⚠️ Dependencies require updating |
| **LOW** | 5 | ✅ Minor best practice improvements |

---

## Detailed Findings

### ✅ CRITICAL - No Critical Issues Found

**No critical security vulnerabilities were detected** in the source code. The site does not handle sensitive user data, process financial transactions, or require authentication.

---

### ⚠️ MEDIUM - Dependency Vulnerabilities

| # | Vulnerability | Package | Severity | Location | Recommendation |
|---|--------------|---------|----------|----------|----------------|
| 1 | **AbortSignal cancellation bypass** | `glob` <= 14.0.5 | Moderate | `node_modules/glob` | Update to `glob@15.0.0` or newer |
| 2 | **Denial of Service via globparts amplification** | `minimatch` 7.0.0 - 11.0.9 | Moderate | `node_modules/minimatch` | Update to `minimatch@12.0.0` or newer |
| 3 | **Pattern bypass in ignore patterns** | `glob` <= 14.0.5 | Moderate | `node_modules/glob` | See #1 |
| 4 | **Proto key bypass in minimatch cache** | `minimatch` 7.0.0 - 11.0.9 | Moderate | `node_modules/minimatch` | See #2 |
| 5 | **minimatch.escape() input length mismatch** | `minimatch` 7.0.0 - 11.0.9 | Moderate | `node_modules/minimatch` | See #2 |

**Remediation:** Run `npm audit fix --force` to update both `glob` and `minimatch` packages. Note that updating to `glob@15.0.0` is a breaking change - verify compatibility after updating.

---

### ✅ LOW - Minor Best Practice Improvements

| # | Issue | File | Current Status | Recommendation |
|---|-------|------|----------------|----------------|
| 1 | **PGP fingerprint placeholder in content.ts** | `src/content.ts:13` | `Add your PGP fingerprint here (e.g., ABCD 1234 5678 90EF 1234  5678 90EF 1234 5678 90AB)` | Replace with actual PGP fingerprint or remove field if not used |
| 2 | **PGP fingerprint placeholder in security.txt** | `public/.well-known/security.txt:8` | `Add your PGP fingerprint here` | Replace with actual PGP fingerprint |
| 3 | **Formspree endpoint in content.ts** | `src/content.ts:91` | `https://formspree.io/f/xgaklegg` | Ensure Formspree account is secure and monitor submissions |
| 4 | **No rate limiting on contact form** | `src/components/ContactForm.astro` | Form posts to Formspree | Consider adding rate limiting at the Formspree level or via Cloudflare |
| 5 | **No CAPTCHA/spam protection verification** | `src/components/ContactForm.astro` | Honeypot field only | Consider adding reCAPTCHA or similar for bot protection |

---

## OWASP Top 10 Compliance Analysis

### 1. 🛡️ **A01:2021 - Broken Access Control**
- **Status:** ✅ **COMPLIANT**
- The site is publicly accessible with no sensitive operations requiring authorization
- No protected routes or admin sections
- All content is read-only for visitors

### 2. 🛡️ **A02:2021 - Cryptographic Failures**
- **Status:** ✅ **COMPLIANT**
- HTTPS is enforced via Cloudflare Pages and HSTS header (`max-age=31536000; includeSubDomains; preload`)
- No hardcoded secrets or weak cryptography
- PGP fingerprint fields are placeholders (not actively used for encryption)

### 3. 🛡️ **A03:2021 - Injection**
- **Status:** ✅ **COMPLIANT**
- **SQL Injection:** N/A - No database connections or SQL queries in the codebase
- **Command Injection:** N/A - No user input passed to shell commands
- **Cross-site Scripting (XSS):** See A07 below

### 4. 🛡️ **A04:2021 - Insecure Design**
- **Status:** ✅ **COMPLIANT**
- Static site architecture inherently reduces attack surface
- No custom business logic that could have design flaws
- Contact form uses established Formspree service

### 5. 🛡️ **A05:2021 - Security Misconfiguration**
- **Status:** ✅ **WELL CONFIGURED**
- **Security headers:** Properly configured in `_headers` file
  - Content-Security-Policy with SHA256 nonces
  - X-Frame-Options: DENY
  - Strict-Transport-Security: max-age=31536000; includeSubDomains; preload
  - Permissions-Policy: All sensitive features disabled
  - X-Content-Type-Options: nosniff
  - X-XSS-Protection: 1; mode=block
  - Origin-Agent-Cluster: ?0
- **Headers validated:** All 10 security checks pass in `audit-security.mjs`

### 6. 🛡️ **A06:2021 - Vulnerable and Outdated Components**
- **Status:** ✅ **MONITORED**
- Only 2 moderate severity vulnerabilities in `glob` and `minimatch`
- No critical or high severity dependencies
- Regular dependency updates recommended

### 7. 🛡️ **A07:2021 - Identification and Authentication Failures**
- **Status:** ✅ **COMPLIANT**
- No authentication required for this public portfolio
- No login pages, password fields, or authentication flows
- Contact form does not require authentication

### 8. 🛡️ **A08:2021 - Software and Data Integrity Failures**
- **Status:** ✅ **COMPLIANT**
- No code signing or build pipeline integrity checks required for static site
- Astro's built-in integrity checks apply
- Dependencies verified via npm audit

### 9. 🛡️ **A09:2021 - Security Logging and Monitoring Failures**
- **Status:** ⚠️ **PARTIALLY ADDRESSED**
- **Logging:** Astro generates build logs and server logs
- **Monitoring:** No active security monitoring configured
- **Recommendation:** Add error tracking (e.g., Sentry) for form submissions and client-side errors

### 10. 🛡️ **A10:2021 - Server-Side Request Forgery (SSRF)**
- **Status:** ✅ **COMPLIANT**
- No server-side request forwarding or URL-based functionality
- All external URLs are hardcoded in content metadata

---

## Code Quality and Security Pattern Analysis

### ✅ **Strengths**

1. **No Hardcoded Secrets** - Zero instances of hardcoded API keys, passwords, or tokens in source code. Cloudflare API tokens are properly managed via GitHub Secrets in the deploy workflow.

2. **Comprehensive CSP** - Content Security Policy is properly implemented with:
   - SHA256 hashes for trusted inline scripts
   - `strict-dynamic` for downstream script trust
   - Restricted script-src, style-src, img-src, font-src, connect-src, frame-src, object-src
   - Nonce-based inline script execution in Layout.astro

3. **Secure Headers** - All recommended security headers are configured in `_headers`:
   - HSTS with preload
   - X-Frame-Options: DENY (clickjacking protection)
   - Referrer-Policy: strict-origin-when-cross-origin
   - Permissions-Policy: Full lockdown of browser features
   - X-Content-Type-Options: nosniff
   - X-XSS-Protection: legacy browser fallback

4. **Proper nonce generation** - `randomBytes(16)` from Node.js crypto module for CSP nonce generation

5. **No SQL Injection Risk** - Static site with no database queries

6. **No Command Injection Risk** - No user input passed to system commands

7. **Proper form handling** - Contact form posts to Formspree with proper HTML validation attributes (minlength, maxlength, required)

8. **HTTPS enforcement** - Site deployed on Cloudflare Pages with automatic HTTPS

9. **No XXE vulnerabilities** - No XML parsing in the codebase

10. **No deserialization risks** - No object deserialization from user input

### ⚠️ **Areas for Improvement**

1. **Rate limiting on contact form** - Currently no rate limiting preventing form spam
   - **Recommendation:** Enable Cloudflare rate limiting or add reCAPTCHA

2. **Error message sanitization** - Astro's default error pages may leak stack traces
   - **Recommendation:** Configure custom error pages that don't expose internal details

3. **PGP fingerprint placeholders** - Two locations have "Add your PGP fingerprint here" as placeholder text
   - **Recommendation:** Either add actual PGP fingerprint or remove the fields

4. **Dependency updates** - `glob` and `minimatch` have moderate severity vulnerabilities
   - **Recommendation:** Run `npm audit fix --force` and verify compatibility

5. **No WAF rules configured** - While Cloudflare provides baseline protection, additional WAF rules could enhance security
   - **Recommendation:** Configure managed ruleset for common attacks

6. **Security headers not testable in development** - Headers only apply in production build
   - **Recommendation:** Ensure dev environment mimics production headers where possible

---

## Specific File Analysis

### `src/content.ts`
- **Status:** ✅ Secure
- Contains only portfolio data (certifications, engagements, contact info)
- No secrets, keys, or sensitive data
- Contact form endpoint is Formspree URL (acceptable for public portfolio)

### `src/content-schema.ts`
- **Status:** ✅ Secure
- Zod schema validation for all content
- Proper URL validation on relevant fields
- No security issues detected

### `src/components/ContactForm.astro`
- **Status:** ✅ Secure
- Form fields have client-side validation (minlength, maxlength, required)
- Honeypot field for spam protection
- Posts to Formspree (third-party service)
- **Note:** Consider adding server-side validation or CAPTCHA

### `src/layouts/Layout.astro`
- **Status:** ✅ Secure
- CSP nonce properly generated with `randomBytes(16)`
- Inline scripts use nonce attribute
- All security headers embedded in meta tags
- No XSS vulnerabilities detected

### `public/.well-known/security.txt`
- **Status:** ✅ Good
- Contact information properly provided
- PGP fingerprint placeholder should be updated
- Expires field set to 2027 (good practice)

### `.github/workflows/deploy.yml`
- **Status:** ✅ Secure
- Cloudflare API tokens use GitHub Secrets (`${{ secrets.CLOUDFLARE_API_TOKEN }}`)
- No hardcoded secrets in workflow
- Proper permissions set (`contents: read`)

### `_headers`
- **Status:** ✅ Well Configured
- All 10 security checks pass in `audit-security.mjs`
- Comprehensive header policy including CSP, HSTS, X-Frame-Options, etc.

---

## Risk Assessment

### Attack Surface Summary

| Vector | Likelihood | Impact | Overall Risk |
|--------|------------|--------|--------------|
| Contact form spam | Medium | Low | Low |
| CSP bypass | Low | High | Medium (mitigated by nonce) |
| Dependency vulnerabilities | Medium | Medium | Medium (2 moderate issues) |
| Information leakage | Low | Low | Low |
| SSRF | N/A | N/A | N/A |
| Injection (SQL/Command) | N/A | N/A | N/A |

### Overall Security Posture: **GOOD**

The codebase demonstrates security-aware development practices appropriate for a personal portfolio site. The lack of authentication, database, and complex server-side logic significantly reduces the attack surface. The primary security considerations are:

1. **Form spam** - Mitigated by honeypot field and can be enhanced with reCAPTCHA
2. **Dependency vulnerabilities** - Moderate severity, require updating
3. **Placeholder PGP fingerprints** - cosmetic/organizational issue

---

## Recommendations - Priority Order

### 🔴 **High Priority**

1. **Update vulnerable dependencies**
   ```
   npm audit fix --force
   ```
   This updates `glob` and `minimatch` packages with moderate severity vulnerabilities.

2. **Add reCAPTCHA or similar to contact form**
   - Prevents spam submissions
   - Improves data quality
   - Reduces load on Formspree

### 🟡 **Medium Priority**

3. **Replace PGP fingerprint placeholders**
   - Either add actual fingerprint or remove the fields from content.ts and security.txt

4. **Implement rate limiting on contact form**
   - Cloudflare rate limiting or formspree limits
   - Prevents abuse and spam

### 🟢 **Low Priority**

5. **Add security monitoring/logging**
   - Track form submissions
   - Monitor for error patterns
   - Consider Sentry or similar error tracking

6. **Custom error pages**
   - Prevent information leakage from stack traces
   - Consistent user experience

---

## Final Verdict

**This codebase is SECURE for a personal portfolio website.**

The security posture is above average for a static site, with proper CSP, security headers, no hardcoded secrets, and good dependency management. The only actionable items are dependency updates and form enhancement improvements.

**No critical or high severity vulnerabilities were found.** The site is safe to deploy and maintain as-is, with the recommended improvements enhancing an already solid security foundation.

---
*Security Audit Report generated by Security Reviewer Agent*
*Review conducted using OWASP Top 10 framework and industry best practices*