# Production installation

## Requirements

- Frappe Framework v16
- ERPNext v16
- MariaDB, Redis, Node, Yarn and Bench versions supported by Frappe v16
- HTTPS endpoint for the PWA and biometric agent

## Commands

```bash
bench get-app https://github.com/Rohitkumarthongar/gymos-frappe
bench --site gym.example.com install-app gymos
bench --site gym.example.com migrate
bench --site gym.example.com enable-scheduler
```

Create the five GymOS roles if they are not imported as fixtures, then configure User
Permissions for each employee's allowed Gym Branch records.

## Device enrollment

Create a `Gym Biometric Device`, copy its generated secret once into the agent environment,
and never commit it. Device clocks must be synchronized with NTP. Rotate the secret if a
computer is lost or compromised.

## Production checklist

- TLS enabled and HTTP redirected to HTTPS
- Worker and scheduler processes healthy
- Database and files backed up off-site
- Error monitoring and uptime alerts enabled
- Razorpay webhook signatures verified before enabling payment capture
- Rate limiting configured at the reverse proxy
- CORS restricted to the member PWA origin
- Administrator account protected with 2FA
