# Herby Campus Discovery Test - Network Configuration Guide

## Network Design Overview

This document details the IP addressing scheme and configuration for the Herby Campus Discovery Test lab.

### Design Principles
✅ **Realistic Consultant Access**: Discovery server at distribution layer (172.20.12.0/24)  
✅ **VLAN Segmentation**: Separate VLANs per floor for security and organization  
✅ **Hierarchical Design**: Core (10.0.0.0/8) → Distribution (172.20.12.0/24) → Access (per-VLAN subnets)  
✅ **High Availability**: Dual distribution switches with separate management IPs  
✅ **BGP Internet Connectivity**: Dual ISP links with BGP peering for enterprise-grade internet access

---

## IP Addressing Scheme

### 1. Management Network (Distribution Layer)
**Subnet**: 172.20.12.0/24

| Device | Interface | IP Address | Purpose |
|--------|-----------|------------|---------|
| nxos9000-0 (Primary Dist) | mgmt0 | 172.20.12.103/24 | Distribution Switch 1 |
| nxos9000-1 (Secondary Dist) | mgmt0 | 172.20.12.104/24 | Distribution Switch 2 (HA) |
| Discovery Server | External Connector | 172.20.12.0/24 (DHCP) | Consultant Jump Box |
| Default Gateway | - | 172.20.12.1 | To CML External Network |

**Purpose**: This is where consultants connect to run Gluware/NetBox discovery tools

---

## 2. Core Layer Network & BGP

### Autonomous System Numbers (ASN)
- **Herby Campus Network**: AS 65001 (Private ASN)
- **ISP Network**: AS 65000 (Private ASN simulating ISP)

### BGP Configuration Summary

#### eBGP Peering (Campus to ISP)
| Local Router | Local IP | Remote Router | Remote IP | AS Path |
|--------------|----------|---------------|-----------|---------|
| Core-RTR-01 | 10.0.1.1 | ISP-Edge | 10.0.1.2 | 65001 → 65000 |
| Core-RTR-02 | 10.0.1.5 | ISP-Edge | 10.0.1.6 | 65001 → 65000 |

#### iBGP Peering (Core Redundancy)
| Router 1 | Loopback IP | Router 2 | Loopback IP | Purpose |
|----------|-------------|----------|-------------|---------|
| Core-RTR-01 | 1.1.1.1 | Core-RTR-02 | 2.2.2.2 | Route synchronization |

**Features**:
- ✅ BGP authentication with password `cisco123`
- ✅ Dual active/active ISP connections
- ✅ Load balancing with `maximum-paths 2`
- ✅ iBGP for internal route synchronization
- ✅ Default route injection from ISP (0.0.0.0/0)
- ✅ Campus networks advertised to ISP (10.0.0.0/8, 172.20.12.0/24)

### 2. Core Layer Network
**Subnet**: 10.0.0.0/30 (Point-to-Point Links)

#### Core-to-Core Link
| Device | Interface | IP Address | Purpose |
|--------|-----------|------------|---------|
| Core-RTR-01 | Gi0/0 | 10.0.0.1/30 | Core Interconnect |
| Core-RTR-02 | Gi0/0 | 10.0.0.2/30 | Core Interconnect |

#### Core-to-Distribution Links
| Link | Device | Interface | IP Address | Subnet |
|------|--------|-----------|------------|--------|
| Core1→Dist0 | Core-RTR-01 | Gi0/1 | 10.0.0.5/30 | 10.0.0.4/30 |
| Core1→Dist0 | nxos9000-0 | Eth1/1 | 10.0.0.6/30 | 10.0.0.4/30 |
| Core2→Dist0 | Core-RTR-02 | Gi0/1 | 10.0.0.9/30 | 10.0.0.8/30 |
| Core2→Dist0 | nxos9000-0 | Eth1/2 | 10.0.0.10/30 | 10.0.0.8/30 |
| Core1→Dist1 | Core-RTR-01 | Gi0/2 | 10.0.0.13/30 | 10.0.0.12/30 |
| Core1→Dist1 | nxos9000-1 | Eth1/5 | 10.0.0.14/30 | 10.0.0.12/30 |
| Core2→Dist1 | Core-RTR-02 | Gi0/2 | 10.0.0.17/30 | 10.0.0.16/30 |
| Core2→Dist1 | nxos9000-1 | Eth1/4 | 10.0.0.18/30 | 10.0.0.16/30 |

