# Proxy Server Architecture for CML Lab

## Topology Design

```
Internet/Your Laptop
        |
   External Connector
        |
   Ubuntu Proxy Server (172.20.12.100)
    - Discovery tools (Gluware, NetBox, Ansible)
    - DHCP server (for VLANs 10, 20, 30)
    - DNS server
    - Syslog server
    - TFTP server
        |
        ├─── nxos9000-0 (172.20.12.103) - Ethernet1/9
        └─── nxos9000-1 (172.20.12.104) - Optional second link
```

## Services on Proxy Server

### 1. Network Discovery Tools
- **Gluware Agent/CLI**
- **NetBox with NetBox Discovery plugins**
- **Ansible** (with playbooks in /opt/cml-discovery-lab)
- **SNMP tools** (snmpwalk, snmpget)
- **Nmap** for network scanning

### 2. Infrastructure Services
- **DHCP Server** for VLAN 10, 20, 30
  - Floor 1 (10.10.0.10-100)
  - Floor 2 (10.20.0.10-100)
  - Floor 3 (10.30.0.10-100)
- **DNS Server** (dnsmasq) for local resolution
- **NTP Server** for time sync
- **Syslog Server** to collect device logs

### 3. Management Tools
- **Git** for configuration version control
- **TFTP/SCP** for device config backups
- **Wireshark/tcpdump** for traffic analysis
- **SSH jump host** to access all devices

## IP Addressing for Proxy

| Interface | IP Address | Purpose |
|-----------|------------|---------|
| eth0 (External) | 172.20.12.100/24 | Management & External access |
| eth0:1 (Alias) | 10.10.0.250/24 | DHCP relay VLAN 10 |
| eth0:2 (Alias) | 10.20.0.250/24 | DHCP relay VLAN 20 |
| eth0:3 (Alias) | 10.30.0.250/24 | DHCP relay VLAN 30 |

## Benefits for Your Use Case

### For Gluware Testing
✅ Run Gluware agent directly on proxy
✅ Stable network environment (no laptop sleep/disconnect)
✅ Capture discovery traffic with tcpdump
✅ Consistent performance testing

### For NetBox Testing
✅ Install NetBox + NetBox Discovery plugins
✅ Run device discovery jobs from internal network
✅ Test IPAM and DCIM features
✅ Compare results with Gluware side-by-side

### For Network Learning
✅ Practice enterprise jump-host workflows
✅ Learn DHCP relay configuration
✅ Understand bastion/proxy architecture
✅ Realistic security boundaries

## Installation on Proxy Server

Once you add the Ubuntu server to your topology:

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install discovery tools
sudo apt install -y snmp snmpd snmp-mibs-downloader \
    ansible sshpass git nmap tcpdump wireshark-common \
    dnsmasq tftpd-hpa rsyslog

# Install Python tools
sudo apt install -y python3-pip python3-venv
pip3 install netmiko napalm nornir pyyaml

# Install NetBox (optional - can run in Docker)
# Docker method:
sudo apt install -y docker.io docker-compose
# Then run NetBox container

# Clone your configs
cd /opt
git clone <your-repo> cml-discovery-lab
cd cml-discovery-lab
pip3 install -r requirements.txt

# Configure DHCP
sudo nano /etc/dnsmasq.conf
# Add DHCP ranges for VLANs
```

## Should You Migrate?

### Stick with Direct Connection If:
- ✅ You just want simple testing
- ✅ Running Gluware/NetBox from your laptop is fine
- ✅ You're comfortable with current setup
- ✅ Lab resource constraints (CPU/RAM)

### Migrate to Proxy Server If:
- ✅ You want realistic enterprise architecture
- ✅ You want to learn jump-host/bastion patterns
- ✅ You need DHCP for desktop nodes
- ✅ You want to run discovery tools inside the lab
- ✅ You want traffic capture capabilities
- ✅ You have enough CML resources (add 1 Ubuntu VM)

## My Recommendation for You

**Start with your current direct connection** to get the lab working, then **add the proxy server later** as an enhancement. This gives you:

1. **Phase 1 (Current)**: Get configs deployed, test basic connectivity
2. **Phase 2 (Add Proxy)**: Migrate to proxy architecture, add DHCP/DNS
3. **Phase 3 (Advanced)**: Add monitoring, logging, automation

You can always evolve the topology without losing work!

## Resource Requirements

| Setup | vCPUs | RAM | Notes |
|-------|-------|-----|-------|
| Current (no proxy) | ~12 | ~24GB | All network devices |
| With proxy server | ~14 | ~28GB | +2 vCPU, +4GB RAM |

If you have the resources, the proxy is worth it for the learning experience and realistic workflow! 🚀
