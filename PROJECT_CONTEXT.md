# CML Discovery Test Bed Project

## Project Overview
Building an automated network discovery lab in Cisco CML for evaluating network automation platforms (Gluware vs NetBox).

## Current Status
- ✅ Project structure created
- ✅ Python deployment script complete (deploy_lab.py)
- ✅ 15-device Cisco topology defined
- ✅ Teardown script created
- ✅ Verification script created
- ✅ Ansible playbook for configuration
- ✅ Configuration templates (Jinja2)
- ✅ Complete documentation
- ⏳ Need to test deployment on actual CML server
- ⏳ Need to integrate with Gluware/NetBox

## Project Structure
```
cml-discovery-lab/
├── README.md                    # Complete documentation
├── PROJECT_CONTEXT.md          # This file
├── requirements.txt             # Python dependencies
├── configure-devices.yml        # Ansible playbook
├── scripts/
│   ├── deploy_lab.py           # Main CML deployment (COMPLETE)
│   ├── teardown_lab.py         # Lab cleanup (COMPLETE)
│   └── verify_lab.py           # Connectivity verification (COMPLETE)
├── configs/
│   ├── base-config.j2          # Base device config template
│   └── router-ospf-config.j2   # OSPF config template
└── inventory/
    └── hosts.ini               # Ansible inventory with IPs
```

## Environment Details
- **Platform**: Cisco CML 2.x
- **CML Server**: [TO BE CONFIGURED]
- **Target Devices**: 15 Cisco devices
  - 2x IOSv Routers (Core)
  - 3x IOSv Routers (Edge)
  - 2x IOSvL2 Switches (Distribution)
  - 6x IOSvL2 Switches (Access)
  - 1x External Connector (Management)
- **Management Network**: 10.0.0.0/24
- **Routing Protocol**: OSPF Area 0

## Key Scripts

### deploy_lab.py
Programmatically creates 15-device topology in CML:
- Connects via virl2_client API
- Creates nodes (routers/switches) with coordinates
- Establishes inter-device links programmatically
- Starts lab and waits for convergence
- NO GUI interaction required
- Fully automated deployment

### teardown_lab.py
Safely removes lab:
- Stops running lab
- Wipes configurations
- Removes from CML server

### verify_lab.py
Tests connectivity:
- SSH to all devices
- Verifies basic reachability
- Confirms configuration applied

### configure-devices.yml
Ansible playbook configures:
- Hostnames and credentials
- SSH access
- OSPF routing (on routers)
- VLANs (on switches)
- SNMP for discovery

## Dependencies
```
virl2-client>=2.0.0
ansible>=2.9
netmiko>=4.0.0
pyyaml>=5.4
```

## Next Steps

### Immediate (Testing Phase)
1. Set CML environment variables
   ```bash
   export CML_HOST="https://YOUR_CML_IP"
   export CML_USERNAME="admin"
   export CML_PASSWORD="your-password"
   ```

2. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```

3. Test CML connection
   ```bash
   python3 -c "from virl2_client import ClientLibrary; c=ClientLibrary('$CML_HOST','$CML_USERNAME','$CML_PASSWORD',ssl_verify=False); print('Connected:', c.is_connected())"
   ```

4. Run deployment
   ```bash
   python scripts/deploy_lab.py
   ```

5. Wait for devices to boot (~10 minutes)

6. Configure devices
   ```bash
   ansible-playbook -i inventory/hosts.ini configure-devices.yml
   ```

7. Verify connectivity
   ```bash
   python scripts/verify_lab.py
   ```

### Future (Integration Phase)
1. Document Gluware integration steps
2. Document NetBox integration steps
3. Create comparison matrix for evaluation
4. Add automated testing scripts
5. Create reporting templates

## Questions/Issues to Resolve
- [ ] Verify CML server has sufficient resources (CPU, RAM)
- [ ] Confirm node_definition names match CML version
  - May need "iosv-latest" vs "iosv"
  - Check with: `client.definitions.all()`
- [ ] Determine if management bridge (bridge0) is correct for your CML
- [ ] Verify IP addressing scheme doesn't conflict with existing networks
- [ ] Confirm Ansible cisco.ios collection is installed
  - `ansible-galaxy collection install cisco.ios`

## Topology Design

### Physical Layout
```
                    [Management Network 10.0.0.0/24]
                            |
                    [External Connector]
                            |
        +-------------------+-------------------+
        |                                       |
   Core-RTR-01 ----------- Core-RTR-02 ------- Edge-RTR-01
   10.0.0.11               10.0.0.12           10.0.0.41
        |     \            /     |                   |
        |      \          /      |              Edge-RTR-02
        |       \        /       |              10.0.0.42
        |        \      /        |                   |
   Dist-SW-01    X----X    Dist-SW-02          Edge-RTR-03
   10.0.0.21                10.0.0.22          10.0.0.43
        |                        |
        |                        |
   Access-SW-01            Access-SW-03
   10.0.0.31               10.0.0.33
        |                        |
   Access-SW-02            Access-SW-04
   10.0.0.32               10.0.0.34
        |                        |
   Access-SW-05            Access-SW-06
   10.0.0.35               10.0.0.36
```

### Link Summary
- Core interconnect: 1 link
- Core to Distribution: 4 links (full mesh)
- Distribution interconnect: 1 link
- Distribution to Access: 4 links
- Access layer: 2 links
- Edge router triangle: 4 links (including core connections)
- Management connections: 13 links (all devices)
- **Total**: ~30 links

## Default Credentials
- **Username**: admin
- **Password**: admin123
- **Enable**: cisco123
- **SNMP RO**: public
- **SNMP RW**: private

## Automation Platform Testing

### Gluware Testing Checklist
- [ ] Device discovery via SNMP
- [ ] Device discovery via SSH
- [ ] Topology mapping accuracy
- [ ] Configuration backup
- [ ] Configuration deployment
- [ ] Compliance checking
- [ ] Multi-vendor support (if applicable)
- [ ] API capabilities

### NetBox Testing Checklist
- [ ] Manual device import
- [ ] Automated device discovery
- [ ] IP address management (IPAM)
- [ ] Cable/connection documentation
- [ ] Custom fields and tags
- [ ] API functionality
- [ ] Integration with other tools
- [ ] Reporting capabilities

## Performance Notes
- Deployment time: ~5 minutes (topology creation)
- Boot time: ~10-15 minutes (all devices)
- Configuration time: ~5 minutes (Ansible)
- Total ready time: ~20-25 minutes

## Troubleshooting Guide

### Issue: virl2_client ImportError
```bash
pip install virl2-client
```

### Issue: Ansible cisco.ios collection not found
```bash
ansible-galaxy collection install cisco.ios
```

### Issue: CML connection refused
- Check CML server is running
- Verify network connectivity: `ping $CML_HOST`
- Check firewall rules
- Verify SSL certificate (script uses ssl_verify=False)

### Issue: Devices not booting
- Check CML server resources
- View console via CML GUI
- Wait longer (some devices take 15+ minutes)

### Issue: Ansible can't connect
- Verify management IPs are correct
- Check SSH is enabled on devices
- Verify credentials in inventory/hosts.ini
- Test manual SSH: `ssh admin@10.0.0.11`

## References
- CML API Docs: https://developer.cisco.com/docs/modeling-labs/
- virl2_client: https://pypi.org/project/virl2-client/
- Ansible Network: https://docs.ansible.com/ansible/latest/network/index.html
- NetBox: https://netbox.readthedocs.io/
- Gluware: https://www.gluware.com/documentation/

## Notes
- This lab is designed for testing/evaluation only
- Not intended for production use
- Resource requirements: ~8GB RAM, 4+ CPU cores on CML server
- Can be scaled up/down by modifying deploy_lab.py
