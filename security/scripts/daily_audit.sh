#!/bin/bash
# Daily Security Audit Script for OpenClaw
# Runs non-root security checks

REPORT_FILE="/tmp/security_audit_$(date +%Y%m%d).txt"
DATE=$(date "+%Y-%m-%d %H:%M:%S")

echo "🔒 DAILY SECURITY AUDIT REPORT" > "$REPORT_FILE"
echo "Generated: $DATE" >> "$REPORT_FILE"
echo "Host: $(hostname)" >> "$REPORT_FILE"
echo "User: $(whoami)" >> "$REPORT_FILE"
echo "=====================================" >> "$REPORT_FILE"
echo "" >> "$REPORT_FILE"

ISSUES_FOUND=0
WARNINGS=0

# 1. Check for failed SSH logins
echo "📊 SSH LOGIN ATTEMPTS" >> "$REPORT_FILE"
echo "---------------------" >> "$REPORT_FILE"
if [ -f "/var/log/auth.log" ]; then
    FAILED_SSH=$(grep "Failed password" /var/log/auth.log 2>/dev/null | wc -l)
    echo "Failed SSH attempts (24h): $FAILED_SSH" >> "$REPORT_FILE"
    if [ "$FAILED_SSH" -gt 10 ]; then
        echo "⚠️  WARNING: High number of failed SSH attempts" >> "$REPORT_FILE"
        ((WARNINGS++))
    fi
else
    echo "Auth log not accessible (requires root)" >> "$REPORT_FILE"
fi
echo "" >> "$REPORT_FILE"

# 2. Check for suspicious processes
echo "🔍 RUNNING PROCESSES" >> "$REPORT_FILE"
echo "-------------------" >> "$REPORT_FILE"
# Filter out false positives (timesyncd, at-spi-bus-launcher, chrome, whoopsie)
SUSPICIOUS_PROCS=$(ps aux | grep -E "\b(nc|netcat|nmap|sqlmap|metasploit|msfconsole|hydra|john|aircrack)" | grep -v grep | grep -v "chrome" | grep -v "at-spi")
if [ -n "$SUSPICIOUS_PROCS" ]; then
    echo "⚠️  WARNING: Suspicious processes detected:" >> "$REPORT_FILE"
    echo "$SUSPICIOUS_PROCS" >> "$REPORT_FILE"
    ((WARNINGS++))
else
    echo "✅ No suspicious processes detected" >> "$REPORT_FILE"
fi
echo "" >> "$REPORT_FILE"

# 3. Check for listening ports
echo "🌐 LISTENING PORTS" >> "$REPORT_FILE"
echo "-----------------" >> "$REPORT_FILE"
if command -v netstat &> /dev/null; then
    netstat -tuln 2>/dev/null | grep LISTEN >> "$REPORT_FILE"
elif command -v ss &> /dev/null; then
    ss -tuln 2>/dev/null | grep LISTEN >> "$REPORT_FILE"
else
    echo "netstat/ss not available" >> "$REPORT_FILE"
fi
echo "" >> "$REPORT_FILE"

# 4. Check file permissions in sensitive directories
echo "🔐 FILE PERMISSIONS CHECK" >> "$REPORT_FILE"
echo "-------------------------" >> "$REPORT_FILE"
SENSITIVE_DIRS=("$HOME/.ssh" "$HOME/.openclaw" "/tmp")
for dir in "${SENSITIVE_DIRS[@]}"; do
    if [ -d "$dir" ]; then
        WORLD_WRITABLE=$(find "$dir" -type f -perm -002 2>/dev/null | head -5)
        if [ -n "$WORLD_WRITABLE" ]; then
            echo "⚠️  WARNING: World-writable files in $dir:" >> "$REPORT_FILE"
            echo "$WORLD_WRITABLE" >> "$REPORT_FILE"
            ((WARNINGS++))
        else
            echo "✅ $dir: No world-writable files" >> "$REPORT_FILE"
        fi
    fi
done
echo "" >> "$REPORT_FILE"

# 5. Check for SSH keys
echo "🔑 SSH KEYS STATUS" >> "$REPORT_FILE"
echo "-----------------" >> "$REPORT_FILE"
SSH_DIR="$HOME/.ssh"
if [ -d "$SSH_DIR" ]; then
    KEY_COUNT=$(find "$SSH_DIR" -name "id_*" -type f ! -name "*.pub" 2>/dev/null | wc -l)
    echo "Private keys found: $KEY_COUNT" >> "$REPORT_FILE"
    
    # Check key permissions
    find "$SSH_DIR" -name "id_*" -type f 2>/dev/null | while read -r key; do
        PERMS=$(stat -c "%a" "$key" 2>/dev/null || stat -f "%Lp" "$key" 2>/dev/null)
        if [ "$PERMS" != "600" ]; then
            echo "⚠️  WARNING: $key has permissions $PERMS (should be 600)" >> "$REPORT_FILE"
            chmod 600 "$key" 2>/dev/null && echo "   🔧 FIXED: Changed to 600" >> "$REPORT_FILE"
            ((ISSUES_FOUND++))
        fi
    done
