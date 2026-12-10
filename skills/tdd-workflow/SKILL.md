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
- Setting up test infrastructure for new projects
- Onboarding new team members to testing practices

## Core Concepts

### TDD Cycle (RED → GREEN → REFACTOR)

1. **RED**: Write a failing test FIRST
2. **GREEN**: Write minimal code to pass the test
3. **REFACTOR**: Improve code while keeping tests green
4. **REPEAT**: Continue until feature complete

### Why TDD Works

- **Design Improvement**: Tests force better code structure
- **Bug Prevention**: Bugs caught before they exist
- **Documentation**: Tests serve as living documentation
- **Confidence**: Safe refactoring with test safety net
- **Regression Prevention**: Changes don't break existing behavior

## Coverage Requirements

| Code Type | Minimum |
|-----------|---------|
| Standard code | 80% |
| Financial calculations | 100% |
| Authentication logic | 100% |
| Security-critical code | 100% |
| Public APIs | 90% |
| Business logic | 85% |
| Utility functions | 70% |

## Test Types to Include

- **Unit Tests**: Individual functions, utilities, components
- **Integration Tests**: API endpoints, database operations
- **Edge Cases**: Empty, null, max values, boundaries
- **Error Conditions**: Invalid inputs, network failures
- **Security Scenarios**: Auth failures, injection attempts

## TDD Workflow Examples

### Example 1: Simple Function

#### RED Phase
```javascript
// Write failing test first
import { calculateTotal } from './cart';

test('calculateTotal returns sum of item prices', () => {
  const items = [{ price: 10 }, { price: 20 }];
  expect(calculateTotal(items)).toBe(30);
});

// Run test - FAILS: ReferenceError: calculateTotal is not defined
```

#### GREEN Phase
```javascript
// Write minimal implementation
export function calculateTotal(items) {
  return items.reduce((sum, item) => sum + item.price, 0);
}

// Run test - PASSES
```

#### REFACTOR Phase
```javascript
// Add edge case handling
export function calculateTotal(items) {
  if (!items || !Array.isArray(items)) {
    return 0;
  }
  return items.reduce((sum, item) => sum + (item.price || 0), 0);
}

// Add additional tests during refactoring
test('calculateTotal handles empty array', () => {
  expect(calculateTotal([])).toBe(0);
});

test('calculateTotal handles null input', () => {
  expect(calculateTotal(null)).toBe(0);
});
```

### Example 2: API Endpoint (Integration Test)

#### RED Phase
```javascript
import request from 'supertest';
import { app } from '../src/app';

describe('POST /api/users', () => {
  it('creates a user with valid data', async () => {
    const response = await request(app)
      .post('/api/users')
      .send({ name: 'John', email: 'john@example.com' });
    
    expect(response.status).toBe(201);
    expect(response.body).toHaveProperty('id');
    expect(response.body.name).toBe('John');
  });
});
```

#### GREEN Phase
```javascript
// Minimal route handler
app.post('/api/users', (req, res) => {
  const { name, email } = req.body;
  res.status(201).json({ id: 1, name, email });
});
```

### Example 3: Class with Dependencies

#### RED Phase
```javascript
// Test uses dependency injection
test('OrderService calculates tax correctly', () => {
  const taxCalculator = { calculate: jest.fn().mockReturnValue(10) };
  const orderService = new OrderService(taxCalculator);
  
  const tax = orderService.getTaxForOrder({ subtotal: 100 });
  expect(tax).toBe(10);
  expect(taxCalculator.calculate).toHaveBeenCalledWith(100);
});
```

#### GREEN Phase
```javascript
export class OrderService {
  constructor(taxCalculator) {
    this.taxCalculator = taxCalculator;
  }
  
  getTaxForOrder(order) {
    return this.taxCalculator.calculate(order.subtotal);
  }
}
```

## Test Structure Best Practices

### AAA Pattern (Arrange-Act-Assert)

```javascript
test('should validate email format', () => {
  // ARRANGE
  const email = 'invalid-email';
  const validator = new EmailValidator();
  
  // ACT
  const result = validator.isValid(email);
  
  // ASSERT
  expect(result).toBe(false);
});
```

### Single Responsibility Principle

```javascript
// GOOD: One test per behavior
test('calculateTotal returns correct sum', () => { /* ... */ });
test('calculateTotal handles null input', () => { /* ... */ });
test('calculateTotal handles empty array', () => { /* ... */ });

// AVOID: Testing multiple behaviors in one test
test('calculateTotal works correctly', () => {
  // Tests sum, null handling, empty array - too broad
});
```

## Advanced TDD Techniques

### Test-Driven Bug Fixing

1. **Write a test that reproduces the bug**
2. **Run test - watch it fail**
3. **Fix the bug**
4. **Run test - watch it pass**
5. **Ensure all other tests still pass**

### Outside-In Development

For complex features, start with high-level integration tests:

```javascript
// Start with acceptance test
test('complete checkout flow', async () => {
  // Test the entire user journey
});

// Then implement with unit tests
test('PaymentProcessor processes valid card', () => { /* ... */ });
test('PaymentProcessor rejects invalid card', () => { /* ... */ });
```

### Test Doubles

Use appropriate test doubles based on what you're testing:

| Type | Use Case |
|------|----------|
| **Fake** | Working stub with fake DB |
| **Stub** | Pre-programmed return values |
| **Mock** | Verify interactions |
| **Spy** | Verify calls + record history |
| **Dummy** | Satisfy parameter (never used) |

```javascript
// Example with mock
const repository = {
  findById: jest.fn().mockResolvedValue({ id: 1, name: 'Test' }),
  save: jest.fn()
};

await userService.getUser(1);

expect(repository.findById).toHaveBeenCalledWith(1);
```

## Common Pitfalls to Avoid

### ❌ Skipping the RED Phase
```javascript
// WRONG: Writing code first, then tests
function calculateTotal(items) { /* implementation */ }
test('it works', () => { /* test after */ });
```

### ✅ Proper RED Phase
```javascript
// RIGHT: Test first, then implementation
test('calculateTotal returns sum', () => { /* failing test */ });
function calculateTotal(items) { /* then implement */ }
```

### ❌ Overly Complex Tests
```javascript
// AVOID: Testing too much in one test
test('everything', () => {
  // Tests 10 different behaviors
});
```

### ✅ Focused Tests
```javascript
// PREFER: One test per behavior
test('validates email format', () => { /* ... */ });
test('validates phone format', () => { /* ... */ });
```

## Tooling Configuration

### Jest Configuration
```javascript
// jest.config.js
module.exports = {
  testEnvironment: 'node',
  collectCoverageFrom: [
    'src/**/*.{js,ts,tsx}',
    '!src/**/*.d.ts',
    '!src/**/*.test.{js,ts,tsx}'
  ],
  coverageThreshold: {
    global: {
      branches: 80,
      functions: 80,
      lines: 80,
      statements: 80
    }
  }
};
```

### Vitest Configuration
```javascript
// vitest.config.ts
import { defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    environment: 'node',
    coverage: {
      reporter: ['text', 'json', 'html'],
      thresholds: {
        branches: 80,
        functions: 80,
        lines: 80,
        statements: 80
      }
    }
  }
});
```

## Related Skills

- `test-coverage` - Test coverage analysis and enforcement for 80%+ coverage requirements
- `security-review` - OWASP Top 10 security checklist and vulnerability detection
- `security-scan` - Comprehensive security scanning and vulnerability assessment