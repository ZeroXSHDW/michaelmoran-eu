---
name: tdd-workflow
description: Test-driven development workflow ensuring 80%+ test coverage
origin: ECC
---

# TDD Workflow Skill

This skill enforces strict test-driven development with 80%+ test coverage.

## When to Activate

Activate this skill when:
- Writing new features
- Fixing bugs
- Refactoring code
- Adding tests for existing functionality

## Core Concepts

### TDD Cycle (RED → GREEN → REFACTOR)

1. **RED**: Write a failing test FIRST
2. **GREEN**: Write minimal code to pass the test
3. **REFACTOR**: Improve code while keeping tests green
4. **REPEAT**: Continue until feature complete

## Coverage Requirements

| Code Type | Minimum |
|-----------|---------|
| Standard code | 80% |
| Financial calculations | 100% |
| Authentication logic | 100% |
| Security-critical code | 100% |

## Test Types to Include

- **Unit Tests**: Individual functions, utilities, components
- **Edge Cases**: Empty, null, max values, boundaries
- **Error Conditions**: Invalid inputs, network failures
- **Integration Tests**: API endpoints, database operations

## Examples

### RED Phase
```javascript
// Write failing test first
test('calculateTotal returns sum of items', () => {
  const items = [{ price: 10 }, { price: 20 }];
  expect(calculateTotal(items)).toBe(30);
});
// Run test - should FAIL
```

### GREEN Phase
```javascript
// Write minimal code to pass
function calculateTotal(items) {
  return items.reduce((sum, item) => sum + item.price, 0);
}
// Run test - should PASS
```

### REFACTOR Phase
```javascript
// Improve while keeping tests green
function calculateTotal(items) {
  if (!items || !Array.isArray(items)) {
    return 0;
  }
  return items.reduce((sum, { price }) => sum + (price || 0), 0);
}
```

## Related Skills
- `test-coverage` - Test coverage analysis and enforcement for 80%+ coverage requirements