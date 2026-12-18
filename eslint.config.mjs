// Lesson code is what learners copy, so it is held to a production bar: strict typed lint + Playwright's own rules.
import { defineConfig } from 'eslint/config';
import js from '@eslint/js';
import tseslint from 'typescript-eslint';
import playwright from 'eslint-plugin-playwright';
import globals from 'globals';

export default defineConfig(
  { ignores: ['node_modules/', '_site/', '_preview/', 'playwright-report/', 'test-results/'] },
  js.configs.recommended,
  ...tseslint.configs.strictTypeChecked,
  ...tseslint.configs.stylisticTypeChecked,
  {
    languageOptions: {
      parserOptions: {
        projectService: { allowDefaultProject: ['eslint.config.mjs'] },
        tsconfigRootDir: import.meta.dirname,
      },
    },
  },
  {
    // the site's own script: plain browser JavaScript, linted without types
    files: ['site/**/*.js'],
    ...tseslint.configs.disableTypeChecked,
  },
  { files: ['site/**/*.js'], languageOptions: { globals: globals.browser, sourceType: 'script' } },
  {
    files: ['days/**/*.ts', 'site/tests/**/*.ts'],
    ...playwright.configs['flat/recommended'],
    rules: {
      ...playwright.configs['flat/recommended'].rules,
      'playwright/no-wait-for-timeout': 'error', // no fixed sleeps: wait for the thing, not the clock
      'playwright/no-force-option': 'error',
      'playwright/no-networkidle': 'error',
      'playwright/prefer-web-first-assertions': 'error',
      'playwright/no-element-handle': 'error',
      'playwright/no-eval': 'error',
      'playwright/no-page-pause': 'error',
      'playwright/no-focused-test': 'error',
      'playwright/no-skipped-test': ['error', { allowConditional: true }],
      'playwright/expect-expect': 'error',
      'playwright/prefer-locator': 'error',
      'playwright/no-raw-locators': ['error', { allowed: ['html'] }], // role, label, text, test id locators only
    },
  },
);
