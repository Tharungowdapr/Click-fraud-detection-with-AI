# AegisClick Threat Model

## Assets
- Click event data (user behavior, device, IP)
- User accounts and credentials
- Model artifacts and configuration
- Audit logs

## Threats (STRIDE)

### Spoofing
- Stolen JWT tokens (mitigated: short TTL, RBAC)
- Credential stuffing (mitigated: rate limiting on login)

### Tampering
- Modified click payloads (mitigated: server strips provenance fields)
- Model poisoning via feedback (mitigated: human approval required for all blocks)
- SQL injection (mitigated: parameterized queries)

### Repudiation
- Missing audit trail (mitigated: audit_log table for all destructive actions)

### Information Disclosure
- Tokens in localStorage (risk: XSS) — deferred to HttpOnly cookie migration
- WebSocket token in query string (risk: log exposure) — deferred to ticket auth
- Raw IPs in logs (mitigated: hash_ip, mask_ip available)

### Denial of Service
- Rate limiting on API and login endpoints
- Bounded queues and state

### Evasion
- Mimicry bots with human-like timing
- IP/device rotation
- Slow-and-low attacks below thresholds
- Model poisoning of online learner

## Mitigations
- RBAC: viewer < analyst < admin
- Rate limiting: per-IP token bucket
- Input validation: Pydantic schemas, bounded inputs
- Security headers: CSP, X-Frame-Options, X-Content-Type-Options
- Secrets from environment only, never in config files