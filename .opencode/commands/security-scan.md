---
description: Run comprehensive security scan against agent, hook, MCP, permission, and secret surfaces.
agent: security-scan
subtask: true
---

# Security Scan Command

Scan the codebase for security vulnerabilities including hardcoded secrets, permission issues, security Misconfigurations, and OWASP Top 10 risks.

## Usage

`/security-scan [path] [--format text|json|markdown] [--min-severity low|medium|high|critical]`

- `path` (optional): defaults to the current project root.
- `--format`: output format (`text` default, `markdown`, or `json`)
- `--min-severity`: minimum severity to report (`low|medium|high|critical`)

## Your Task

Execute a comprehensive security scan:

### 1. Secrets Detection
Scan for hardcoded credentials and secrets:
- API keys (AWS, Stripe, GitHub, etc.)
- Database credentials
- Private keys and certificates
- Passwords and tokens

### 2. Permission & Configuration Review
- Check for overly broad permissions in configs
- Review `.headers` for security headers
- Examine hook configurations for dangerous patterns

### 3. Code Surface Analysis
- Look for injection vulnerabilities
- Check for XSS patterns
- Identify CSRF protection status
- Review authentication patterns

### 4. Dependency & Lockfile Check
- Run `npm audit` for known vulnerabilities
- Check for outdated dependencies

### Security Headers Audit (if `_headers` exists)
Verify presence of:
- Content-Security-Policy
- Strict-Transport-Security
- X-Frame-Options
- X-Content-Type-Options
- Referrer-Policy
- Permissions-Policy

### OWASP Top 10 Scan
Check for:
- Injection vulnerabilities
- Broken authentication
- Sensitive data exposure
- XML External Entities (XXE)
- Broken access control
- Security Misconfiguration
- Cross-Site Scripting (XSS)
- Insecure Deserialization
- Components with Known Vulnerabilities
- Insufficient Logging & Monitoring

## Output Format

Return a structured security report:

### Summary
- Grade (A-F scale)
- Total findings by severity
- Score out of 100

### Critical Issues (Must fix immediately)
| Path | Severity | Issue | Remediation |
|------|----------|-------|-------------|

### High Priority Issues (Fix before release)
| Path | Severity | Issue | Remediation |
|------|----------|-------|-------------|

### Medium Priority
Grouped by category with counts

### Low Priority
Informational findings

### Remediation Order
1. First priority items
2. Quick wins
3. Long-term improvements

## Related Skills
- `security-review` - General security checklist
- `harness-audit` - Configuration audit patterns

## Example Output

```
🔒 Security Scan Complete
───────────────────────────────────
Grade: A (95/100)
Score: 95

Findings by Severity:
- Critical: 0
- High: 1 (security.txt needs PGP fingerprint)
- Medium: 2 (dependency updates recommended)
- Low: 1 (could add more security monitoring)

Critical Issues:
none

High Priority Issues:
┌──────────────────────────────────┐
│ File: public/.well-known/security.txt
│ Issue: PGP fingerprint placeholder
│ Remediation: Add actual PGP fingerprint or remove placeholder field
└──────────────────────────────────┘

Remediation Order:
1. Update PGP fingerprint in security.txt
2. Run npm audit and fix vulnerabilities
```

## Arguments

$ARGUMENTS:
- optional target path (defaults to current directory)
- optional format flag (text, markdown, or json)
- optional minimum severity (low, medium, high, critical)
