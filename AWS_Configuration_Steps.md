# AWS Cloud Infrastructure Configuration Guide

This document outlines the configuration steps and architecture details used to connect the on-premises GNS3 network (Colombo Head Office Hub and Kandy Branch Spoke) with Amazon Web Services (AWS).

## 1. VPC & Subnet Architecture
* **VPC & Region:** Configured an AWS VPC in the `ap-southeast-1a` (Asia Pacific - Singapore) region to host cloud resources securely.
* **IP Addressing & Routing:** Integrated the AWS cloud subnet (`10.0.1.80`) with the on-premises routing/VPN design so hybrid traffic flows securely across the VPN tunnels.

## 2. Virtual Private Gateway (VGW) & Customer Gateway (CGW)
* **Virtual Private Gateway (VGW):** Created a VGW (`vgw-0a9d12ad58a2875a2`) and attached it to the VPC (`ipsec.1`) to handle VPN traffic on the AWS side.
* **Customer Gateway (CGW):** Configured a CGW (`cgw-0d9b12fed4ca1c96c`, named `Colombo-AWS CGW 03`, BGP ASN `65000`) representing the on-premises pfSense gateway.

## 3. Site-to-Site IPsec VPN Tunnels
* **VPN Connection:** Provisioned an AWS Site-to-Site VPN connection (`vpn-008977f6220578da9`, named `Hybrid-Cloud-VPN`) linking the VGW and CGW.
* **Dual-Tunnel Redundancy:** Configured two IPsec tunnels (Tunnel 1 / Primary and Tunnel 2 / Backup) for high availability and automatic failover:
  * **Tunnel 1:** Outside IP `47.129.22.127`, Inside IPv4 CIDR `169.254.85.120/30` (mapped to `con3` / `AWSVPN1-Phase1` on pfSense)
  * **Tunnel 2:** Outside IP `52.74.123.14`, Inside IPv4 CIDR `169.254.225.76/30` (mapped to `con4` / `AWS_VPN_Tunnel_2` on pfSense)
* **pfSense Integration:** Downloaded the AWS VPN configuration file and applied the tunnel parameters (IKEv1, encryption/hashing, and pre-shared keys) on the pfSense firewall.

## 4. EC2 Instance & Security Group Configuration
* **EC2 Instance:** Deployed an Ubuntu EC2 instance (`i-08fceaf8152237a17`, named `Hybrid-Cloud-Ubuntu`, type `t3.micro`, private IP `10.0.1.80`) in `ap-southeast-1a` to validate hybrid cloud connectivity and reachability.
* **Security Group:** Configured `Hybrid-Cloud-SG` (`sg-0c328b533d37c081c`) with inbound rules allowing required testing and management traffic (such as ICMP and SSH) while restricting unauthorized access[cite: 2, 4].
