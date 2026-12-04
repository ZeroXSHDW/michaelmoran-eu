import js from '@eslint/js';
import tseslint from 'typescript-eslint';
import astro from 'eslint-plugin-astro';

export default tseslint.config(
  js.configs.recommended,
  ...tseslint.configs.recommendedTypeChecked,
  ...astro.configs.recommended,
  {
    files: ['**/*.{ts,tsx,astro}'],
    ignores: ['eslint.config.mjs', 'scripts/**/*.mjs', 'scripts/**/*.py', 'astro.config.mjs', 'tests/visual/**', 'playwright.config.ts', 'tests/**/*.mjs'],
    languageOptions: {
      parserOptions: {
        project: ['./tsconfig.json'],
        tsconfigRootDir: import.meta.dirname,
      },
    },
    rules: {
      '@typescript-eslint/no-unused-vars': ['error', { argsIgnorePattern: '^_', varsIgnorePattern: '^_' }],
      '@typescript-eslint/consistent-type-imports': 'error',
      '@typescript-eslint/no-floating-promises': 'warn',
      '@typescript-eslint/no-unsafe-assignment': 'off',
      '@typescript-eslint/no-unsafe-member-access': 'off',
      '@typescript-eslint/no-unsafe-call': 'off',
      '@typescript-eslint/no-require-imports': 'off',
      '@typescript-eslint/no-unsafe-return': 'off',
    },
  },
  {
    ignores: ['dist/', 'node_modules/', '.astro/', 'out/', '.opencode/', 'coverage/', '.wrangler/', 'eslint.config.mjs', 'scripts/**/*.mjs', 'scripts/**/*.py', 'astro.config.mjs', 'tests/visual/**', 'playwright.config.ts', 'tests/**/*.mjs'],
  }
);
