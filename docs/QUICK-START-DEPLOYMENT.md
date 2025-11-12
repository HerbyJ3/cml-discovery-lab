# Quick Start: Deploying Configurations to CML Lab

This guide shows you how to apply the configurations to your CML devices.

---

## 📋 Prerequisites

1. ✅ CML lab "Herby Campus Discovery Test" is **running** in CML GUI
2. ✅ All devices have **booted** (wait 5-10 minutes after starting)
3. ✅ You have **network connectivity** to CML server
4. ✅ Your **Discovery Server** external connector is accessible

---

## 🚀 Quick Deploy (3 Methods)

### Method 1: Ansible Automation (RECOMMENDED) ⭐

**Best for**: Deploying to all devices at once, production-like workflow

#### Step 1: Install Ansible and dependencies
```bash
cd /home/ahead/cml-discovery-lab

# Install Python dependencies
pip install -r requirements.txt

# Install Ansible Cisco collections
ansible-galaxy collection install cisco.ios
ansible-galaxy collection install cisco.nxos
```

#### Step 2: Update inventory with CML device IPs
```bash
# Edit the inventory file
nano inventory/hosts.ini

# Replace <REPLACE_WITH_CML_IP> with actual device IPs from CML
# You can get these from CML GUI after devices boot
```

#### Step 3: Deploy configurations
```bash
# Deploy all configs at once
ansible-playbook -i inventory/hosts.ini playbooks/deploy-configs.yml

# Verify deployment
ansible-playbook -i inventory/hosts.ini playbooks/verify-network.yml
```

**Time**: ~5-10 minutes for all devices

---

### Method 2: Manual Copy-Paste via Console (SIMPLE) 📋

**Best for**: Learning, troubleshooting, or if you don't have Ansible

#### For Cisco IOS/IOS-XE devices (Core routers, Access switches):

1. **Open console** in CML GUI (right-click device → "Console")
2. **Wait for device to boot** (see `Router>` or `Switch>` prompt)
3. **Enter privileged mode**: 
   ```
   enable
   ```
4. **Enter configuration mode**:
   ```
   configure terminal
   ```
5. **Copy config file** from `/home/ahead/cml-discovery-lab/configs/`
6. **Paste entire config** into console (right-click → paste)
7. **Exit config mode**:
   ```
   end
   ```
8. **Save configuration**:
   ```
   write memory
   ```

#### For NX-OS devices (Distribution switches):

1. **Open console** in CML GUI
2. **Enter configuration mode**:
   ```
   configure terminal
   ```
3. **Paste config** from `nxos9000-0-dist-primary.cfg` or `nxos9000-1-dist-secondary.cfg`
4. **Exit and save**:
   ```
   end
   copy running-config startup-config
   ```

**Time**: ~2-3 minutes per device (7 devices = ~20 minutes)

---

### Method 3: Python Script with virl2_client (ADVANCED) 🐍

**Best for**: CML API automation, repeatable deployments

#### Step 1: View available config files
```bash
ls -lh /home/ahead/cml-discovery-lab/configs/
```

You should see:
- `core-rtr-01.cfg`
- `core-rtr-02.cfg`
- `nxos9000-0-dist-primary.cfg`
- `nxos9000-1-dist-secondary.cfg`
- `access-sw-01-floor1.cfg`
- `access-sw-02-floor2.cfg`
- `iol-l2-0-floor3.cfg`
- `isp-edge-router.cfg`

#### Step 2: Apply via CML API (if desired)
We can create a Python script to push configs via CML API if you prefer.

---

## 📝 Step-by-Step: Method 2 (Manual) Example

### Example: Configuring Core-RTR-01

```bash
# 1. View the config file first
cat /home/ahead/cml-discovery-lab/configs/core-rtr-01.cfg

# 2. Copy the contents (Ctrl+Shift+C)

# 3. In CML GUI:
#    - Right-click Core-RTR-01
#    - Click "Console"
#    - Wait for device to boot
#    - Press Enter to see prompt

# 4. In the console, type:
enable
configure terminal

# 5. Paste the config (Right-click → Paste or Ctrl+Shift+V)

# 6. After pasting, type:
end
write memory

# 7. Verify:
show ip interface brief
show ip ospf neighbor
show ip bgp summary
```

Repeat for all devices!

---

## 🔍 Post-Deployment Verification

### 1. Check Core Routers (OSPF + BGP)

```bash
# On Core-RTR-01 or Core-RTR-02
show ip interface brief
show ip ospf neighbor        # Should see other core router + distribution switches
show ip bgp summary          # Should see ISP router + iBGP peer
show ip route                # Should see OSPF and BGP routes
```

**Expected**:
- OSPF neighbors: 3-4 neighbors (other core, distribution switches)
- BGP neighbors: 2 (ISP + other core router)
- BGP state: Established

### 2. Check Distribution Switches (VLANs + HSRP)

