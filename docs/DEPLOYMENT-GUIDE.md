# Configuration Deployment Guide

## Overview
This guide explains how to apply the configurations to your CML lab devices.

## Your IP Addressing Summary

### Management Network (172.20.12.0/24)
- **nxos9000-0**: 172.20.12.103/24 (Primary Distribution)
- **nxos9000-1**: 172.20.12.104/24 (Secondary Distribution)
- **Discovery Server**: Connected to nxos9000-0 Ethernet1/9

### VLANs
- **VLAN 10** (Floor 1 Medical): 10.10.0.0/24 - Gateway 10.10.0.254 (HSRP)
- **VLAN 20** (Floor 2 Admin): 10.20.0.0/24 - Gateway 10.20.0.254 (HSRP)
- **VLAN 30** (Floor 3 Patient): 10.30.0.0/24 - Gateway 10.30.0.254 (HSRP)
- **VLAN 100** (Servers): 10.100.0.0/24 - Gateway 10.100.0.1
- **VLAN 200** (Security): 10.200.0.0/24 - Gateway 10.200.0.1

### Core Layer (10.0.0.0/8)
- **Core interconnect**: 10.0.0.0/30
- **Core-to-Dist links**: 10.0.0.4/30, 10.0.0.8/30, 10.0.0.12/30, 10.0.0.16/30
- **ISP links**: 10.0.1.0/30, 10.0.1.4/30

---

## Configuration Files

| Device | Config File | Location |
|--------|-------------|----------|
| Core-RTR-01 | `core-rtr-01.cfg` | `/configs/` |
| Core-RTR-02 | `core-rtr-02.cfg` | `/configs/` |
| nxos9000-0 | `nxos9000-0-dist-primary.cfg` | `/configs/` |
| nxos9000-1 | `nxos9000-1-dist-secondary.cfg` | `/configs/` |
| Access-SW-01 | `access-sw-01-floor1.cfg` | `/configs/` |
| Access-SW-02 | `access-sw-02-floor2.cfg` | `/configs/` |
| iol-l2-0 | `iol-l2-0-floor3.cfg` | `/configs/` |

---

## Deployment Methods

### Method 1: Copy-Paste via Console (Manual)

1. **Start your CML lab**
2. **Open console** to each device via CML GUI
3. **Enter configuration mode**: `configure terminal`
4. **Copy entire config** from the file
5. **Paste into console**
6. **Save**: `write memory` or `copy run start`

### Method 2: Automated with Ansible (Recommended)

We can create an Ansible playbook to push all configs automatically.

---

## Step-by-Step Deployment

### 1. Start the Lab
```bash
# In CML GUI, start the "Herby Campus Discovery Test" lab
# Wait 5-10 minutes for all devices to boot
```

### 2. Verify Console Access
Test that you can access each device via console in CML GUI.

### 3. Apply Configurations

#### Option A: Manual (Core Routers)
```bash
# Connect to Core-RTR-01 console
configure terminal
# Paste contents of core-rtr-01.cfg
# Type 'end' when done
write memory
```

Repeat for Core-RTR-02.

#### Option B: Ansible Automation
```bash
# From your workstation
cd /home/ahead/cml-discovery-lab
ansible-playbook -i inventory/hosts.ini playbooks/deploy-configs.yml
```

### 4. Verify Connectivity

#### From Discovery Server (Your Laptop)
```bash
# Ping distribution switches
ping 172.20.12.103  # nxos9000-0
ping 172.20.12.104  # nxos9000-1

# SSH to distribution
ssh admin@172.20.12.103
# Password: admin123

# From distribution, ping core routers
ping 10.0.0.1  # Core-RTR-01 loopback
ping 10.0.0.2  # Core-RTR-02 loopback
```

#### Verify OSPF
```bash
# On Core-RTR-01
show ip ospf neighbor
show ip route ospf

# On nxos9000-0
show ip ospf neighbors
show ip route ospf
```

#### Verify VLANs
```bash
# On nxos9000-0
show vlan brief
show interface vlan 10
show interface vlan 20
show interface vlan 30
```

