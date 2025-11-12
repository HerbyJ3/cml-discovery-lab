#!/usr/bin/env python3
"""
CML Discovery Test Bed Deployment Script
Deploys a 15-device Cisco topology for testing network automation platforms
"""

import os
import sys
import time
from virl2_client import ClientLibrary
from getpass import getpass

# Configuration
CML_HOST = os.getenv('CML_HOST', 'https://your-cml-server')
CML_USERNAME = os.getenv('CML_USERNAME', 'admin')
CML_PASSWORD = os.getenv('CML_PASSWORD')

def connect_to_cml():
    """Establish connection to CML server"""
    print(f"Connecting to CML server: {CML_HOST}")
    
    if not CML_PASSWORD:
        password = getpass("Enter CML password: ")
    else:
        password = CML_PASSWORD
    
    try:
        client = ClientLibrary(CML_HOST, CML_USERNAME, password, ssl_verify=False)
        print("✓ Successfully connected to CML")
        return client
    except Exception as e:
        print(f"✗ Failed to connect to CML: {e}")
        sys.exit(1)

def check_existing_lab(client, lab_title):
    """Check if lab already exists and handle it"""
    try:
        labs = client.all_labs()
        for lab in labs:
            if lab.title == lab_title:
                print(f"⚠ Lab '{lab_title}' already exists (ID: {lab.id})")
                response = input("Delete existing lab? (yes/no): ")
                if response.lower() == 'yes':
                    print(f"Stopping and removing lab {lab.id}...")
                    if lab.state() == "STARTED":
                        lab.stop()
                        lab.wait_for_convergence()
                    lab.wipe()
                    lab.remove()
                    print("✓ Existing lab removed")
                    return None
                else:
                    return lab
        return None
    except Exception as e:
        print(f"Error checking existing labs: {e}")
        return None

def build_discovery_topology(lab):
    """Build the 15-device discovery test bed topology"""
    print("\n" + "="*70)
    print("Building Discovery Test Bed Topology")
    print("="*70)
    
    nodes = {}
    
    # CORE ROUTERS (2)
    print("\n1. Creating Core Routers...")
    nodes['core-rtr-01'] = lab.create_node(
        label="Core-RTR-01",
        node_definition="iosv",
        x=100, y=100,
        populate_interfaces=True
    )
    nodes['core-rtr-01'].configuration = "hostname Core-RTR-01\n"
    print("   ✓ Core-RTR-01 created")
    
    nodes['core-rtr-02'] = lab.create_node(
        label="Core-RTR-02",
        node_definition="iosv",
        x=300, y=100,
        populate_interfaces=True
    )
    nodes['core-rtr-02'].configuration = "hostname Core-RTR-02\n"
    print("   ✓ Core-RTR-02 created")
    
    # DISTRIBUTION SWITCHES (2)
    print("\n2. Creating Distribution Switches...")
    nodes['dist-sw-01'] = lab.create_node(
        label="Dist-SW-01",
        node_definition="iosvl2",
        x=100, y=250,
        populate_interfaces=True
    )
    nodes['dist-sw-01'].configuration = "hostname Dist-SW-01\n"
    print("   ✓ Dist-SW-01 created")
    
    nodes['dist-sw-02'] = lab.create_node(
        label="Dist-SW-02",
        node_definition="iosvl2",
        x=300, y=250,
        populate_interfaces=True
    )
    nodes['dist-sw-02'].configuration = "hostname Dist-SW-02\n"
    print("   ✓ Dist-SW-02 created")
    
    # ACCESS SWITCHES (6)
    print("\n3. Creating Access Switches...")
    access_switches = [
        ("access-sw-01", "Access-SW-01", 50, 400),
        ("access-sw-02", "Access-SW-02", 150, 400),
        ("access-sw-03", "Access-SW-03", 250, 400),
        ("access-sw-04", "Access-SW-04", 350, 400),
        ("access-sw-05", "Access-SW-05", 100, 500),
        ("access-sw-06", "Access-SW-06", 300, 500),
    ]
    
    for node_id, label, x, y in access_switches:
        nodes[node_id] = lab.create_node(
            label=label,
            node_definition="iosvl2",
            x=x, y=y,
            populate_interfaces=True
        )
        nodes[node_id].configuration = f"hostname {label}\n"
        print(f"   ✓ {label} created")
    
    # EDGE ROUTERS (3)
    print("\n4. Creating Edge Routers...")
    edge_routers = [
        ("edge-rtr-01", "Edge-RTR-01", 500, 100),
        ("edge-rtr-02", "Edge-RTR-02", 600, 200),
        ("edge-rtr-03", "Edge-RTR-03", 500, 300),
    ]
    
    for node_id, label, x, y in edge_routers:
        nodes[node_id] = lab.create_node(
            label=label,
            node_definition="iosv",
            x=x, y=y,
            populate_interfaces=True
        )
        nodes[node_id].configuration = f"hostname {label}\n"
        print(f"   ✓ {label} created")
    
    # Don't create management connector - causes issues with interface creation
    # Management will be via in-band access
    print("\n5. Synchronizing with CML server...")
    print("   This allows interfaces to be created...")
    time.sleep(2)  # Give server time to process
    
    return nodes