#### ISP Link (BGP Peering)
| Link | Device | Interface | IP Address | Subnet | Protocol |
|------|--------|-----------|------------|--------|----------|
| Core1→ISP | Core-RTR-01 | Gi0/3 | 10.0.1.1/30 | 10.0.1.0/30 | BGP AS65001→AS65000 |
| ISP→Core1 | ISP-Edge | Gi0/0 | 10.0.1.2/30 | 10.0.1.0/30 | BGP AS65000→AS65001 |
| Core2→ISP | Core-RTR-02 | Gi0/3 | 10.0.1.5/30 | 10.0.1.4/30 | BGP AS65001→AS65000 |
| ISP→Core2 | ISP-Edge | Gi0/1 | 10.0.1.6/30 | 10.0.1.4/30 | BGP AS65000→AS65001 |

**ISP Router Details**:
- Hostname: `ISP-Edge`
- Loopback0: 3.3.3.3 (Router ID)
- Loopback1: 8.8.8.8 (Simulates internet destinations)
- Advertises default route (0.0.0.0/0) to campus

---

### 3. Access Layer VLANs

#### Floor 1 - VLAN 10
**Subnet**: 10.10.0.0/24

| Device | IP Address | Role |
|--------|------------|------|
| Access-SW-01 | 10.10.0.1/24 | SVI Gateway |
| nxos9000-0 | 10.10.0.252/24 | SVI (Backup Gateway) |
| nxos9000-1 | 10.10.0.253/24 | SVI (Backup Gateway) |
| desktop-0 | DHCP (10.10.0.10-100) | Workstation |
| desktop-1 | DHCP (10.10.0.10-100) | Workstation |
| desktop-2 | DHCP (10.10.0.10-100) | Workstation |

**VLAN Purpose**: Medical workstations, clinical devices

---

#### Floor 2 - VLAN 20
**Subnet**: 10.20.0.0/24

| Device | IP Address | Role |
|--------|------------|------|
| Access-SW-02 | 10.20.0.1/24 | SVI Gateway |
| nxos9000-0 | 10.20.0.252/24 | SVI (Backup Gateway) |
| nxos9000-1 | 10.20.0.253/24 | SVI (Backup Gateway) |
| desktop-3 | DHCP (10.20.0.10-100) | Workstation |
| desktop-4 | DHCP (10.20.0.10-100) | Workstation |

**VLAN Purpose**: Administrative offices, staff workstations

---

#### Floor 3 - VLAN 30
**Subnet**: 10.30.0.0/24

| Device | IP Address | Role |
|--------|------------|------|
| iol-l2-0 | 10.30.0.1/24 | SVI Gateway |
| nxos9000-0 | 10.30.0.252/24 | SVI (Backup Gateway) |
| nxos9000-1 | 10.30.0.253/24 | SVI (Backup Gateway) |
| desktop-6 | DHCP (10.30.0.10-100) | Workstation |
| desktop-7 | DHCP (10.30.0.10-100) | Workstation |
| desktop-8 | DHCP (10.30.0.10-100) | Workstation |

**VLAN Purpose**: Patient care areas, IoMT devices

---

### 4. Server Network
**Subnet**: 10.100.0.0/24

| Device | IP Address | Purpose |
|--------|------------|---------|
| server-0 | 10.100.0.10/24 | EMR/Database Server |
| nginx-0 | 10.100.0.20/24 | Web Server |
| nxos9000-0 | 10.100.0.1/24 | Gateway (SVI) |

---

### 5. Security/Firewall Management
**Subnet**: 10.200.0.0/24

| Device | Interface | IP Address | Purpose |
|--------|-----------|------------|---------|
| panos11-0 | mgmt | 10.200.0.10/24 | Firewall Management |
| nxos9000-0 | SVI | 10.200.0.1/24 | Gateway |

