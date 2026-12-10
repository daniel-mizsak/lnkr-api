# <div align="center">🔗 lnkr-api</div>

<div align="center">
    <kbd>
        <a href="https://github.com/daniel-mizsak/lnkr-api/actions/workflows/ci.yml" target="_blank"><img src="https://github.com/daniel-mizsak/lnkr-api/actions/workflows/ci.yml/badge.svg" alt="build status"></a>
        <a href="https://codecov.io/gh/daniel-mizsak/lnkr-api" target="_blank"><img src="https://codecov.io/gh/daniel-mizsak/lnkr-api/graph/badge.svg?token=XKVAGIMLP0" alt="codecov"></a>
        <a href="https://github.com/daniel-mizsak/lnkr-api/blob/main/LICENSE" target="_blank"><img src="https://img.shields.io/github/license/daniel-mizsak/lnkr-api" alt="license"></a>
    </kbd>
</div>

## Overview

Link manager REST API.

## Getting started

### Technology Stack and Features

#### Application

- [FastAPI](https://fastapi.tiangolo.com) for the Python backend API.
- [Pydantic](https://docs.pydantic.dev) for the data validation and configuration management.
- [PostgreSQL](https://www.postgresql.org) as the SQL database.
- [SQLAlchemy](https://www.sqlalchemy.org) for the Python SQL database interactions (ORM).
- [Alembic](https://alembic.sqlalchemy.org) for database migrations.
- [Redis](https://redis.io) for caching.
- [GeoLite2](https://www.maxmind.com) for IP-based geolocation.
- [Resend](https://resend.com)'s SMTP for passwordless email-based registration.
- [JWT](https://www.jwt.io) (JSON Web Token) for endpoint authentication.
- [Pytest](https://pytest.org) for testing.

#### CI/CD and Deployment

- [Just](https://just.systems) as the command runner.
- [Docker Compose](https://www.docker.com) for development and production.
- [GitHub Actions](https://docs.github.com/en/actions) for CI/CD.
- [Traefik](https://traefik.io) for reverse proxy.
- [Ansible](https://www.ansible.com) for provisioning and configuration management.
- [Pulumi](https://www.pulumi.com) for infrastructure as code.
- [1Password](https://1password.com) for secrets management.
- [Age](https://age-encryption.org) and [Rclone](https://rclone.org) for encrypted backups.
- [Healthchecks](https://healthchecks.io) for monitoring successful runs of scheduled tasks.

### Development

Docker must be running for running tests and for deploying the application locally.
Setup Python virtual environment for development:

```bash
just install
```

Run quality assurance checks:

```bash
just check-all
```

Run the application locally using Docker Compose:

```bash
just deploy-development
```

### Staging and Production

Staging and production run on Ubuntu VPSs provisioned and hardened with [vps-setup](https://github.com/mlops-top/vps-setup).

Create R2 bucket for backups:

```bash
just pulumi-staging-stack-init
just pulumi-staging up

just pulumi-production-stack-init
just pulumi-production up
```

Deploy a published image:

```bash
just deploy-staging <version>
just deploy-production <version>
```

`<version>` accepts one of the following references:

- `v1.2.0`: tag pushed by the CD workflow when a GitHub release is published.
- `sha-<commit>`: tag pushed by a manual CD workflow run, naming the full Git commit SHA the image was built from.

### Secret generation

Access token:

```bash
openssl rand -hex 32
```

File encryption:

```bash
age-keygen
```

### Future improvements

#### Features

- Add sorting links by click count.
- Add a callback URL to the request login token endpoint and include it in the login URL?
- Send email to confirm account deletion, with a link that calls the account deletion endpoint and redirects to a success page.
- Allow users to reset click data for their links.
- Make "reused links" show confirmation page before redirecting.

#### Codebase and infrastructure improvements

- Manage staging and production Cloudflare DNS records with Pulumi, importing existing records and protecting sensitive values with 1Password and Pulumi secrets.
- Replace Traefik's TLS-ALPN challenge with a [Cloudflare DNS-01 challenge](https://go-acme.github.io/lego/dns/cloudflare/) using a scoped API token, because Cloudflare proxying prevents the current TLS challenge from reaching Traefik and leaves it serving a default self-signed certificate. Verify certificate issuance and renewal, then enable Cloudflare Full (strict) to validate the origin certificate.
- Review access logs and exception tracebacks for sensitive information before broader production use.
- Include the same unique request id in all API and service logs for each request, so related log entries are easy to find when multiple requests run at the same time.
- Move login email sending and retries to a durable background worker so requests do not wait for SMTP. Save the token and email job together using a transactional outbox, return `202 Accepted` after committing, and preserve idempotency and token expiry handling across retries.
- Unify and improve header policies (such as `Cache-Control`).
- Document all possible response schemas in OpenAPI for each endpoint, including error responses, status codes, and response headers.
- Update versioning to use header instead of /v1 versioning.
- Add dedicated concurrency tests with separate database sessions and controlled synchronization to verify race-condition handling.
- Add test to validate database migrations.
- Automate staging deployment when a GitHub push occurs to the main branch and production deployment when a release is created.
- Rehearse restoring an encrypted backup and document deployment, recovery, and rollback steps. Use the same pinned release image for the application and database migrations instead of `latest`.
- Use `secrets_dir="/run/secrets"` for Docker secrets in production.

<hr>

<div align="center">
    <strong>⭐ Star the repository if you found it useful ⭐</strong>
    <br>
    <a href="https://github.com/daniel-mizsak/repository-template" target="_blank">Repository Template</a> |
    <a href="https://github.com/daniel-mizsak/workflows" target="_blank">Reusable Workflows</a> |
    <a href="https://github.com/daniel-mizsak/mtjd" target="_blank">Development Environment </a>
</div>