else
    echo "No .ssh directory found" >> "$REPORT_FILE"
fi
echo "" >> "$REPORT_FILE"

# 6. Check environment for exposed secrets
echo "🕵️  ENVIRONMENT VARIABLES CHECK" >> "$REPORT_FILE"
echo "--------------------------------" >> "$REPORT_FILE"
SECRETS_PATTERNS=("KEY" "TOKEN" "PASSWORD" "SECRET" "API")
FOUND_SECRETS=0
for pattern in "${SECRETS_PATTERNS[@]}"; do
    MATCHES=$(env | grep -i "$pattern" | wc -l)
    if [ "$MATCHES" -gt 0 ]; then
        echo "Found $MATCHES variables containing '$pattern'" >> "$REPORT_FILE"
        ((FOUND_SECRETS+=$MATCHES))
    fi
done
if [ "$FOUND_SECRETS" -eq 0 ]; then
    echo "✅ No obvious secrets in environment" >> "$REPORT_FILE"
fi
echo "" >> "$REPORT_FILE"

# 7. Check disk usage
echo "💾 DISK USAGE" >> "$REPORT_FILE"
echo "-------------" >> "$REPORT_FILE"
df -h 2>/dev/null | grep -E "(Filesystem|/dev/)" >> "$REPORT_FILE"
echo "" >> "$REPORT_FILE"

# 8. Check for recent logins
echo "👤 RECENT LOGINS" >> "$REPORT_FILE"
echo "---------------" >> "$REPORT_FILE"
last -5 2>/dev/null || echo "last command not available" >> "$REPORT_FILE"
echo "" >> "$REPORT_FILE"

# 9. Check OpenClaw specific
echo "🤖 OPENCLAW SECURITY" >> "$REPORT_FILE"
echo "--------------------" >> "$REPORT_FILE"
OPENCLAW_DIR="$HOME/.openclaw"
if [ -d "$OPENCLAW_DIR" ]; then
    # Check workspace permissions
    WORKSPACE_PERMS=$(stat -c "%a" "$OPENCLAW_DIR/workspace" 2>/dev/null || stat -f "%Lp" "$OPENCLAW_DIR/workspace" 2>/dev/null)
    echo "Workspace permissions: $WORKSPACE_PERMS" >> "$REPORT_FILE"
    
    # Check for .secrets directory
    if [ -d "$OPENCLAW_DIR/workspace/.secrets" ]; then
        SECRETS_PERMS=$(stat -c "%a" "$OPENCLAW_DIR/workspace/.secrets" 2>/dev/null || stat -f "%Lp" "$OPENCLAW_DIR/workspace/.secrets" 2>/dev/null)
        echo ".secrets directory permissions: $SECRETS_PERMS" >> "$REPORT_FILE"
        if [ "$SECRETS_PERMS" != "700" ]; then
            echo "⚠️  WARNING: .secrets directory has permissions $SECRETS_PERMS (should be 700)" >> "$REPORT_FILE"
            chmod 700 "$OPENCLAW_DIR/workspace/.secrets" 2>/dev/null && echo "   🔧 FIXED: Changed to 700" >> "$REPORT_FILE"
            ((ISSUES_FOUND++))
        fi
    fi
fi
echo "" >> "$REPORT_FILE"

# Summary
echo "=====================================" >> "$REPORT_FILE"
echo "📋 SUMMARY" >> "$REPORT_FILE"
echo "=====================================" >> "$REPORT_FILE"
echo "Issues auto-fixed: $ISSUES_FOUND" >> "$REPORT_FILE"
echo "Warnings: $WARNINGS" >> "$REPORT_FILE"
if [ "$ISSUES_FOUND" -eq 0 ] && [ "$WARNINGS" -eq 0 ]; then
    echo "✅ All checks passed" >> "$REPORT_FILE"
fi
echo "" >> "$REPORT_FILE"
echo "Report saved to: $REPORT_FILE" >> "$REPORT_FILE"

# Output for cron
if [ "$ISSUES_FOUND" -gt 0 ] || [ "$WARNINGS" -gt 0 ]; then
    echo "SECURITY_ISSUES:$ISSUES_FOUND:$WARNINGS"
fi

cat "$REPORT_FILE"
