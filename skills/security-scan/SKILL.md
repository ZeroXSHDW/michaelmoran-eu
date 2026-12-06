---
name: security-scan
description: Comprehensive security scanning and vulnerability assessment for agent, hook, MCP, permission, and secret surfaces.
origin: ECC
---

# Security Scan Skill

This skill provides systematic security scanning guidance covering OWASP Top 10 vulnerabilities, hardcoded secrets detection, security Misconfiguration review, and dependency vulnerability assessment.

## When to Activate

Activate this skill when:
- Security audit is requested
- Code handles user input, authentication, or sensitive data
- New agent, hook, or MCP is being created
- Reviewing configuration files for security issues
- Preparing for production deployment

## Core Concepts

### Security Scan Layers

1. **Static Analysis**: Secrets, patterns, Misconfiguration in source code and configs
2. **Dependency Scan**: Known vulnerabilities in packages (npm audit, etc.)
3. **Configuration Review**: Security headers, CSP, authentication settings
4. **Runtime Assessment**: Permission issues, exposed secrets, insecure defaults

### OWASP Top 10 Focus Areas

- **Injection**: SQL, NoSQL, OS commands, LDAP
- **Secrets Exposure**: API keys, passwords, tokens
- **Broken Access Control**: Authorization on all endpoints
- **Security Misconfiguration**: Error handling, security headers
- **Components with Known Vulnerabilities**: Outdated dependencies

## Code Examples

### Secrets Detection Pattern

```javascript
// Common secret patterns to detect
const secretsPatterns = [
  // AWS credentials
  /AKIA[0-9A-Z]{16}/,
  // Generic API keys
  /(?i)(api[_-]?key|apikey)\s*[=:]\s*['\"][a-z0-9]{32,}['\"]/i,
  // Stripe keys
  /sk_(live|test)_[a-zA-Z0-9]{24,}/,
  // Private keys
  /-----BEGIN (RSA |DSA |EC |OPENSSH )?PRIVATE KEY-----/,
  // JWT secrets (weak patterns)
  /[Jj][Ww][Tt][Ss][_]?[Kk][Ee][Yy]\s*[=:]\s*['\"][^'\"\s]{16,}['\"]/
];
```

### Security Headers Audit Pattern

```javascript
// Required security headers
const requiredHeaders = [
  { name: 'Content-Security-Policy', critical: true },
  { name: 'Strict-Transport-Security', critical: true },
  { name: 'X-Frame-Options', critical: true },
  { name: 'X-Content-Type-Options', critical: true },
  { name: 'Referrer-Policy', recommended: true },
  { name: 'Permissions-Policy', recommended: true }
];

// Check _headers file
function auditSecurityHeaders() {
  const headers = readFileSync('_headers', 'utf-8');
  const results = requiredHeaders.map(header => ({
    name: header.name,
    present: headers.includes(header.name),
    critical: header.critical || false
  }));
  return results;
}
```

### CSP Validation Pattern

```javascript
// Validate Content-Security-Policy
function validateCSP(headersContent) {
  const cspMatch = headersContent.match(/Content-Security-Policy:\s*(.+)/i);
  if (!cspMatch) return { valid: false, reason: 'CSP header missing' };
  
  const csp = cspMatch[1];
  const requirements = [
    { test: /script-src/, desc: 'script-src directive' },
    { test: /style-src/, desc: 'style-src directive' },
    { test: /frame-ancestors/, desc: 'frame-ancestors directive' }
  ];
  
  const missing = requirements.filter(r => !r.test.test(csp));
  return {
    valid: missing.length === 0,
    missingDirectives: missing.map(m => m.desc)
  };
}
```

## Anti-Patterns

### ❌ Hardcoded Secrets

```javascript
// DON'T DO THIS
const API_KEY = 'sk_live_abc123xyz789';  // Exposed in source code
const config = {
  databaseUrl: 'postgres://admin:secretpassword@localhost:5432/mydb'
};
```

### ✅ Secure Secret Management

```javascript
// DO THIS INSTEAD
const config = {
  apiKey: process.env.OPENAI_API_KEY,
  databaseUrl: process.env.DATABASE_URL
};

// Validate secrets are present
if (!config.apiKey) {
  throw new Error('OPENAI_API_KEY environment variable not set');
}
```

### ❌ Overly Permissive Permissions

```json
// DON'T DO THIS - broad permissions
{
  "permissions": ["*"]
}
```

### ✅ Principle of Least Privilege

```json
// DO THIS INSTEAD - specific permissions
{
  "permissions": ["read", "write", "files"]
}
```

## Best Practices

### Secrets Management

1. Never commit secrets to version control
2. Use environment variables for all sensitive data
3. Rotate secrets regularly
4. Use secret management services (HashiCorp Vault, AWS Secrets Manager)

### Security Headers

1. CSP should use nonces or hashes for inline scripts
2. HSTS with `max-age` and `includeSubDomains`
3. X-Frame-Options: DENY or SAMEORIGIN
4. Permissions-Policy to disable unused features

### Dependency Security

1. Run `npm audit` regularly
2. Use `npm audit fix` for automated fixes
3. Pin dependency versions
4. Monitor for security advisories

## Related Skills

- `security-review` - OWASP Top 10 security checklist and OWASP guidelines
- `test-coverage` - Test coverage analysis and enforcement for 80%+ coverage requirements