def create_links(lab, nodes):
    """Create all inter-device links"""
    print("\n" + "="*70)
    print("Creating Network Links")
    print("="*70)
    
    # Helper function to get interface by index (skipping Loopback0)
    def get_interface(node, interface_number):
        """
        Get physical interface by number.
        Interface 0 = GigabitEthernet0/0 (index 1 in list, since Loopback0 is at index 0)
        """
        try:
            interfaces = list(node.interfaces())
            # Skip index 0 (Loopback0) and start from index 1 for physical interfaces
            physical_index = interface_number + 1
            
            if physical_index < len(interfaces):
                return interfaces[physical_index]
            else:
                print(f"      Warning: Node {node.label} only has {len(interfaces)-1} physical interfaces, requested interface {interface_number}")
                return None
        except Exception as e:
            print(f"      Error getting interface {interface_number} for {node.label}: {e}")
            return None
    
    links = []
    
    print("\n1. Core Layer Links...")
    # Core router interconnect (Gi0/0 to Gi0/0)
    links.append(("core-rtr-01", 0, "core-rtr-02", 0, "Core interconnect"))
    
    print("\n2. Core to Distribution Links...")
    # Core to Distribution
    links.append(("core-rtr-01", 1, "dist-sw-01", 0, "Core-RTR-01 to Dist-SW-01"))
    links.append(("core-rtr-01", 2, "dist-sw-02", 0, "Core-RTR-01 to Dist-SW-02"))
    links.append(("core-rtr-02", 1, "dist-sw-01", 1, "Core-RTR-02 to Dist-SW-01"))
    links.append(("core-rtr-02", 2, "dist-sw-02", 1, "Core-RTR-02 to Dist-SW-02"))
    
    print("\n3. Distribution Layer Links...")
    # Distribution interconnect
    links.append(("dist-sw-01", 2, "dist-sw-02", 2, "Distribution interconnect"))
    
    print("\n4. Distribution to Access Links...")
    # Distribution to Access (use Gi0/3 on dist switches)
    links.append(("dist-sw-01", 3, "access-sw-01", 0, "Dist-SW-01 to Access-SW-01"))
    links.append(("dist-sw-02", 3, "access-sw-02", 0, "Dist-SW-02 to Access-SW-02"))
    # Note: Can't connect to access-sw-03/04 without more interfaces on dist switches
    # Instead connect access switches 3&4 to access switches 1&2
    links.append(("access-sw-01", 1, "access-sw-03", 0, "Access-SW-01 to Access-SW-03"))
    links.append(("access-sw-02", 1, "access-sw-04", 0, "Access-SW-02 to Access-SW-04"))
    
    print("\n5. Access Layer Links...")
    # Access layer interconnects
    links.append(("access-sw-03", 1, "access-sw-05", 0, "Access-SW-03 to Access-SW-05"))
    links.append(("access-sw-04", 1, "access-sw-06", 0, "Access-SW-04 to Access-SW-06"))
    
    print("\n6. Edge Router Links...")
    # Edge routers (using Gi0/3 on core-rtr-02)
    links.append(("core-rtr-02", 3, "edge-rtr-01", 0, "Core-RTR-02 to Edge-RTR-01"))
    links.append(("edge-rtr-01", 1, "edge-rtr-02", 0, "Edge-RTR-01 to Edge-RTR-02"))
    links.append(("edge-rtr-02", 1, "edge-rtr-03", 0, "Edge-RTR-02 to Edge-RTR-03"))
    links.append(("edge-rtr-03", 1, "core-rtr-01", 3, "Edge-RTR-03 to Core-RTR-01"))
    
    print("\n7. Management Network Links...")
    # Note: With only 4 interfaces per device, we don't have dedicated management ports
    # Management will be configured via in-band (using data interfaces)
    print("   Skipping dedicated management links (using in-band management)")
    
    # Create all links
    created = 0
    failed = 0
    
    for node_a_id, iface_num_a, node_b_id, iface_num_b, description in links:
        try:
            if node_a_id not in nodes or node_b_id not in nodes:
                print(f"   ✗ {description}: Node not found")
                failed += 1
                continue
            
            node_a = nodes[node_a_id]
            node_b = nodes[node_b_id]
            
            iface_a = get_interface(node_a, iface_num_a)
            iface_b = get_interface(node_b, iface_num_b)
            
            if not iface_a or not iface_b:
                print(f"   ✗ {description}: Interface not found")
                failed += 1
                continue
            
            lab.create_link(iface_a, iface_b)
            print(f"   ✓ {description}")
            created += 1
            
        except Exception as e:
            print(f"   ✗ {description}: {e}")
            failed += 1
    
    print(f"\n   Total: {created} links created, {failed} failed")
    
    if failed == 0:
        print("\n✅ All links created successfully!")
    
    return created, failed

