---
name: security
description: "Daily security auditing and monitoring for OpenClaw workspace. Automated scans for vulnerabilities, suspicious activity, and permission issues."
metadata:
  {
    "openclaw":
      {
        "emoji": "🔒",
        "requires": { "bins": ["bash", "ps", "netstat|ss", "df", "last"] },
      },
  }
---

# Security Skill

Automated daily security auditing for the OpenClaw workspace environment.

## Daily Audit (3 AM)

Runs automatically via cron at 3:00 AM America/Chicago time.

### What's Checked

| Check | Description |
|-------|-------------|
| 🔐 SSH Logins | Failed authentication attempts |
| 🔍 Processes | Suspicious running processes |
| 🌐 Ports | Listening network services |
| 📁 File Permissions | World-writable files in sensitive dirs |
| 🔑 SSH Keys | Key file permissions |
| 🕵️ Environment | Exposed secrets in env vars |
| 💾 Disk Usage | Storage health |
| 👤 Logins | Recent user sessions |
| 🤖 OpenClaw | Workspace and secrets directory perms |

### Auto-Fixes Applied

- SSH key permissions → 600
- .secrets directory → 700

### Report Location

```
/tmp/security_audit_YYYYMMDD.txt
```

## Manual Run

```bash
# Run audit now
/home/midas/.openclaw/workspace/skills/security/scripts/daily_audit.sh

# View latest report
ls -lt /tmp/security_audit_*.txt | head -1 | awk '{print $NF}' | xargs cat
```

## Morning Briefing Integration

Security status automatically included in 7 AM daily briefing:
- 🔒✅ All clear
- ⚠️ Issues detected (with count)

## Response Levels

| Level | Action |
|-------|--------|
| ✅ All Clear | Brief mention in briefing |
| ⚠️ Warnings | Listed in briefing, monitor |
| 🚨 Critical | Immediate Telegram alert |

## Common Issues

**False Positives:**
- Chrome processes (legitimate browser automation)
- System services (timesyncd, at-spi)

**Real Threats:**
- Multiple failed SSH attempts
- Unknown listening ports
- World-writable sensitive files
- Keys with wrong permissions