```bash
# On nxos9000-0 (via SSH or console)
ssh admin@172.20.12.103
# Password: admin123

show vlan brief              # Should see VLANs 10, 20, 30, 100, 200
show interface vlan 10       # Should be UP
show hsrp brief              # nxos9000-0 should be Active (priority 110)
show ip ospf neighbors       # Should see core routers
show ip route ospf           # Should see OSPF routes
```

**Expected**:
- VLANs 10, 20, 30, 100, 200, 999 configured
- HSRP state: **Active** on nxos9000-0 (priority 110)
- HSRP state: **Standby** on nxos9000-1 (priority 100)

### 3. Check Access Switches (Layer 2)

```bash
# On Access-SW-01 (Floor 1)
show vlan brief              # Should see VLAN 10
show ip interface brief      # Vlan10 should have IP 10.10.0.1
show interfaces trunk        # Should see trunks to distribution switches
```

### 4. Test from Discovery Server (Your Laptop)

```bash
# Configure your laptop connected to "Discovery Server" port:
# IP: 172.20.12.200/24
# Gateway: 172.20.12.103

# Ping distribution switches
ping 172.20.12.103
ping 172.20.12.104

# SSH to distribution
ssh admin@172.20.12.103

# From distribution switch, test routing
ping 1.1.1.1                # Core-RTR-01
ping 2.2.2.2                # Core-RTR-02
ping 10.10.0.1              # Access-SW-01
ping 10.20.0.1              # Access-SW-02
ping 10.30.0.1              # iol-l2-0
```

---

## 🛠️ Troubleshooting

### Issue: Can't connect to distribution switches (172.20.12.103/104)

**Solution**:
1. Verify "Discovery Server" external connector is properly connected in CML topology
2. Check your laptop IP is in 172.20.12.0/24 range
3. On nxos9000-0 console, check: `show interface mgmt0`

### Issue: OSPF neighbors not forming

**Solution**:
```bash
# Verify interfaces are up
show ip interface brief

# Check OSPF configuration
show ip ospf
show run | section ospf

# Verify IP addresses match the design
# Core interconnect: 10.0.0.1 ↔ 10.0.0.2
```

### Issue: BGP not establishing

**Solution**:
```bash
# Check BGP neighbor status
show ip bgp summary

# Verify ISP router configuration
# Password: cisco123
# ASN: Campus=65001, ISP=65000

# Check routing to BGP peer
ping 10.0.1.2    # From Core-RTR-01
ping 10.0.1.6    # From Core-RTR-02
```

### Issue: HSRP not working

**Solution**:
```bash
# On nxos9000-0
show hsrp brief
show run | section hsrp

# Verify:
# - nxos9000-0 priority = 110 (Active)
# - nxos9000-1 priority = 100 (Standby)
# - Virtual IP = .254 on each VLAN
```

---

## 📊 Configuration Summary

| Device | Config File | Management IP | Protocol(s) |
|--------|-------------|---------------|-------------|
| Core-RTR-01 | core-rtr-01.cfg | 1.1.1.1 (Lo0) | OSPF, BGP |
| Core-RTR-02 | core-rtr-02.cfg | 2.2.2.2 (Lo0) | OSPF, BGP |
| ISP-Edge | isp-edge-router.cfg | 3.3.3.3 (Lo0) | BGP |
| nxos9000-0 | nxos9000-0-dist-primary.cfg | 172.20.12.103 | OSPF, HSRP, VLANs |
| nxos9000-1 | nxos9000-1-dist-secondary.cfg | 172.20.12.104 | OSPF, HSRP, VLANs |
| Access-SW-01 | access-sw-01-floor1.cfg | 10.10.0.1 | Layer 2, VLAN 10 |
| Access-SW-02 | access-sw-02-floor2.cfg | 10.20.0.1 | Layer 2, VLAN 20 |
| iol-l2-0 | iol-l2-0-floor3.cfg | 10.30.0.1 | Layer 2, VLAN 30 |

---

## 🎯 Credentials Reference

**SSH/Telnet Access**:
- Username: `admin`
- Password: `admin123`
- Enable Password: `cisco123`

**SNMP Community Strings**:
- Read-Only: `public`
- Read-Write: `private`

**BGP Authentication**:
- Password: `cisco123`

---

## ⏭️ Next Steps After Deployment

1. ✅ **Verify all protocols** (OSPF, BGP, HSRP)
2. ✅ **Test inter-VLAN routing** (ping between floors)
3. ✅ **Connect to Discovery Server** port with your laptop
4. ✅ **Configure Gluware** with device credentials
5. ✅ **Configure NetBox** with device credentials
6. ✅ **Run discovery** from both tools
7. ✅ **Compare results** and document findings

---

## 💡 Pro Tips

- **Save configs frequently**: Use `write memory` or `copy run start`
- **Use verification playbook**: Run `ansible-playbook verify-network.yml` after changes
- **Check CML logs**: If devices crash, check CML console for errors
- **Test incrementally**: Deploy core first, then distribution, then access
- **Use show commands**: Verify each layer before moving to next

Good luck with your deployment! 🚀