def start_lab(lab):
    """Start the lab and wait for convergence"""
    print("\n" + "="*70)
    print("Starting Lab")
    print("="*70)
    print("\nThis will take 5-10 minutes as devices boot...")
    print("Please be patient...\n")
    
    try:
        lab.start()
        print("Waiting for lab convergence...")
        
        # Wait with progress indicator
        max_wait = 600  # 10 minutes
        start_time = time.time()
        
        while lab.state() != "STARTED" or not lab.is_active():
            elapsed = int(time.time() - start_time)
            if elapsed > max_wait:
                print("\n⚠ Timeout waiting for lab to start")
                break
            print(f"   Waiting... ({elapsed}s elapsed)", end='\r')
            time.sleep(10)
        
        if lab.is_active():
            print("\n✓ Lab is running and active")
            return True
        else:
            print("\n⚠ Lab started but may not be fully converged")
            return False
            
    except Exception as e:
        print(f"\n✗ Error starting lab: {e}")
        return False

def get_node_mgmt_ip(node):
    """Try to get management IP from node"""
    try:
        # For external connector, return placeholder
        if node.node_definition == "external_connector":
            return "N/A (Bridge)"
        
        # Wait a moment for interface data
        time.sleep(1)
        
        # Get node interfaces
        for iface in node.interfaces():
            # Check if interface has IP address
            if hasattr(iface, 'ip4') and iface.ip4:
                if isinstance(iface.ip4, list) and len(iface.ip4) > 0:
                    return iface.ip4[0]
                elif isinstance(iface.ip4, str):
                    return iface.ip4
        
        return "DHCP Pending"
    except Exception as e:
        return f"Error: {str(e)[:20]}"

