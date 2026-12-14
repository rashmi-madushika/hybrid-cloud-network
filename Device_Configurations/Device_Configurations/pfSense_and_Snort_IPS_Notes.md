# pfSense Hub Firewall & Snort IPS Configuration Notes

This document summarizes the VLAN segmentation, IPsec VPN tunnels, Gateway Groups, and Snort IPS configurations used on the Colombo Head Office Hub (`pfSense 2.8.1`).

## 1. VLANs & Subnets (Hub Side)
* **VLAN 10 (MGMT):** `10.10.10.0/24` (Gateway: `10.10.10.1`)
* **VLAN 20 (Dashboard/Services):** `10.10.20.0/24` (Gateway: `10.10.20.1`)
* **VLAN 30 (Users):** `10.10.30.0/24` (Gateway: `10.10.30.1`)
* **VLAN 40 (Users):** `10.10.40.0/24` (Gateway: `10.10.40.1`)[cite: 2]

## 2. IPsec VPN Tunnels & Gateway Groups
* **Branch IPsec Tunnels:** `con1` (Primary) and `con2` (Backup) between the Hub and Kandy Branch[cite: 2].
* **AWS IPsec Tunnels:** `con3` (`AWSVPN1-Phase1`) and `con4` (`AWS_VPN_Tunnel_2`) connected to AWS Site-to-Site VPN (`vpn-008977f6220578da9`)[cite: 2].
* **Gateway Groups:** Configured `GG_R1_FAILOVER` and `KANDY_FAILOVER` with `GW_R1_PRIMARY` as Tier 1 and `GW_R1_BACKUP` as Tier 2 for automatic failover[cite: 2].

## 3. Snort IPS & Self-DoS Prevention
* **Monitored Interfaces:** Deployed Snort in Legacy Blocking Mode (`AC-BNFA`) on `WAN` and `OPT1`[cite: 2].
* **Threat Detection & Blocking:** Custom rules (`custom.rules`) detect external and internal ICMP flood / ping attack activity and block offending IPs via `snort2c`[cite: 2].
* **Self-DoS Prevention:** Used rule exceptions/negation operators (such as `!10.10.20.2`) so legitimate monitoring/dashboard traffic is not mistakenly blocked[cite: 2].
