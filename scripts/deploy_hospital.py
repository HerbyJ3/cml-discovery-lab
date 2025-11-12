#!/usr/bin/env python3
"""
Hospital Campus Network Deployment Script for Cisco CML
Creates a realistic 3-floor hospital network topology with discovery server
"""

import os
import sys
import time
from virl2_client import ClientLibrary

def build_hospital_topology(lab):
    """Build the hospital campus network topology"""
    print("\n" + "="*70)
    print("Building Hospital Campus Network Topology")
    print("="*70)
    
    nodes = {}
    
    # === CORE LAYER ===
    print("\n1. Creating Core Layer (Redundant Core Routers)...")
    nodes['core-rtr-01'] = lab.create_node(
        label="Core-RTR-01",
        node_definition="iosv",
        x=40, y=0,
        populate_interfaces=True
    )
    nodes['core-rtr-01'].configuration = "hostname Core-RTR-01\n"
    print("   ✓ Core-RTR-01 created")
    
    nodes['core-rtr-02'] = lab.create_node(
        label="Core-RTR-02",
        node_definition="iosv",
        x=280, y=0,
        populate_interfaces=True
    )
    nodes['core-rtr-02'].configuration = "hostname Core-RTR-02\n"
    print("   ✓ Core-RTR-02 created")
    
    # === ISP SIMULATION ===
    print("\n2. Creating ISP Simulation...")
    nodes['iosv-isp'] = lab.create_node(
        label="iosv-isp",
        node_definition="iosv",
        x=160, y=-160,
        populate_interfaces=True
    )
    nodes['iosv-isp'].configuration = "hostname ISP-Edge\n"
    print("   ✓ ISP Edge router created")
    
    # === DISTRIBUTION LAYER ===
    print("\n3. Creating Distribution Layer (Nexus 9000 Switches)...")
    nodes['nxos9000-0'] = lab.create_node(
        label="nxos9000-0",
        node_definition="nxosv9000",
        x=40, y=240,
        populate_interfaces=True
    )
    print("   ✓ Nexus 9000-0 created")
    
    nodes['nxos9000-1'] = lab.create_node(
        label="nxos9000-1",
        node_definition="nxosv9000",
        x=280, y=240,
        populate_interfaces=True
    )
    print("   ✓ Nexus 9000-1 created")
    
    # === DISCOVERY SERVER ===
    print("\n4. Creating Discovery Server...")
    nodes['discovery-server'] = lab.create_node(
        label="Discovery Server",
        node_definition="external_connector",
        x=-680, y=240,
        populate_interfaces=True
    )
    nodes['discovery-server'].configuration = "bridge0"
    print("   ✓ Discovery Server created")
    
    # === UNMANAGED SWITCH ===
    print("\n5. Creating Unmanaged Switch...")
    nodes['unmanaged-switch-0'] = lab.create_node(
        label="unmanaged-switch-0",
        node_definition="unmanaged_switch",
        x=-520, y=240,
        populate_interfaces=True
    )
    print("   ✓ Unmanaged Switch created")
    
    # === NETBOX AGENT ===
    print("\n6. Creating Netbox Agent...")
    nodes['netbox-agent'] = lab.create_node(
        label="Netbox Agent",
        node_definition="server",
        x=-520, y=80,
        populate_interfaces=True
    )
    print("   ✓ Netbox Agent created")
    
    # === GLUWARE ===
    print("\n7. Creating GluWare...")
    nodes['gluware'] = lab.create_node(
        label="GluWare",
        node_definition="chrome",
        x=-520, y=360,
        populate_interfaces=True
    )
    print("   ✓ GluWare created")
    
    # === ACCESS LAYER - FLOOR 1 ===
    print("\n8. Creating Floor 1 Access Layer...")
    nodes['access-sw-01'] = lab.create_node(
        label="Access-SW-01",
        node_definition="iosvl2",
        x=-240, y=560,
        populate_interfaces=True
    )
    nodes['access-sw-01'].configuration = "hostname Access-SW-01\n"
    print("   ✓ Access-SW-01 created")
    
    floor1_desktops = [
        ("desktop-0", -320, 720),
        ("desktop-1", -240, 720),
        ("desktop-2", -160, 720),
    ]
    
    for label, x, y in floor1_desktops:
        nodes[label] = lab.create_node(
            label=label,
            node_definition="desktop",
            x=x, y=y,
            populate_interfaces=True
        )
        print(f"   ✓ {label} created")
    
    # === ACCESS LAYER - FLOOR 2 ===
    print("\n9. Creating Floor 2 Access Layer...")
    nodes['access-sw-02'] = lab.create_node(
        label="Access-SW-02",
        node_definition="iosvl2",
        x=120, y=560,
        populate_interfaces=True
    )
    nodes['access-sw-02'].configuration = "hostname Access-SW-02\n"
    print("   ✓ Access-SW-02 created")
    
    floor2_desktops = [
        ("desktop-3", 80, 720),
        ("desktop-4", 160, 720),
    ]
    
    for label, x, y in floor2_desktops:
        nodes[label] = lab.create_node(
            label=label,
            node_definition="desktop",
            x=x, y=y,
            populate_interfaces=True
        )
        print(f"   ✓ {label} created")
    
    # === ACCESS LAYER - FLOOR 3 ===
    print("\n10. Creating Floor 3 Access Layer...")
    nodes['iol-l2-0'] = lab.create_node(
        label="iol-l2-0",
        node_definition="ioll2-xe",
        x=400, y=560,
        populate_interfaces=True
    )
    print("   ✓ IOL-L2-0 created")
    
    floor3_desktops = [
        ("desktop-6", 320, 720),
        ("desktop-7", 400, 720),
        ("desktop-8", 480, 720),
    ]
    
    for label, x, y in floor3_desktops:
        nodes[label] = lab.create_node(
            label=label,
            node_definition="desktop",
            x=x, y=y,
            populate_interfaces=True
        )
        print(f"   ✓ {label} created")
    
    print("\n11. Synchronizing with CML server...")
    time.sleep(3)
    
    # === ADD ADDITIONAL INTERFACES ===
    print("\n12. Adding additional interfaces for redundancy...")
    
    # Add extra interfaces to nxos9000-0 (needs up to Ethernet1/6)
    nxos0_ifaces = list(nodes['nxos9000-0'].interfaces())
    while len(nxos0_ifaces) < 8:  # Loopback0 + mgmt0 + Ethernet1/1 through 1/6
        nodes['nxos9000-0'].create_interface()
        nxos0_ifaces = list(nodes['nxos9000-0'].interfaces())
    print(f"   ✓ nxos9000-0 has {len(nxos0_ifaces)} interfaces")
    
    # Add extra interfaces to nxos9000-1 (needs up to Ethernet1/5)
    nxos1_ifaces = list(nodes['nxos9000-1'].interfaces())
    while len(nxos1_ifaces) < 7:  # Loopback0 + mgmt0 + Ethernet1/1 through 1/5
        nodes['nxos9000-1'].create_interface()
        nxos1_ifaces = list(nodes['nxos9000-1'].interfaces())
    print(f"   ✓ nxos9000-1 has {len(nxos1_ifaces)} interfaces")
    
    # Add extra interfaces to Access-SW-01 (needs GigabitEthernet1/0)
    access1_ifaces = list(nodes['access-sw-01'].interfaces())
    while len(access1_ifaces) < 6:  # Loopback0 + GigabitEthernet0/0-0/3 + GigabitEthernet1/0
        nodes['access-sw-01'].create_interface()
        access1_ifaces = list(nodes['access-sw-01'].interfaces())
    print(f"   ✓ Access-SW-01 has {len(access1_ifaces)} interfaces")
    
    # Add extra interfaces to iol-l2-0 (needs Ethernet1/0)
    iol_ifaces = list(nodes['iol-l2-0'].interfaces())
    while len(iol_ifaces) < 6:  # Loopback0 + Ethernet0/0-0/3 + Ethernet1/0
        nodes['iol-l2-0'].create_interface()
        iol_ifaces = list(nodes['iol-l2-0'].interfaces())
    print(f"   ✓ iol-l2-0 has {len(iol_ifaces)} interfaces")
    
    print("\n13. Final synchronization...")
    time.sleep(2)
    
    return nodes

