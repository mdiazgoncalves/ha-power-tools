# Security policy

HA Power Tools is experimental. Test it on a non-production Home Assistant
instance first. Like any custom integration, it executes inside Home Assistant
Core and inherits its access. It does not request tokens, contact external
services, or open network ports.

It only changes the acknowledgement of two explicitly selected non-fixable
administrative warnings. Supervisor health checks and critical repairs remain
unchanged.

Report suspected vulnerabilities privately through GitHub's Security tab.
Do not post credentials, tokens, private keys or sensitive logs in public issues.
