# GymOS Frappe

Multi-branch gym management for Frappe/ERPNext v16. This repository owns tenant-aware
gym operations, member APIs, billing hooks, attendance ingestion, permissions, and
scheduled jobs. ERPNext remains the source of truth for accounting and inventory.

## Install

```bash
bench get-app https://github.com/Rohitkumarthongar/gymos-frappe
bench --site your-site install-app gymos
bench --site your-site migrate
```

See `docs/INSTALLATION.md` for production configuration.

## Core security model

- Every operational record is scoped to a Gym Organization and Gym Branch.
- Member APIs derive identity from the authenticated Frappe session.
- Device ingestion uses a per-device secret, timestamp, nonce, and HMAC-SHA256.
- Secrets are stored with Frappe password fields and never returned by APIs.
- Attendance events are idempotent through a unique external event ID.

## License

GNU GPL v3.