def create_hospital_links(lab, nodes):
    """Create all links based on hospital network design"""
    print("\n" + "="*70)
    print("Creating Network Links")
    print("="*70)
    
    def get_interface(node, label_or_index):
        """Get interface by label or index"""
        try:
            interfaces = list(node.interfaces())
            
            if isinstance(label_or_index, str):
                for iface in interfaces:
                    if hasattr(iface, 'label') and iface.label == label_or_index:
                        return iface
            
            if isinstance(label_or_index, int):
                if label_or_index >= len(interfaces):
                    return None
                return interfaces[label_or_index]
            
            return None
        except Exception as e:
            return None
    
    links = []
    created = 0
    failed = 0
    
    # === CORE LAYER LINKS ===
    print("\n1. Core Layer Links...")
    links.append(("core-rtr-01", "GigabitEthernet0/0", "core-rtr-02", "GigabitEthernet0/0", "Core-RTR-01-GigabitEthernet0/0<->Core-RTR-02-GigabitEthernet0/0"))
    
    # === ISP CONNECTIVITY ===
    print("\n2. ISP Connectivity...")
    links.append(("core-rtr-01", "GigabitEthernet0/3", "iosv-isp", "GigabitEthernet0/0", "Core-RTR-01-GigabitEthernet0/3<->iosv-isp-GigabitEthernet0/0"))
    links.append(("core-rtr-02", "GigabitEthernet0/3", "iosv-isp", "GigabitEthernet0/1", "Core-RTR-02-GigabitEthernet0/3<->iosv-isp-GigabitEthernet0/1"))
    
    # === CORE TO DISTRIBUTION ===
    print("\n3. Core to Distribution Links...")
    links.append(("core-rtr-01", "GigabitEthernet0/1", "nxos9000-0", "mgmt0", "Core-RTR-01-GigabitEthernet0/1<->nxos9000-0-mgmt0"))
    links.append(("core-rtr-02", "GigabitEthernet0/1", "nxos9000-0", "Ethernet1/1", "Core-RTR-02-GigabitEthernet0/1<->nxos9000-0-Ethernet1/1"))
    links.append(("core-rtr-01", "GigabitEthernet0/2", "nxos9000-1", "Ethernet1/2", "Core-RTR-01-GigabitEthernet0/2<->nxos9000-1-Ethernet1/2"))
    links.append(("core-rtr-02", "GigabitEthernet0/2", "nxos9000-1", "Ethernet1/4", "Core-RTR-02-GigabitEthernet0/2<->nxos9000-1-Ethernet1/4"))
    
    # === DISTRIBUTION INTERCONNECT ===
    print("\n4. Distribution Layer Links...")
    links.append(("nxos9000-1", "Ethernet1/1", "nxos9000-0", "Ethernet1/4", "nxos9000-1-Ethernet1/1<->nxos9000-0-Ethernet1/4"))
    
    # === DISTRIBUTION TO ACCESS - FLOOR 1 ===
    print("\n5. Distribution to Access (Floor 1)...")
    links.append(("nxos9000-0", "Ethernet1/2", "access-sw-01", "GigabitEthernet0/0", "nxos9000-0-Ethernet1/2<->Access-SW-01-GigabitEthernet0/0"))
    links.append(("nxos9000-1", "Ethernet1/5", "access-sw-01", "GigabitEthernet1/0", "Access-SW-01-GigabitEthernet1/0<->nxos9000-1-Ethernet1/5"))
    
    # === DISTRIBUTION TO ACCESS - FLOOR 2 ===
    print("\n6. Distribution to Access (Floor 2)...")
    links.append(("nxos9000-1", "mgmt0", "access-sw-02", "GigabitEthernet0/0", "nxos9000-1-mgmt0<->Access-SW-02-GigabitEthernet0/0"))
    links.append(("nxos9000-0", "Ethernet1/3", "access-sw-02", "GigabitEthernet0/1", "nxos9000-0-Ethernet1/3<->Access-SW-02-GigabitEthernet0/1"))
    
    # === DISTRIBUTION TO ACCESS - FLOOR 3 ===
    print("\n7. Distribution to Access (Floor 3)...")
    links.append(("nxos9000-1", "Ethernet1/3", "iol-l2-0", "Ethernet0/0", "nxos9000-1-Ethernet1/3<->iol-l2-0-Ethernet0/0"))
    links.append(("nxos9000-0", "Ethernet1/5", "iol-l2-0", "Ethernet0/1", "nxos9000-0-Ethernet1/5<->iol-l2-0-Ethernet0/1"))
    
    # === DISCOVERY INFRASTRUCTURE ===
    print("\n8. Discovery Infrastructure Links...")
    links.append(("discovery-server", "port", "unmanaged-switch-0", "port0", "Discovery Server-port<->unmanaged-switch-0-port0"))
    links.append(("unmanaged-switch-0", "port1", "netbox-agent", "eth0", "unmanaged-switch-0-port1<->Netbox Agent-eth0"))
    links.append(("unmanaged-switch-0", "port2", "nxos9000-0", "Ethernet1/6", "unmanaged-switch-0-port2<->nxos9000-0-Ethernet1/6"))
    links.append(("gluware", "eth0", "unmanaged-switch-0", "port3", "GluWare-eth0<->unmanaged-switch-0-port3"))
    
    # === END DEVICES - FLOOR 1 ===
    print("\n9. Floor 1 End Devices...")
    links.append(("desktop-2", "eth0", "access-sw-01", "GigabitEthernet0/1", "desktop-2-eth0<->Access-SW-01-GigabitEthernet0/1"))
    links.append(("desktop-1", "eth0", "access-sw-01", "GigabitEthernet0/2", "desktop-1-eth0<->Access-SW-01-GigabitEthernet0/2"))
    links.append(("desktop-0", "eth0", "access-sw-01", "GigabitEthernet0/3", "desktop-0-eth0<->Access-SW-01-GigabitEthernet0/3"))
    
    # === END DEVICES - FLOOR 2 ===
    print("\n10. Floor 2 End Devices...")
    links.append(("desktop-3", "eth0", "access-sw-02", "GigabitEthernet0/2", "desktop-3-eth0<->Access-SW-02-GigabitEthernet0/2"))
    links.append(("desktop-4", "eth0", "access-sw-02", "GigabitEthernet0/3", "desktop-4-eth0<->Access-SW-02-GigabitEthernet0/3"))
    
    # === END DEVICES - FLOOR 3 ===
    print("\n11. Floor 3 End Devices...")
    links.append(("desktop-6", "eth0", "iol-l2-0", "Ethernet0/2", "desktop-6-eth0<->iol-l2-0-Ethernet0/2"))
    links.append(("desktop-7", "eth0", "iol-l2-0", "Ethernet0/3", "desktop-7-eth0<->iol-l2-0-Ethernet0/3"))
    links.append(("desktop-8", "eth0", "iol-l2-0", "Ethernet1/0", "desktop-8-eth0<->iol-l2-0-Ethernet1/0"))
    
    # Create all links
    for node_a_id, iface_a_name, node_b_id, iface_b_name, description in links:
        try:
            if node_a_id not in nodes or node_b_id not in nodes:
                print(f"   ✗ {description}: Node not found")
                failed += 1
                continue
            
            node_a = nodes[node_a_id]
            node_b = nodes[node_b_id]
            
            iface_a = get_interface(node_a, iface_a_name)
            iface_b = get_interface(node_b, iface_b_name)
            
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

