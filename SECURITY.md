# Security policy

## Reporting a vulnerability

Please do not open a public issue for credentials, personal data, or access-control vulnerabilities. Contact the repository owner privately through the contact method listed on the GitHub profile.

## Data handling

This repository must never contain:

- Telegram bot tokens or administrator identifiers;
- student names, Telegram IDs, messages, or progress records;
- homework submissions or uploaded learning materials;
- deployment environment files or database backups.

Use `.env.example` only as a list of required variables. Rotate a credential immediately if it is ever committed, even if the commit is later removed.