def display_lab_info(lab):
    """Display comprehensive lab information"""
    print("\n" + "="*70)
    print(f"LAB DEPLOYMENT COMPLETE: {lab.title}")
    print("="*70)
    print(f"Lab ID: {lab.id}")
    
    # Get state - it's a property, not a method in newer virl2_client
    try:
        state = lab.state
    except:
        state = "Unknown"
    
    print(f"State: {state}")
    
    nodes_list = list(lab.nodes())
    print(f"Total Nodes: {len(nodes_list)}")
    print(f"Total Links: {len(list(lab.links()))}")
    
    print("\n" + "="*70)
    print("Device Inventory")
    print("="*70)
    print(f"{'Device Name':<25} {'Type':<15} {'State':<12}")
    print("-" * 70)
    
    # Sort nodes by label for better readability
    for node in sorted(nodes_list, key=lambda n: n.label):
        node_type = node.node_definition
        
        # Get node state - check if it's a property or method
        try:
            node_state = node.state if isinstance(node.state, str) else node.state()
        except:
            node_state = "Unknown"
        
        print(f"{node.label:<25} {node_type:<15} {node_state:<12}")
    
    print("-" * 70)
    
    print("\n" + "="*70)
    print("Access Information")
    print("="*70)
    print("Default Credentials:")
    print("  Username: admin")
    print("  Password: admin123")
    print("  Enable:   cisco123")
    print("\nManagement: In-band via data interfaces")
    
    print("\n" + "="*70)
    print("Next Steps")
    print("="*70)
    print("1. Start the lab (CML GUI or python scripts/start_lab.py)")
    print("2. Wait 5-10 minutes for devices to fully boot")
    print("3. Verify console access to devices via CML GUI")
    print("4. Configure devices with Ansible (optional):")
    print("   ansible-playbook -i inventory/hosts.ini configure-devices.yml")
    print("5. Start testing with Gluware and NetBox")
    
    print("\n" + "="*70)
    print("\n✓ Deployment script completed successfully!")

def main():
    """Main deployment orchestration"""
    print("\n" + "="*70)
    print("CML DISCOVERY TEST BED - AUTOMATED DEPLOYMENT")
    print("="*70)
    print("\nThis script will:")
    print("  1. Connect to CML server")
    print("  2. Create a new lab with 14 Cisco devices")
    print("  3. Build topology programmatically")
    print("  4. Create all network links")
    print("\nNote: Lab will NOT be started automatically.")
    print("You can start it manually via CML GUI or run a separate start script.\n")
    
    # Connect to CML
    client = connect_to_cml()
    
    # Check for existing lab
    lab_title = "Herby Campus Discovery Test"
    existing_lab = check_existing_lab(client, lab_title)
    
    if existing_lab:
        print(f"\nUsing existing lab: {lab_title}")
        lab = existing_lab
    else:
        # Create new lab
        print(f"\nCreating new lab: {lab_title}")
        try:
            lab = client.create_lab(title=lab_title)
            lab.description = "Herby's Discovery Test Bed for Gluware and NetBox evaluation"
            lab.notes = "14 Cisco devices: 5 routers, 9 switches"
            print(f"✓ Lab created with ID: {lab.id}")
        except Exception as e:
            print(f"✗ Failed to create lab: {e}")
            sys.exit(1)
        
        # Build topology
        nodes = build_discovery_topology(lab)
        
        # Create links
        created, failed = create_links(lab, nodes)
        
        if failed > 0:
            print(f"\n⚠ Warning: {failed} link(s) failed to create")
            if failed > 5:
                response = input("Continue anyway? (yes/no): ")
                if response.lower() != 'yes':
                    sys.exit(1)
    
    # Ask user if they want to start the lab
    print("\n" + "="*70)
    print("Lab Creation Complete")
    print("="*70)
    print(f"\nLab '{lab_title}' has been created but is NOT started.")
    
    # Get state properly
    try:
        current_state = lab.state if isinstance(lab.state, str) else lab.state()
    except:
        current_state = "Unknown"
    
    print(f"Current state: {current_state}")
    
    response = input("\nWould you like to start the lab now? (yes/no): ")
    if response.lower() == 'yes':
        start_lab(lab)
    else:
        print("\n✓ Lab created but not started.")
        print("\nTo start the lab later, you can:")
        print("  1. Use the CML GUI")
        print("  2. Run: python scripts/start_lab.py")
        print(f"  3. Or manually start lab ID: {lab.id}")
    
    # Display final information
    display_lab_info(lab)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠ Deployment interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
