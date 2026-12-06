---
name: security-review
description: OWASP Top 10 security checklist and vulnerability detection
origin: ECC
---

# Security Review Skill

This skill provides systematic security review guidelines for code and configurations.

## When to Activate

Activate this skill when:
- Security audit is requested
- Code handles user input, authentication, or sensitive data
- New agent, hook, or MCP is being created
- Reviewing configuration files for security issues
- Preparing for production deployment

## OWASP Top 10 Checklist

### 1. Injection (SQL, NoSQL, Command, LDAP)
- [ ] Use parameterized queries
- [ ] Sanitize all user inputs
- [ ] Review dynamic query construction

### 2. Broken Authentication
- [ ] Password storage (bcrypt, argon2)
- [ ] Session management
- [ ] Multi-factor authentication
- [ ] Password reset flows

### 3. Sensitive Data Exposure
- [ ] Encryption at rest and in transit
- [ ] Proper key management
- [ ] PII handling

### 4. XML External Entities (XXE)
- [ ] Disable DTD processing
- [ ] Input validation for XML

### 5. Broken Access Control
- [ ] Authorization checks on every endpoint
- [ ] Role-based access control
- [ ] Resource ownership validation

### 6. Security Misconfiguration
- [ ] Default credentials removed
- [ ] Error handling doesn't leak info
- [ ] Security headers configured

### 7. Cross-Site Scripting (XSS)
- [ ] Output encoding
- [ ] Content Security Policy
- [ ] Input sanitization

### 8. Insecure Deserialization
- [ ] Validate serialized data
- [ ] Implement integrity checks

### 9. Components with Known Vulnerabilities
- [ ] Run `npm audit`
- [ ] Check for outdated dependencies

### 10. Insufficient Logging & Monitoring
- [ ] Security events logged
- [ ] No sensitive data in logs
- [ ] Alerting configured

## Additional Checks
- [ ] Secrets in code (API keys, passwords)
- [ ] Environment variable handling
- [ ] CORS configuration
- [ ] Rate limiting
- [ ] CSRF protection
- [ ] Secure cookie flags

## Anti-Patterns

### ❌ Hardcoded Secrets
```javascript
// DON'T DO THIS
const API_KEY = 'sk-live-abc123';
const password = 'admin123';
```

### ✅ Secure Secret Management
```javascript
// DO THIS INSTEAD
const config = {
  apiKey: process.env.OPENAI_API_KEY,
  databaseUrl: process.env.DATABASE_URL
};
```

## Related Skills
- `security-scan` - Automated vulnerability detection
- `harness-audit` - Configuration audit patterns