#### Verify HSRP
```bash
# On nxos9000-0 (should be Active with priority 110)
show hsrp brief

# On nxos9000-1 (should be Standby with priority 100)
show hsrp brief
```

---

## Discovery Server Setup

### Connect Your Laptop
1. In CML, the "Discovery Server" external connector is on nxos9000-0 Ethernet1/9
2. Configure your laptop's network interface:
   - **IP**: 172.20.12.200/24 (or use DHCP if configured)
   - **Gateway**: 172.20.12.103
   - **DNS**: 8.8.8.8

### Test From Your Laptop
```bash
# Ping distribution switches
ping 172.20.12.103
ping 172.20.12.104

# SSH to distribution
ssh admin@172.20.12.103

# SNMP walk (if snmpwalk installed)
snmpwalk -v2c -c public 172.20.12.103 system

# Ping core routers (via routing)
ping 1.1.1.1
ping 2.2.2.2
```

---

## Gluware/NetBox Discovery Setup

### Network Credentials
Add these to your discovery tool:

**SSH/Telnet:**
- Username: `admin`
- Password: `admin123`
- Enable: `cisco123`

**SNMP:**
- Community (RO): `public`
- Community (RW): `private`

### Discovery Scope
From 172.20.12.0/24 network, you can discover:

**Direct Layer 2:**
- nxos9000-0: 172.20.12.103
- nxos9000-1: 172.20.12.104

**Via Routing (Layer 3):**
- Core-RTR-01: 1.1.1.1, 10.0.0.1, 10.0.0.5, etc.
- Core-RTR-02: 2.2.2.2, 10.0.0.2, 10.0.0.9, etc.
- Access-SW-01: 10.10.0.1
- Access-SW-02: 10.20.0.1
- iol-l2-0: 10.30.0.1

**Discovery Methods:**
1. **Seed Device**: Start with 172.20.12.103 (nxos9000-0)
2. **CDP/LLDP**: Let tool discover neighbors
3. **Routing Table**: Discover via OSPF routes
4. **SNMP Walk**: Discover all IP addresses
5. **Subnet Scanning**: Scan 10.0.0.0/8 range

---

## Troubleshooting

### Can't Access Distribution Switches
```bash
# Check external connector in CML
# Verify your laptop IP is in 172.20.12.0/24
# Check nxos9000-0 mgmt0 interface is up
```

### OSPF Not Working
```bash
# Verify interfaces are up
show ip interface brief

# Check OSPF process
show ip ospf
show ip ospf neighbor

# Verify router IDs are unique
```

### VLANs Not Working
```bash
# Verify VLAN database
show vlan brief

# Check trunk ports
show interfaces trunk

# Verify SVI interfaces are up
show ip interface brief | include Vlan
```

### HSRP Issues
```bash
# Check HSRP state
show hsrp brief

# Verify priorities (nxos9000-0 should be 110, nxos9000-1 should be 100)
# Check virtual IPs are configured (.254)
```

---

## Key Features Implemented

✅ **HSRP** - High availability gateway redundancy  
✅ **OSPF** - Dynamic routing between core and distribution  
✅ **VLANs** - Network segmentation by floor  
✅ **Trunking** - 802.1Q between distribution and access  
✅ **SNMP** - For discovery tools  
✅ **SSH** - Secure management access  
✅ **Spanning Tree** - Loop prevention  

---

## Next Steps

1. ✅ Deploy configurations to all devices
2. ✅ Verify connectivity between layers
3. ✅ Connect laptop to Discovery Server port
4. ✅ Test SNMP and SSH from laptop
5. ✅ Run Gluware discovery
6. ✅ Run NetBox discovery
7. ✅ Compare results

---

## Notes

- All passwords are **admin123** or **cisco123** for easy testing
- SNMP community strings are **public** (RO) and **private** (RW)
- Discovery Server placement at distribution layer is **realistic** for consultant access
- HSRP provides gateway redundancy (industry best practice)
- This matches real hospital network designs

**Good luck with your Gluware vs NetBox testing!** 🚀
