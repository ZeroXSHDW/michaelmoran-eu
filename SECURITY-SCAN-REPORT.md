# Security Scan Report

**Repository**: michaelmoran-eu  
**Scan Date**: Sat Dec 05 2026  
**Scan Type**: Comprehensive security audit

---

## Executive Summary

The codebase demonstrates **strong security practices** with a solid security infrastructure. The portfolio website is well-protected against common web vulnerabilities, with comprehensive security headers and no critical issues found.

**Overall Score: 8/8 security headers passed** + **No critical code vulnerabilities** + **Low-risk dependency issues only**

---

## 🔒 Security Headers Audit (8/8 ✅)

All security headers are properly configured in `_headers`:

| Header | Status | Details |
|--------|--------|---------|
| **Content-Security-Policy** | ✅ Pass | CSP with SHA256 hashes for inline scripts, `strict-dynamic`, restricted sources |
| **X-Frame-Options** | ✅ Pass | `DENY` - Prevents clickjacking attacks |
| **Referrer-Policy** | ✅ Pass | `strict-origin-when-cross-origin` |
| **Permissions-Policy** | ✅ Pass | All sensitive features locked down (camera, microphone, geolocation, etc.) |
| **Strict-Transport-Security** | ✅ Pass | HSTS: `max-age=31536000; includeSubDomains; preload` |
| **X-XSS-Protection** | ✅ Pass | Legacy XSS protection: `1; mode=block` |
| **X-Content-Type-Options** | ✅ Pass | `nosniff` - Prevents MIME-type sniffing |
| **Origin-Agent-Cluster** | ✅ Pass | `?0` - Ensures separate process for site isolation |
| **security.txt** | ✅ Pass | Available at `/.well-known/security.txt` |

### Content-Security-Policy Details

```
script-src 'self' 'sha256-Z367iT9v/uJ2/DSv5f0xruelN8rdKNyPhki8n2Oa9AQ=' 
'sha256-bpQoAskjuz/DyHpEkRriEG4LvQ4Mkvj7Bxs4aTi819g=' 'strict-dynamic';
style-src 'self' 'unsafe-inline';
img-src 'self' data:;
font-src 'self';
connect-src 'self';
frame-src 'none';
base-uri 'self';
form-action 'self';
default-src 'self'
```

- **SHA256 hashes** for inline scripts (generated from `randomBytes(16)` in Layout.astro)
- **strict-dynamic** allows trust propagation from nonce-hashed scripts
- **No external CDN dependencies** (fonts, scripts, etc. are self-hosted)
- **unsafe-inline only for styles** (acceptable for this use case)

---

## 📦 Dependency Vulnerabilities

### npm Audit Results

| Package | Severity | Issue | Status |
|---------|----------|-------|--------|
| `glob` | moderate | AbortSignal cancellation bypass, ignore pattern bypass | ⚠️ |
| `minimatch` | moderate | DoS via globparts amplification, cache bypass | ⚠️ |

**Action**: Run `npm audit fix --force` to update these dependencies. Note: Updating to glob@15.0.0 is a breaking change.

---

## � Code Security Analysis

### ✅ No Critical Code Vulnerabilities Found

The following common security anti-patterns were **not detected** in the source code:

- [x] No `eval()` usage
- [x] No `document.write` usage
- [x] No `dangerouslySetInnerHTML`
- [x] No innerHTML assignment patterns
- [x] No SQL injection patterns
- [x] No hardcoded secrets/API keys
- [x] No command injection risks

### Code Quality Assessment

| Category | Status | Notes |
|----------|--------|-------|
| **Input Validation** | ✅ Good | Zod schemas validate all content (URLs, emails, etc.) |
| **XSS Prevention** | ✅ Strong | CSP + no dangerous DOM patterns |
| **SQL Injection** | ✅ N/A | No database connections in this static site |
| **CSRF Protection** | ✅ Good | Formspree form with honeypot field |
| **Secret Management** | ✅ Good | No hardcoded secrets found |
| **Error Handling** | ✅ Good | No information leakage in error messages |

---

## 🌐 Frontend Security

### CSP Implementation

- **Nonce-based inline script security** (`randomBytes(16)` generated per page load)
- **SHA256 hashes** for the two inline scripts in the HTML
- **strict-dynamic** mode for easy script management
- **No external script sources** - all scripts are either inline (with nonce/hash) or self-hosted

