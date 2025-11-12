# CML Discovery Test Bed Automation

Automated deployment of a 15-device Cisco network topology in Cisco CML for testing network automation platforms (Gluware vs NetBox).

## Project Overview

This project provides a fully automated way to deploy, configure, and manage a realistic network lab environment for evaluating network discovery and automation platforms.

### Topology Details

- **Total Devices**: 15 Cisco devices
- **Core Layer**: 2 x IOSv routers (OSPF)
- **Distribution Layer**: 2 x IOSvL2 switches
- **Access Layer**: 6 x IOSvL2 switches
- **Edge/WAN**: 3 x IOSv routers
- **Management**: External connector for automation server access

## Project Structure

```
cml-discovery-lab/
├── README.md                    # This file
├── requirements.txt             # Python dependencies
├── scripts/
│   ├── deploy_lab.py           # Main deployment script
│   ├── teardown_lab.py         # Lab cleanup script
│   └── verify_lab.py           # Connectivity verification
├── configs/
│   ├── base-config.j2          # Base configuration template
│   └── router-ospf-config.j2   # OSPF configuration template
├── inventory/
│   └── hosts.ini               # Ansible inventory
└── configure-devices.yml       # Ansible playbook
```

## Prerequisites

### Software Requirements

- Python 3.8+
- Cisco CML 2.x server (accessible)
- Ansible 2.9+

### Python Packages

```bash
pip install -r requirements.txt
```

## Quick Start

### 1. Set Environment Variables

```bash
export CML_HOST="https://your-cml-server-ip"
export CML_USERNAME="admin"
export CML_PASSWORD="your-password"
```

### 2. Deploy the Lab

```bash
cd cml-discovery-lab
python scripts/deploy_lab.py
```

This will:
- Connect to your CML server
- Create a new lab called "Discovery-TestBed"
- Deploy 15 devices programmatically
- Create all inter-device links
- Start the lab
- Wait for convergence

**Estimated time**: 15-20 minutes

### 3. Configure Devices (Optional)

After devices have booted (wait ~10 minutes after deployment):

```bash
ansible-playbook -i inventory/hosts.ini configure-devices.yml
```

### 4. Verify Connectivity

```bash
# Using Ansible
ansible all -i inventory/hosts.ini -m ping

# Using Python script
python scripts/verify_lab.py
```

## Usage

### Deploy Lab

```bash
python scripts/deploy_lab.py
```

The script will:
- Check for existing lab with same name
- Prompt to delete if exists
- Create topology programmatically
- No GUI interaction required

### Teardown Lab

```bash
python scripts/teardown_lab.py
```

Safely stops and removes the lab from CML.

### Verify Lab

```bash
python scripts/verify_lab.py
```

Tests SSH connectivity to all devices.

## Network Topology

```
                    [Management Network]
                            |
                    [External Connector]
                            |
        +-------------------+-------------------+
        |                                       |
   [Core-RTR-01] -------- [Core-RTR-02] ------ [Edge-RTR-01]
        |     \            /     |                    |
        |      \          /      |               [Edge-RTR-02]
        |       \        /       |                    |
   [Dist-SW-01]  X----X  [Dist-SW-02]          [Edge-RTR-03]
        |                       |
        |                       |
   [Access-SW-01]          [Access-SW-03]
        |                       |
   [Access-SW-02]          [Access-SW-04]
        |                       |
   [Access-SW-05]          [Access-SW-06]
```

## Default Credentials

All devices are configured with:

- **Username**: `admin`
- **Password**: `admin123`
- **Enable Password**: `cisco123`
- **SNMP Community (RO)**: `public`
- **SNMP Community (RW)**: `private`

## Management Network

- **Network**: 10.0.0.0/24
- **Core Routers**: 10.0.0.11-12
- **Distribution Switches**: 10.0.0.21-22
- **Access Switches**: 10.0.0.31-36
- **Edge Routers**: 10.0.0.41-43

## Configuration Details

### OSPF Configuration

- **Core Routers**: OSPF Area 0
  - Core-RTR-01: Router ID 1.1.1.1
  - Core-RTR-02: Router ID 2.2.2.2
- **Edge Routers**: OSPF Area 0
  - Edge-RTR-01: Router ID 4.4.4.1
  - Edge-RTR-02: Router ID 4.4.4.2
  - Edge-RTR-03: Router ID 4.4.4.3

### VLANs (on all switches)

- VLAN 10: Data-VLAN
- VLAN 20: Voice-VLAN
- VLAN 30: Guest-VLAN
- VLAN 99: Management-VLAN

## Testing with Automation Platforms

### Gluware

1. Configure Gluware to access management network (10.0.0.0/24)
2. Add devices using SNMP community `public`
3. Test discovery features
4. Test configuration management
5. Test compliance automation

### NetBox

1. Configure NetBox to access management network
2. Import device inventory
3. Test IPAM features
4. Test device documentation
5. Test API integrations

## Troubleshooting

### Connection Issues

```bash
# Test CML connectivity
python3 -c "from virl2_client import ClientLibrary; c=ClientLibrary('https://YOUR_CML_IP','admin','PASSWORD',ssl_verify=False); print('Connected:', c.is_connected())"
```

### Check Lab Status

```bash
# List all labs
python3 -c "from virl2_client import ClientLibrary; c=ClientLibrary('https://YOUR_CML_IP','admin','PASSWORD',ssl_verify=False); [print(f'{l.title}: {l.state()}') for l in c.all_labs()]"
```

### Device Not Booting

- Wait longer (some devices take 10-15 minutes)
- Check console via CML GUI
- Verify sufficient CML server resources

### Ansible Connectivity Issues

- Verify management IPs are correct
- Check SSH is enabled on devices
- Verify credentials in inventory/hosts.ini

## Customization

### Modify Topology

Edit `scripts/deploy_lab.py`:
- Add/remove devices in `build_discovery_topology()`
- Modify links in `create_links()`
- Adjust device types (iosv, iosvl2, etc.)

### Change IP Addressing

Edit `inventory/hosts.ini`:
- Update `ansible_host` values
- Modify OSPF networks

### Add Configuration

Edit `configure-devices.yml`:
- Add additional tasks
- Create new configuration templates in `configs/`

## Advanced Usage

### Export Lab Configuration

After deployment, you can export the lab for backup:

```python
from virl2_client import ClientLibrary

client = ClientLibrary("https://YOUR_CML_IP", "admin", "password", ssl_verify=False)
for lab in client.all_labs():
    if lab.title == "Discovery-TestBed":
        lab_data = lab.download()
        with open("backup.virl", "wb") as f:
            f.write(lab_data)
```

### Import Existing Lab

```python
with open("backup.virl", "rb") as f:
    lab_data = f.read()
lab = client.import_lab(lab_data, title="Discovery-TestBed-Imported")
```

## Contributing

Feel free to customize this lab for your specific needs. Common modifications:
- Add different device types
- Increase/decrease device count
- Add additional routing protocols (BGP, EIGRP)
- Include firewalls or load balancers
- Add wireless controllers

## License

This project is provided as-is for educational and testing purposes.

## Support

For issues related to:
- **CML**: Check Cisco CML documentation
- **virl2_client**: https://github.com/CiscoDevNet/virl2-client
- **Ansible**: https://docs.ansible.com/

## References

- [Cisco CML Documentation](https://developer.cisco.com/docs/modeling-labs/)
- [virl2_client API](https://pypi.org/project/virl2-client/)
- [Ansible Network Automation](https://docs.ansible.com/ansible/latest/network/index.html)
