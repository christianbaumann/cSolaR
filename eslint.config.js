import js from '@eslint/js';
import globals from 'globals';

export default [
  {
    ignores: [
      '.agents/',
      '.features-gen/',
      'test-results/',
      'playwright-report/',
      'vendor/',
      '.venv/',
      'web/public/assets/vendor/',
    ],
  },
  js.configs.recommended,
  { languageOptions: { globals: globals.node } },
  { files: ['web/public/**/*.js'], languageOptions: { globals: globals.browser } },
  { files: ['web/public/sw.js'], languageOptions: { globals: globals.serviceworker } },
];
