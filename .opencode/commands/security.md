---
description: Conduct comprehensive security review of codebase
agent: security-reviewer
subtask: true
---

# Security Review Command

Review the codebase for security vulnerabilities: $ARGUMENTS

## OWASP Top 10 Review

1. **Injection**: Check for SQL, command, LDAP injection vectors
2. **Broken Authentication**: Review auth patterns, session handling
3. **Sensitive Data Exposure**: Check encryption, key management
4. **XXE**: Validate XML processing
5. **Broken Access Control**: Review authorization patterns
6. **Security Misconfiguration**: Check error handling, default settings
7. **XSS**: Review output encoding, CSP implementation
8. **Insecure Deserialization**: Validate data handling
9. **Vulnerable Components**: Run `npm audit`, check deps
10. **Insufficient Logging**: Review logging practices

## Static Scan Checklist

- [ ] Scan for hardcoded secrets (API keys, passwords, tokens)
- [ ] Review `.headers` for security headers
- [ ] Check for CSP, HSTS, X-Frame-Options
- [ ] Run `npm audit` for vulnerability scanning
- [ ] Examine hook configurations for dangerous patterns
- [ ] Review MCP server configurations for shell access

## Report Format

### Critical Issues
[Issues that must be fixed immediately]

### High Priority
[Issues that should be fixed before release]

### Recommendations
[Security improvements to consider]

---

**IMPORTANT**: Security issues are blockers. Do not proceed until critical issues are resolved.

Use `/security-scan` for automated vulnerability detection across the codebase.