---

## VLAN Configuration Summary

### Distribution Switches (nxos9000-0 & nxos9000-1)

| VLAN ID | VLAN Name | Subnet | Purpose |
|---------|-----------|--------|---------|
| 10 | FLOOR-1-MEDICAL | 10.10.0.0/24 | Floor 1 Medical Devices |
| 20 | FLOOR-2-ADMIN | 10.20.0.0/24 | Floor 2 Administration |
| 30 | FLOOR-3-PATIENT | 10.30.0.0/24 | Floor 3 Patient Care |
| 100 | SERVERS | 10.100.0.0/24 | Infrastructure Servers |
| 200 | SECURITY-MGMT | 10.200.0.0/24 | Firewall/Security |
| 999 | NATIVE-VLAN | - | Trunk Native (unused) |

---

## Routing Design

### BGP (Border Gateway Protocol)
- **Protocol**: BGP4
- **Campus ASN**: 65001
- **ISP ASN**: 65000

**Advertised Routes FROM Campus**:
- 10.0.0.0/8 (Campus networks)
- 172.20.12.0/24 (Management network)

**Received Routes FROM ISP**:
- 0.0.0.0/0 (Default route to internet)
- 8.8.8.0/24 (Simulated public internet destinations)

**BGP Features**:
- Password authentication: `cisco123`
- Peer groups for scalability
- Prefix lists for filtering
- iBGP between core routers for redundancy
- Load balancing across dual ISP links

### Core Routers (OSPF Area 0)
- **Protocol**: OSPF
- **Area**: 0 (Backbone)
- **Router IDs**:
  - Core-RTR-01: 1.1.1.1
  - Core-RTR-02: 2.2.2.2
  - ISP-Edge: 3.3.3.3 (not in OSPF)

**OSPF Features**:
- Default route injection into OSPF from BGP
- All internal campus networks in Area 0
- Passive interfaces on ISP-facing links

### Distribution Layer
- **Layer 3 Routing**: Enabled on Nexus 9000 switches
- **OSPF**: Participate in Area 0
- **Inter-VLAN Routing**: Handled by distribution SVIs
- **Default Route**: Points to core routers

### Access Layer
- **Layer 2 Only**: Access switches operate in Layer 2 mode
- **Default Gateway**: VLAN SVI on local access switch (primary) or distribution switches (backup)

---

## Trunk Configuration

### Distribution-to-Access Trunks
All links between distribution and access switches carry:
- VLAN 10, 20, 30, 100, 200
- Native VLAN 999 (unused, for security)
- 802.1Q encapsulation

### Access-to-Desktop Ports
- **Mode**: Access
- **VLAN Assignment**: Based on floor
- **PortFast**: Enabled
- **BPDU Guard**: Enabled

---

## Discovery Server Access

### Connection Details
**Location**: Connected to nxos9000-0 Ethernet1/9  
**Network**: 172.20.12.0/24  
**Purpose**: Consultant jump box / Gluware/NetBox server  

### What You Can Discover From This Network:
✅ All core routers (via routing)  
✅ Both distribution switches (directly connected)  
✅ All access switches (via VLANs)  
✅ All VLANs and subnets  
✅ All servers and workstations  
✅ Firewall (via management VLAN)  

### Security Boundaries:
- Discovery server is **NOT** in production VLANs
- Requires routing/ACLs to reach user VLANs (realistic!)
- Simulates real consultant access patterns

---

## Configuration Files Location

See `/configs/` directory for:
- `core-routers.cfg` - Core router base config
- `distribution-switches.cfg` - Nexus 9000 config
- `access-switches-floor1.cfg` - Floor 1 access switch
- `access-switches-floor2.cfg` - Floor 2 access switch
- `access-switches-floor3.cfg` - Floor 3 access switch

---

## Quick Reference

