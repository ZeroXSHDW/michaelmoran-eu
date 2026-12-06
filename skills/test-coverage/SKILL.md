---
name: test-coverage
description: Test coverage analysis and enforcement for 80%+ coverage requirements
origin: ECC
---

# Test Coverage Skill

This skill provides systematic test coverage guidance, thresholds, and analysis patterns to ensure code quality through comprehensive testing.

## When to Activate

Activate this skill when:
- Analyzing test coverage reports
- Setting coverage thresholds for CI/CD
- Identifying uncovered code paths
- Writing tests to meet coverage requirements
- Reviewing pull requests for test completeness
- Setting up coverage tools for new projects

## Core Concepts

### Coverage Types

| Type | Description | Target |
|------|-------------|--------|
| **Line Coverage** | Percentage of executed lines | 80% minimum |
| **Branch Coverage** | Percentage of if/else branches | 80% minimum |
| **Function Coverage** | Percentage of functions called | 80% minimum |
| **Statement Coverage** | Percentage of statements executed | 80% minimum |

### Coverage Thresholds by Code Type

| Code Type | Line Coverage | Branch Coverage |
|-----------|---------------|-----------------|
| Standard code | 80% | 80% |
| Financial calculations | 100% | 100% |
| Authentication logic | 100% | 100% |
| Security-critical code | 100% | 100% |
| Public APIs | 90% | 85% |
| Business logic | 85% | 85% |
| Utility functions | 70% | 70% |

## Coverage Tooling

### JavaScript/TypeScript (Jest/Vitest)

```json
{
  "collectCoverageFrom": [
    "src/**/*.{js,ts,tsx}",
    "!src/**/*.d.ts",
    "!src/**/*.test.{js,ts,tsx}"
  ],
  "coverageThreshold": {
    "global": {
      "branches": 80,
      "functions": 80,
      "lines": 80,
      "statements": 80
    }
  }
}
```

### Python (pytest-cov)

```bash
pytest --cov=src --cov-report=xml --cov-fail-under=80
```

```toml
# pyproject.toml
[tool.coverage.run]
source = ["src"]
omit = ["*/tests/*", "*/__pycache__/*"]

[tool.coverage.report]
fail_under = 80
exclude_lines = [
    "pragma: no cover",
    "def __repr__",
    "raise AssertionError"
]
```

### Go (go test)

```bash
go test -coverprofile=coverage.out ./...
go tool cover -func=coverage.out | grep total
```

### C# (.NET)

```bash
dotnet test /p:CollectCoverage=true /p:CoverletOutputFormat=opencover
```

## Coverage Analysis Patterns

### Identifying Gap Areas

```bash
# Generate HTML coverage report
npm test -- --coverage --coverage-reporter=html
# Open: coverage/lcov-report/index.html
```

### CLI Coverage Commands

```bash
# Jest
npx jest --coverage
npx jest --coverage --coverageReporters=text-summary

# Vitest
npx vitest run --coverage
npx vitest coverage --reporter=text-summary

# Istanbul/nyc
npx nyc --check-coverage --lines 80 --functions 80 --branches 80 npm test
```

### CI Integration

```yaml
# GitHub Actions
- name: Run tests with coverage
  run: npm test -- --coverage
- name: Upload coverage report
  uses: codecov/codecov-action@v3
  with:
    file: ./coverage/lcov.info
    flags: unittests
    fail_ci_if_error: true
```

## Test Writing Guidelines

### Essential Coverage Tests

1. **Happy Path**: Successful execution with valid inputs
2. **Edge Cases**: Boundary values, empty arrays, null/undefined
3. **Error Conditions**: Invalid inputs, exceptions, timeouts
4. **Security Scenarios**: Auth failures, injection attempts
5. **Integration Points**: API calls, database operations

### Coverage Report Interpretation

```javascript
// Example coverage output breakdown
{
  "total": {
    "lines": { "total": 1000, "covered": 820, "skipped": 0, "pct": 82 },
    "statements": { "total": 1000, "covered": 820, "skipped": 0, "pct": 82 },
    "functions": { "total": 100, "covered": 85, "skipped": 0, "pct": 85 },
    "branches": { "total": 200, "covered": 165, "skipped": 0, "pct": 82.5 }
  }
}
```

## Anti-Patterns

### ❌ Coverage Gaming

```javascript
// DON'T DO THIS - Just add tests to pass threshold
test('dummy', () => {
  expect(true).toBe(true); // Not testing actual code
});
```

### ✅ Meaningful Coverage

```javascript
// DO THIS INSTEAD - Test actual behavior
test('calculateTotal returns sum of items', () => {
  const items = [{ price: 10 }, { price: 20 }];
  expect(calculateTotal(items)).toBe(30);
});

test('calculateTotal returns 0 for empty array', () => {
  expect(calculateTotal([])).toBe(0);
});

test('calculateTotal handles negative prices', () => {
  const items = [{ price: 10 }, { price: -5 }];
  expect(calculateTotal(items)).toBe(5);
});
```

### ❌ Skipping Coverage Checks

```json
// DON'T DO THIS - No enforcement
{
  "coverageThreshold": {
    "global": {}
  }
}
```

### ✅ Enforced Coverage

```json
// DO THIS INSTEAD - Fail CI if not met
{
  "coverageThreshold": {
    "global": {
      "branches": 80,
      "functions": 80,
      "lines": 80,
      "statements": 80
    }
  }
}
```

## Best Practices

### Test Structure

1. **Single Responsibility**: One test per behavior
2. **Descriptive Names**: `shouldCalculateTotalFromValidItems`
3. **Arrange-Act-Assert**: Clear three-part structure
4. **Isolated Tests**: No shared state between tests
5. **Fast Execution**: Unit tests under 100ms each

### Coverage Maintenance

1. Run coverage locally before pushing
2. Review uncovered files in PR
3. Add tests for new code paths
4. Remove obsolete tests for deleted code
5. Monitor coverage trend in CI

### Coverage vs Quality

- Coverage measures **execution**, not **quality**
- Aim for meaningful tests, not just high numbers
- 100% coverage doesn't mean 100% quality
- Focus on testing edge cases and errors

## Related Skills

- `tdd-workflow` - Test-driven development workflow ensuring 80%+ test coverage
- `security-review` - OWASP Top 10 security checklist and vulnerability detection
- `security-scan` - Comprehensive security scanning and vulnerability assessment