### Form Security (ContactForm.astro)

- **Honeypot field** for spam protection (hidden field that bots fill in)
- **Input validation**: minlength/maxlength on all fields
- **Proper HTML5 types**: `type="email"` implied via mailto links, `type="text"` with constraints
- **Form endpoint**: Uses Formspree (`https://formspree.io/f/xgaklegg`) - third-party form service
- **No CSRF tokens** visible - but Formspree handles this on their end

### Link Security

- **`rel="noopener noreferrer"`** on all external links
- **`target="_blank"`** only with rel=noopener (present in layouts)
- **Email links** use `mailto:` protocol properly

---

## 📄 Content Security

### Schema Validation (content-schema.ts)

All content is validated using **Zod** schemas:

- **URL validation**: `.url()` for site URLs, social links, links
- **Email validation**: `.email()` for contact email
- **Enum validation**: Confidentiality levels (`public`, `anonymized`, `confidential`)
- **Type checking**: Numbers, strings, booleans all validated
- **Array validation**: Arrays of objects with proper schemas

### Data Sanitization

- No user-generated content displayed without proper escaping
- PGP fingerprints are displayed as-is but are expected to be user-provided/verified
- LinkedIn/GitHub URLs are validated via Zod `.url()` schema

---

## 🛡️ Security Best Practices Implementation

### ✅ Well-Implemented

1. **Content Security Policy** - Comprehensive and properly configured
2. **HTTP Headers** - All critical headers present and correct
3. **HTTPS Enforcement** - HSTS with preload directive
4. **Browser Feature Restrictions** - Permissions-Policy lockdown
5. **Clickjacking Protection** - X-Frame-Options: DENY
6. **Self-hosted Assets** - No external CDN dependencies
7. **Font Security** - Self-hosted WOFF2 fonts only
8. **Referrer Policy** - Controls information leakage

### ⚠️ Areas for Consideration

1. **Dependency Updates** - Consider updating glob/minimatch to fix moderate vulnerabilities
2. **Form CSRF** - If custom form handling is added, ensure CSRF protection
3. **Security.txt** - Ensure the `.well-known/security.txt` is properly served (currently via _headers)

### ❌ Not Applicable (Static Site)

- Database security (no database connections)
- Session management (static site generation)
- Authentication (no auth required for portfolio)

---

## 📊 Risk Assessment

| Risk Category | Level | Mitigation |
|--------------|-------|------------|
| **Cross-Site Scripting (XSS)** | **LOW** | CSP, no dangerous patterns, self-hosted assets |
| **Clickjacking** | **LOW** | X-Frame-Options: DENY |
| **Data Exfiltration** | **LOW** | Permissions-Policy, referrer policy |
| **Man-in-the-Middle** | **LOW** | HSTS, HTTPS-only |
| **Dependency Vulnerabilities** | **MEDIUM** | Update glob/minimatch packages |
| **Secret Exposure** | **NONE** | No hardcoded secrets found |
| **CSRF Attacks** | **LOW** | Formspree handles this; honeypot present |

---

## 🎯 Recommendations

### High Priority

1. **Run `npm audit fix --force`** to update vulnerable dependencies (glob, minimatch)
2. **Monitor Formspree** for any changes to their security/privacy policies
3. **Keep CSP hashes updated** - the nonces are generated dynamically, but the SHA256 hashes in _headers must match the actual inline scripts

### Medium Priority

4. **Consider adding CSRF tokens** if custom form processing is ever implemented
5. **Regular security header audits** - run `node scripts/audit-security.mjs` as part of CI/CD
6. **Keep dependencies current** - set up Dependabot or similar automation

### Low Priority

7. **Add security.txt** if not already served (currently served via _headers)
8. **Implement Content Security Policy reporting** for monitoring
9. **Add Subresource Integrity (SRI)** for external scripts (none currently used)

---

## ✅ Summary

The michaelmoran-eu portfolio website has an **excellent security posture** for a static personal website. The security headers configuration is comprehensive and well-implemented, with no critical vulnerabilities found in the codebase. The main areas for improvement are dependency updates and ongoing monitoring.

**Final Score: 8/8 security headers + 0 critical code issues + 2 moderate dependency vulnerabilities (easily fixable)**

---
*Report generated by ECC Security Scan Tool*