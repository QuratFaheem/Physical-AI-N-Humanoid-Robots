// @ts-check

/** @type {import('@types/eslint').Linter.Config} */
module.exports = {
  root: true,
  extends: [
    '@docusaurus',
    'prettier',
  ],
  plugins: [
    'react',
  ],
  env: {
    browser: true,
    node: true,
  },
  parserOptions: {
    ecmaVersion: 'latest',
    sourceType: 'module',
  },
  rules: {
    'prettier/prettier': 'error',
    'react/jsx-uses-react': 'error',
    'react/jsx-uses-vars': 'error',
  },
};