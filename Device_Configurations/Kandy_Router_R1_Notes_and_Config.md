# Kandy Branch Router (R1) Configuration & Verification Notes

This file summarizes the routing, ACL, IPsec VPN, and IP SLA configurations used on the Kandy Branch router (`R1`) in the GNS3 topology[cite: 1, 2].

## 1. VLANs & Subnets (Branch Side)
* **VLAN 10 (MGMT):** `10.20.10.0/24` (Gateway: `10.20.10.1`)
* **VLAN 20 (Users):** `10.20.20.0/24` (Gateway: `10.20.20.1`)
* **VLAN 30 (Users):** `10.20.30.0/24` (Gateway: `10.20.30.1`)
* **VLAN 40 (Users):** `10.20.40.0/24` (Gateway: `10.20.40.1`)
* **Point-to-Point Transit Links to Hub:**
  * Primary link subnet: `172.16.100.0/30` (Hub: `172.16.100.1`, Branch: `172.16.100.2`)
  * Backup link subnet: `172.16.100.4/30` (Hub: `172.16.100.5`, Branch: `172.16.100.6`)[cite: 1, 2]

## 2. Access Control Lists (ACLs)
From `show access-lists` on `R1`:
* Standard IP access list `10` permitting `10.20.0.0` (wildcard `0.0.255.255`)
* Extended IP access list `ACL-VPN` permitting traffic between `10.20.0.0/16` and `10.10.0.0/16` as well as `10.0.0.0/16`
* Extended IP access list `NAT-EXEMPT` denying `10.20.0.0/16` to `10.10.0.0/16` and permitting `10.20.0.0/16` to `any`[cite: 2]

## 3. IPsec VPN Crypto Configuration
From `show run | section crypto` on `R1` (with pre-shared keys redacted):

```text
crypto isakmp policy 10
 encr aes 256
 authentication pre-share
 group 14
 lifetime 28800
crypto isakmp key <REDACTED_PSK> address 172.16.100.1
crypto isakmp key <REDACTED_PSK> address 172.16.100.5
crypto ipsec transform-set TS-HYBRID esp-aes 256 esp-sha-hmac
 mode tunnel
crypto map VPN-BACKUP 10 ipsec-isakmp
 set peer 172.16.100.5
 set transform-set TS-HYBRID
 set pfs group14
 match address ACL-VPN
crypto map VPN-PRIMARY 10 ipsec-isakmp
 set peer 172.16.100.1
 set transform-set TS-HYBRID
 set pfs group14
 match address ACL-VPN
```[cite: 2]

## 4. Cisco IP SLA Tracking
From `show ip sla configuration` on `R1`:
* **Entry Number:** `10`
* **Operation Type:** `icmp-echo`
* **Target / Source Interface:** `172.16.100.1/FastEthernet0/0`
* **Frequency:** Every `3` seconds
* **Timeout:** `1000` ms | **Threshold:** `500` ms[cite: 2]