def add_visual_annotations(lab):
    """Add visual annotations for floor labels and boxes"""
    print("\n" + "="*70)
    print("Adding Visual Annotations (Floor Labels)")
    print("="*70)
    
    try:
        # Floor 1 Box (white background with gray border)
        lab.create_annotation(
            annotation_type="rectangle",
            x1=-400.0, y1=480.0,
            x2=360.0, y2=360.0,
            border_color="#808080FF",
            color="#FFFFFFFF",
            thickness=1,
            border_radius=0
        )
        print("   ✓ Floor 1 box created")
        
        # Floor 2 Box
        lab.create_annotation(
            annotation_type="rectangle",
            x1=0.0, y1=480.0,
            x2=240.0, y2=360.0,
            border_color="#808080FF",
            color="#FFFFFFFF",
            thickness=1,
            border_radius=0
        )
        print("   ✓ Floor 2 box created")
        
        # Floor 3 Box
        lab.create_annotation(
            annotation_type="rectangle",
            x1=280.0, y1=480.0,
            x2=240.0, y2=360.0,
            border_color="#808080FF",
            color="#FFFFFFFF",
            thickness=1,
            border_radius=0
        )
        print("   ✓ Floor 3 box created")
        
        # Floor 1 Text Label
        lab.create_annotation(
            annotation_type="text",
            x1=-360.0, y1=800.0,
            text_content="Floor 1 Vlan 10",
            text_font="monospace",
            text_size=21,
            text_unit="pt",
            text_bold=True,
            text_italic=False,
            color="#000000",
            border_color="#00000000",
            thickness=1,
            z_index=1
        )
        print("   ✓ Floor 1 label created")
        
        # Floor 2 Text Label
        lab.create_annotation(
            annotation_type="text",
            x1=0.0, y1=800.0,
            text_content="Floor 2 Vlan 20",
            text_font="monospace",
            text_size=18,
            text_unit="pt",
            text_bold=True,
            text_italic=False,
            color="#000000",
            border_color="#00000000",
            thickness=1,
            z_index=1
        )
        print("   ✓ Floor 2 label created")
        
        # Floor 3 Text Label
        lab.create_annotation(
            annotation_type="text",
            x1=280.0, y1=800.0,
            text_content="Floor 3 Vlan 30",
            text_font="monospace",
            text_size=18,
            text_unit="pt",
            text_bold=True,
            text_italic=False,
            color="#000000",
            border_color="#00000000",
            thickness=1,
            z_index=1
        )
        print("   ✓ Floor 3 label created")
        
        print("\n✅ All visual annotations added successfully!")
        
    except Exception as e:
        print(f"   ⚠️  Warning: Could not add annotations: {e}")
        print("   (Annotations may not be supported in this CML version)")

