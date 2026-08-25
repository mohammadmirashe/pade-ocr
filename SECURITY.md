# Security Policy

## Reporting a vulnerability

Do not disclose credentials, confidential documents, or exploitable details in a public issue. Use GitHub private vulnerability reporting. If unavailable, contact the maintainer through a private channel listed in the repository profile.

Include the affected version, impact, minimal reproduction, and mitigation. Use synthetic data whenever possible.

## Credentials and documents

PADE reads cloud credentials from environment variables. Real values must never appear in source, examples, logs, fixtures, or issue attachments. Any credential previously exposed must be revoked at the provider; deleting it later does not erase Git history.

Local adaptive extraction does not select a cloud engine. The `llamaparse` engine is an explicit external transfer and must only be used when the operator is authorized to send the document.

## Supported versions

The project is pre-1.0. Security fixes target the latest revision until a formal release policy is published.

