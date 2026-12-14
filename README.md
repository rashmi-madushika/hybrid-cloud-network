# Design and Implementation of a Secure Multi-Site Hybrid Cloud Network with Automated Failover and Intrusion Prevention

Final Year Project for the **Bachelor of Information Technology (Honours)** program at **ESOFT Metro Campus**.

This project designs, simulates, and validates a multi-site hybrid cloud network connecting an on-premises **Colombo Head Office Hub** and a **Kandy Branch Spoke** (simulated in **GNS3**) with an **Amazon Web Services (AWS)** cloud environment. It integrates redundant IPsec VPN tunnels, automated failover mechanisms, Snort Intrusion Prevention System (IPS) blocking, and a centralized Python monitoring dashboard with automated email alerts.

## 📐 Network Architecture
![Hybrid Cloud Network Architecture](images/architecture.png)

## 🧰 Technical Stack & Components
* **On-Premises Simulation (GNS3):** `pfSense 2.8.1` (Hub Firewall & IPS), `Cisco c7200` Router (Branch / WAN Routing), Layer 3 Switch, and `Ubuntu 24.04 LTS`
* **Cloud Infrastructure (AWS):** VPC (`ap-southeast-1a`), Virtual Private Gateway (`vgw-0a9d12ad58a2875a2`), Customer Gateway (`cgw-0d9b12fed4ca1c96c`), Site-to-Site VPN (`vpn-008977f6220578da9`), Security Group (`Hybrid-Cloud-SG`), and EC2 Ubuntu instance (`i-08fceaf8152237a17`, `10.0.1.80`)
* **VPN & Failover:** Dual Site-to-Site IPsec VPN tunnels (`con1`/`con2` for Kandy Branch; `con3`/`con4` for AWS), pfSense Gateway Groups (`GG_R1_FAILOVER`, `KANDY_FAILOVER`), and Cisco IP SLA echo tracking
* **Intrusion Prevention:** Snort IPS in Legacy Blocking Mode (`AC-BNFA`) with `snort2c` automatic blocking and rule exceptions (such as `!10.10.20.2`) to prevent Self-DoS
* **Monitoring & Alerting:** Python (`Flask`, `Paramiko`, `smtplib`) web dashboard (`dashboard.py`) polling VPN status, Snort alerts, and blocked IPs while sending email notifications on failover or new intrusion alerts

## 📂 Repository Contents
* `dashboard.py` — Flask + Paramiko + SMTP monitoring dashboard (with sensitive credentials and keys replaced by placeholders)
* `AWS_Configuration_Steps.md` — AWS VPC, VGW, CGW, Site-to-Site VPN, and EC2/Security Group setup notes
* `Device_Configurations/` — Configuration and verification notes for the Kandy Router (`R1`) and pfSense/Snort IPS
* `images/architecture.png` — Hybrid cloud network topology diagram

## 🔗 GNS3 Topology File
Proprietary Cisco/OS images are excluded due to licensing. Download the GNS3 project file from Google Drive:
* [GNS3 Hybrid Cloud Topology (ZIP)](https://drive.google.com/file/d/1rdlfdnJFlDFimy69oSPQGjA77QRbARPX/view?usp=drive_link)