### Default Gateways by VLAN
| VLAN | Network | Gateway | Backup Gateway |
|------|---------|---------|----------------|
| 10 | 10.10.0.0/24 | 10.10.0.1 (Access-SW-01) | 10.10.0.252/253 (Dist) |
| 20 | 10.20.0.0/24 | 10.20.0.1 (Access-SW-02) | 10.20.0.252/253 (Dist) |
| 30 | 10.30.0.0/24 | 10.30.0.1 (iol-l2-0) | 10.30.0.252/253 (Dist) |
| 100 | 10.100.0.0/24 | 10.100.0.1 (nxos9000-0) | - |
| 200 | 10.200.0.0/24 | 10.200.0.1 (nxos9000-0) | - |

### Management Access
| Device Type | Management IP Range |
|-------------|-------------------|
| Core Routers | 10.0.0.1-10.0.0.254 (loopbacks) |
| Distribution Switches | 172.20.12.103-104 |
| Access Switches | 10.X.0.1 (matches VLAN) |
| Servers | 10.100.0.10-100 |
| Firewall | 10.200.0.10 |

---

## Testing Checklist

### Connectivity Tests
- [ ] Core-to-Core ping (10.0.0.1 ↔ 10.0.0.2)
- [ ] Core-to-Distribution ping
- [ ] Distribution-to-Access ping
- [ ] Inter-VLAN routing (10.10.0.x → 10.20.0.x)
- [ ] Discovery Server to all devices

### BGP Tests
- [ ] BGP neighbor status: `show ip bgp summary`
- [ ] BGP routes received: `show ip bgp`
- [ ] Default route from ISP: `show ip route 0.0.0.0`
- [ ] Campus routes advertised: `show ip bgp neighbors 10.0.1.2 advertised-routes`
- [ ] iBGP peering status between core routers
- [ ] Failover test: Shutdown one ISP link, verify traffic fails over

### Discovery Tests (from 172.20.12.0/24)
- [ ] SNMP walk to all devices
- [ ] SSH to core routers
- [ ] SSH to distribution switches
- [ ] Telnet/SSH to access switches
- [ ] HTTP/HTTPS to servers
- [ ] Firewall management interface

### Gluware/NetBox Tests
- [ ] Device discovery via SNMP
- [ ] Device discovery via SSH/Telnet
- [ ] Topology mapping
- [ ] VLAN discovery
- [ ] IP address inventory
- [ ] Configuration backup
- [ ] **BGP neighbor discovery**
- [ ] **AS path visualization**

---

## BGP Verification Commands

### On Core Routers
```bash
# Check BGP neighbor status
show ip bgp summary

# View BGP table
show ip bgp

# Check specific BGP neighbor details
show ip bgp neighbors 10.0.1.2

# View routes received from ISP
show ip bgp neighbors 10.0.1.2 routes

# View routes advertised to ISP
show ip bgp neighbors 10.0.1.2 advertised-routes

# Check iBGP peering
show ip bgp neighbors 10.0.0.2

# Verify best path selection
show ip bgp 0.0.0.0

# Check BGP attributes
show ip bgp 0.0.0.0 detail
```

### On ISP Router
```bash
# Check customer BGP sessions
show ip bgp summary

# View routes from customer
show ip bgp neighbors 10.0.1.1 routes

# Check prefix filtering
show ip prefix-list
```

---

## Notes

This design reflects real-world hospital network architecture:
- **Segmentation**: VLANs separate different hospital functions
- **Redundancy**: Dual core routers, dual distribution switches, dual ISP links
- **Security**: Consultant access limited to management network
- **Scalability**: Can easily add more VLANs/floors
- **Compliance**: Follows healthcare IT best practices
- **Enterprise Internet**: BGP with dual ISP connections (Fortune 500 standard)

**Key Enterprise Features**:
- ✅ BGP for multi-homed internet connectivity
- ✅ Redundant ISP links with load balancing
- ✅ iBGP for internal route synchronization
- ✅ Prefix filtering for security
- ✅ AS path prepending capability (optional)
- ✅ Realistic ISP simulation

**Created**: November 2025  
**Author**: Herby Jeanty  
**Purpose**: Gluware vs NetBox Discovery Testing