def main():
    """Main execution function"""
    print("="*70)
    print("HOSPITAL CAMPUS NETWORK DEPLOYMENT")
    print("="*70)
    
    CML_HOST = os.getenv('CML_HOST')
    CML_USERNAME = os.getenv('CML_USERNAME')
    CML_PASSWORD = os.getenv('CML_PASSWORD')
    
    if not CML_HOST or not CML_USERNAME or not CML_PASSWORD:
        print("\n" + "="*70)
        print("❌ ERROR: CML Server credentials not configured")
        print("="*70)
        print("\nSet environment variables:")
        print("  export CML_HOST='<your-cml-server-ip-or-hostname>'")
        print("  export CML_USERNAME='<your-username>'")
        print("  export CML_PASSWORD='<your-password>'")
        print("\nThen run the script again:")
        print("  python3 deploy_hospital.py")
        print("\n" + "="*70)
        sys.exit(1)
    
    print(f"\nConnecting to CML server: {CML_HOST}")
    print(f"Username: {CML_USERNAME}")
    
    try:
        client = ClientLibrary(CML_HOST, CML_USERNAME, CML_PASSWORD, ssl_verify=False)
        print("✓ Connected to CML successfully")
        
        lab_title = "Herby Campus Discovery Test"
        
        # Check for existing lab
        for lab in client.all_labs():
            if lab.title == lab_title:
                print(f"\n⚠️  Lab '{lab_title}' already exists!")
                response = input("Delete and recreate? (yes/no): ")
                if response.lower() == 'yes':
                    print("Deleting existing lab...")
                    lab.stop()
                    lab.wipe()
                    lab.remove()
                    print("✓ Lab deleted")
                else:
                    print("Exiting without changes.")
                    return
                break
        
        print(f"\nCreating lab: {lab_title}")
        lab = client.create_lab(title=lab_title)
        lab.description = "Herby's Discovery Test Bed for Gluware and NetBox evaluation"
        print(f"✓ Lab created: {lab.id}")
        
        nodes = build_hospital_topology(lab)
        create_hospital_links(lab, nodes)
        add_visual_annotations(lab)
        
        print("\n" + "="*70)
        print(f"LAB DEPLOYMENT COMPLETE: {lab.title}")
        print("="*70)
        print(f"Lab ID: {lab.id}")
        print(f"Total Nodes: {len(list(lab.nodes()))}")
        print(f"Total Links: {len(list(lab.links()))}")
        print("\n✓ Deployment script completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
