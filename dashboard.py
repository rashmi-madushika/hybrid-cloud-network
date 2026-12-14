from flask import Flask, render_template_string
import paramiko
import smtplib
from email.mime.text import MIMEText
import subprocess
import hashlib

app = Flask(__name__)

# --- Configurations (Replace with your own values / environment variables) ---
PFSENSE_IP = "10.10.10.1"
PFSENSE_USER = "admin"
PFSENSE_PASS = "YOUR_PFSENSE_PASSWORD"

GMAIL_USER = "your_email@example.com"
GMAIL_APP_PASS = "YOUR_APP_PASSWORD"
RECEIVER_EMAIL = "your_email@example.com"

# --- VPN Tunnel IPs ---
KANDY_PRIMARY_IP = "172.16.100.2"  # con1
KANDY_BACKUP_IP = "172.16.100.6"   # con2
AWS_PRIMARY_IP = "47.129.22.127"   # con3
AWS_BACKUP_IP = "52.74.123.14"     # con4

# State Management for Email Alerts
state = {
    "aws_failover_alerted": False,
    "kandy_failover_alerted": False,
    "last_snort_hash": ""
}

# --- Dashboard HTML/CSS ---
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Hybrid Cloud NOC Dashboard</title>
    <meta http-equiv="refresh" content="5">
    <style>
        body { background: #121212; color: #fff; font-family: 'Segoe UI', Tahoma, sans-serif; padding: 20px; }
        h1 { text-align: center; color: #00d2ff; margin-bottom: 30px; }
        .container { display: flex; gap: 20px; flex-wrap: wrap; }
        .card { background: #1e1e2f; padding: 20px; border-radius: 10px; flex: 1; min-width: 300px; border-top: 4px solid #3a3a5c; box-shadow: 0 4px 15px rgba(0,0,0,0.5); }
        .up { color: #00ff00; font-weight: bold; text-shadow: 0 0 5px #00ff00; }
        .down { color: #ff3333; font-weight: bold; text-shadow: 0 0 5px #ff3333; }
        .log-box { background: #000; color: #0f0; padding: 15px; height: 180px; overflow-y: auto; font-family: monospace; border: 1px solid #333; border-radius: 8px; }
        .block-box { background: #1a0000; color: #ff5555; padding: 15px; height: 180px; overflow-y: auto; font-family: monospace; border: 1px solid #550000; border-radius: 8px; }
        hr { border: 1px solid #333; margin: 15px 0; }
    </style>
</head>
<body>
    <h1>🛡️ Centralized Security & Failover Dashboard</h1>
    <div class="container">
        <div class="card">
            <h2>🏢 Kandy Branch Link</h2>
            <p>Primary Tunnel (con1): <span class="{{ 'up' if kan_pri == 'UP' else 'down' }}">{{ kan_pri }}</span></p>
            <p>Backup Tunnel (con2): <span class="{{ 'up' if kan_sec == 'UP' else 'down' }}">{{ kan_sec }}</span></p>
            <hr>
            {% if kan_pri == 'UP' %}
                <p style="color: #00d2ff;">Status: Normal (Traffic via Primary)</p>
            {% elif kan_pri == 'DOWN' and kan_sec == 'UP' %}
                <p style="color: #ffaa00; font-weight: bold;">⚠️ Failover Active (Traffic via Backup)</p>
            {% else %}
                <p style="color: red; font-weight: bold;">🚨 TOTAL OUTAGE (Both Links Down)</p>
            {% endif %}
        </div>
        <div class="card">
            <h2>☁️ AWS Cloud Link</h2>
            <p>Primary Tunnel (con3): <span class="{{ 'up' if aws_pri == 'UP' else 'down' }}">{{ aws_pri }}</span></p>
            <p>Backup Tunnel (con4): <span class="{{ 'up' if aws_sec == 'UP' else 'down' }}">{{ aws_sec }}</span></p>
            <hr>
            {% if aws_pri == 'UP' %}
                <p style="color: #00d2ff;">Status: Normal (Traffic via Primary)</p>
            {% elif aws_pri == 'DOWN' and aws_sec == 'UP' %}
                <p style="color: #ffaa00; font-weight: bold;">⚠️ Failover Active (Traffic via Backup)</p>
            {% else %}
                <p style="color: red; font-weight: bold;">🚨 TOTAL OUTAGE (Both Links Down)</p>
            {% endif %}
        </div>
    </div>
    <div class="container" style="margin-top: 20px;">
        <div class="card" style="border-top: 4px solid #ffaa00;">
            <h2>⚠️ Recent Snort Alerts</h2>
            <div class="log-box">
                {% for log in logs %}
                    <div>&gt; {{ log }}</div>
                {% else %}
                    <div style="color: #888;">No recent alerts found.</div>
                {% endfor %}
            </div>
        </div>
        <div class="card" style="border-top: 4px solid #ff3333;">
            <h2>🚫 Blocked Attackers (snort2c)</h2>
            <div class="block-box">
                {% for ip in blocked_ips %}
                    <div>[BLOCKED] =&gt; {{ ip }}</div>
                {% else %}
                    <div style="color: #888;">No IPs are currently blocked.</div>
                {% endfor %}
            </div>
        </div>
    </div>
</body>
</html>
"""

# --- Backend Logic ---
def check_ping(ip):
    try:
        result = subprocess.run(
            ['ping', '-c', '1', '-W', '1', ip],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        return "UP" if result.returncode == 0 else "DOWN"
    except Exception:
        return "DOWN"

def check_aws_vpn_via_ssh():
    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(PFSENSE_IP, username=PFSENSE_USER, password=PFSENSE_PASS, timeout=3)
        print("✅ Successfully connected to pfSense via SSH!")
        _, stdout, _ = ssh.exec_command('ipsec status')
        output = stdout.read().decode()
        ssh.close()

        a_pri = "DOWN"
        a_sec = "DOWN"

        for line in output.split('\n'):
            if "con3" in line and "ESTABLISHED" in line:
                a_pri = "UP"
            if "con4" in line and "ESTABLISHED" in line:
                a_sec = "UP"
        return a_pri, a_sec
    except Exception as e:
        print(f"❌ SSH Connection Error: {e}")
        return "DOWN", "DOWN"

def get_snort_logs():
    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(PFSENSE_IP, username=PFSENSE_USER, password=PFSENSE_PASS, timeout=3)
        _, stdout, _ = ssh.exec_command('tail -n 10 /var/log/snort/*/alert 2>/dev/null || echo "No alerts found"')
        logs = [line.strip() for line in stdout.readlines() if line.strip()]
        ssh.close()
        return logs[-10:] if logs else ["No recent alerts."]
    except Exception:
        return ["System Info: Waiting for firewall connection..."]

def get_blocked_ips():
    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(PFSENSE_IP, username=PFSENSE_USER, password=PFSENSE_PASS, timeout=3)
        _, stdout, _ = ssh.exec_command('pfctl -t snort2c -T show 2>/dev/null')
        blocked = [line.strip() for line in stdout.readlines() if line.strip()]
        ssh.close()
        return blocked if blocked else ["No IPs currently blocked."]
    except Exception:
        return ["Error fetching blocked IPs."]

def send_email(subject, body):
    try:
        msg = MIMEText(body)
        msg['Subject'] = subject
        msg['From'] = GMAIL_USER
        msg['To'] = RECEIVER_EMAIL
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as s:
            s.login(GMAIL_USER, GMAIL_APP_PASS)
            s.sendmail(GMAIL_USER, RECEIVER_EMAIL, msg.as_string())
        print("📧 Email Sent Successfully!")
    except Exception as e:
        print(f"❌ Failed to send email: {e}")

@app.route('/')
def dashboard():
    global state

    kan_pri = check_ping(KANDY_PRIMARY_IP)
    kan_sec = check_ping(KANDY_BACKUP_IP)
    aws_pri, aws_sec = check_aws_vpn_via_ssh()

    logs = get_snort_logs()
    blocked_ips = get_blocked_ips()

    current_snort_hash = hashlib.md5("".join(logs).encode()).hexdigest()

    # Failover Alert Logic
    if kan_pri == "DOWN" and kan_sec == "UP" and not state["kandy_failover_alerted"]:
        send_email(
            "🚨 URGENT: Kandy VPN Failover Triggered!",
            "Kandy Primary VPN (con1) is Down! Traffic successfully rerouted via Backup VPN (con2)."
        )
        state["kandy_failover_alerted"] = True
    elif kan_pri == "UP":
        state["kandy_failover_alerted"] = False

    if aws_pri == "DOWN" and aws_sec == "UP" and not state["aws_failover_alerted"]:
        send_email(
            "🚨 URGENT: AWS VPN Failover Triggered!",
            "AWS Primary VPN (con3) is Down! Traffic successfully rerouted via Backup VPN (con4)."
        )
        state["aws_failover_alerted"] = True
    elif aws_pri == "UP":
        state["aws_failover_alerted"] = False

    # Snort New Alert Notification
    if logs and "Waiting for firewall" not in logs[0] and "No alerts found" not in logs[0]:
        if state["last_snort_hash"] != "" and current_snort_hash != state["last_snort_hash"]:
            send_email(
                "🛑 SECURITY ALERT: Intrusion Detected!",
                f"Snort IPS has detected a new network threat.\n\nLatest Log:\n{logs[-1]}"
            )
        state["last_snort_hash"] = current_snort_hash

    return render_template_string(
        HTML_TEMPLATE,
        kan_pri=kan_pri,
        kan_sec=kan_sec,
        aws_pri=aws_pri,
        aws_sec=aws_sec,
        logs=logs,
        blocked_ips=blocked_ips
    )

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)