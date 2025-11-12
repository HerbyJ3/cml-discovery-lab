#!/usr/bin/env python3
"""
Deploy CML Lab from YAML Topology File
This script imports a YAML topology and displays device placement for verification
"""

import os
import sys
import yaml
import argparse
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

def load_yaml_topology(yaml_file):
    """Load topology from YAML file"""
    print(f"\nLoading topology from: {yaml_file}")
    
    try:
        with open(yaml_file, 'r') as f:
            topology = yaml.safe_load(f)
        
        print(f"✓ Topology loaded: {topology['lab']['title']}")
        print(f"  Description: {topology['lab']['description']}")
        print(f"  Version: {topology['lab']['version']}")
        print(f"  Nodes: {len(topology['nodes'])}")
        print(f"  Links: {len(topology['links'])}")
        
        return topology
    except Exception as e:
        print(f"✗ Failed to load YAML: {e}")
        sys.exit(1)

def visualize_topology(topology):
    """Display ASCII visualization of topology layout"""
    print("\n" + "="*80)
    print("TOPOLOGY LAYOUT VISUALIZATION")
    print("="*80)
    
    nodes = topology['nodes']
    
    # Find bounds
    min_x = min(node['x'] for node in nodes)
    max_x = max(node['x'] for node in nodes)
    min_y = min(node['y'] for node in nodes)
    max_y = max(node['y'] for node in nodes)
    
    print(f"\nCanvas bounds: X({min_x} to {max_x}), Y({min_y} to {max_y})")
    
    # Group nodes by approximate Y position (floors/layers)
    y_tolerance = 50
    layers = {}
    
    for node in nodes:
        y_key = round(node['y'] / y_tolerance) * y_tolerance
        if y_key not in layers:
            layers[y_key] = []
        layers[y_key].append(node)
    
    print(f"\n{len(layers)} horizontal layers detected")
    print("\nDevice Placement by Layer (Top to Bottom):")
    print("-" * 80)
    
    for y_pos in sorted(layers.keys()):
        print(f"\nY ≈ {y_pos}:")
        layer_nodes = sorted(layers[y_pos], key=lambda n: n['x'])
        for node in layer_nodes:
            node_type = node['node_definition']
            print(f"  X={node['x']:>6}, Y={node['y']:>6}  │  {node['label']:<20} ({node_type})")
    
    print("-" * 80)

def display_device_table(topology):
    """Display detailed device table"""
    print("\n" + "="*80)
    print("DEVICE INVENTORY")
    print("="*80)
    
    nodes = topology['nodes']
    
    print(f"\n{'Label':<25} {'Type':<20} {'Position (X,Y)':<15} {'Interfaces':<10}")
    print("-" * 80)
    
    # Group by device type
    device_types = {}
    for node in nodes:
        node_type = node['node_definition']
        if node_type not in device_types:
            device_types[node_type] = []
        device_types[node_type].append(node)
    
    for device_type in sorted(device_types.keys()):
        print(f"\n{device_type.upper()}:")
        for node in sorted(device_types[device_type], key=lambda n: n['label']):
            label = node['label']
            position = f"({node['x']}, {node['y']})"
            iface_count = len(node.get('interfaces', []))
            print(f"  {label:<23} {device_type:<18} {position:<15} {iface_count:<10}")
    
    print("-" * 80)
    print(f"\nTotal Devices: {len(nodes)}")
    
    # Count by type
    print("\nDevice Type Summary:")
    for device_type, nodes_list in sorted(device_types.items()):
        print(f"  {device_type}: {len(nodes_list)}")

def display_connections(topology):
    """Display connection matrix"""
    print("\n" + "="*80)
    print("NETWORK CONNECTIONS")
    print("="*80)
    
    links = topology['links']
    nodes = {node['id']: node['label'] for node in topology['nodes']}
    
    print(f"\n{'From Device':<25} {'Interface':<20} {'To Device':<25} {'Interface':<20}")
    print("-" * 90)
    
    for link in links:
        n1_label = nodes.get(link['n1'], 'Unknown')
        n2_label = nodes.get(link['n2'], 'Unknown')
        
        # Get interface labels
        n1_iface = f"i{link['i1']}"
        n2_iface = f"i{link['i2']}"
        
        # Try to get interface label from nodes
        for node in topology['nodes']:
            if node['id'] == link['n1']:
                if link['i1'] < len(node.get('interfaces', [])):
                    n1_iface = node['interfaces'][link['i1']].get('label', n1_iface)
            if node['id'] == link['n2']:
                if link['i2'] < len(node.get('interfaces', [])):
                    n2_iface = node['interfaces'][link['i2']].get('label', n2_iface)
        
        print(f"{n1_label:<25} {n1_iface:<20} {n2_label:<25} {n2_iface:<20}")
    
    print("-" * 90)
    print(f"\nTotal Links: {len(links)}")

def check_existing_lab(client, lab_title):
    """Check if lab already exists"""
    try:
        labs = client.all_labs()
        for lab in labs:
            if lab.title == lab_title:
                print(f"\n⚠ Lab '{lab_title}' already exists (ID: {lab.id})")
                return lab
        return None
    except Exception as e:
        print(f"Error checking existing labs: {e}")
        return None

def import_topology(client, topology_file):
    """Import topology into CML"""
    print("\n" + "="*80)
    print("IMPORTING TOPOLOGY TO CML")
    print("="*80)
    
    try:
        with open(topology_file, 'r') as f:
            topology_yaml = f.read()
        
        print("\nImporting topology...")
        lab = client.import_lab(topology=topology_yaml, title=None)
        
        print(f"✓ Lab imported successfully")
        print(f"  Lab ID: {lab.id}")
        print(f"  Lab Title: {lab.title}")
        
        return lab
        
    except Exception as e:
        print(f"✗ Failed to import topology: {e}")
        return None

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Deploy CML lab from YAML topology file')
    parser.add_argument('yaml_file', help='Path to YAML topology file')
    parser.add_argument('--import', dest='do_import', action='store_true',
                       help='Import topology to CML server (default: just visualize)')
    parser.add_argument('--start', action='store_true',
                       help='Start lab after importing')
    
    args = parser.parse_args()
    
    # Check if file exists
    if not os.path.exists(args.yaml_file):
        print(f"✗ File not found: {args.yaml_file}")
        sys.exit(1)
    
    # Load topology
    topology = load_yaml_topology(args.yaml_file)
    
    # Visualize
    visualize_topology(topology)
    display_device_table(topology)
    display_connections(topology)
    
    # Import if requested
    if args.do_import:
        client = connect_to_cml()
        
        # Check for existing lab
        lab_title = topology['lab']['title']
        existing_lab = check_existing_lab(client, lab_title)
        
        if existing_lab:
            response = input("\nDelete existing lab and reimport? (yes/no): ")
            if response.lower() == 'yes':
                print("Removing existing lab...")
                if existing_lab.state() == "STARTED":
                    existing_lab.stop()
                    existing_lab.wait_for_convergence()
                existing_lab.wipe()
                existing_lab.remove()
                print("✓ Existing lab removed")
            else:
                print("Keeping existing lab, no import performed")
                sys.exit(0)
        
        # Import topology
        lab = import_topology(client, args.yaml_file)
        
        if lab and args.start:
            print("\n" + "="*80)
            print("STARTING LAB")
            print("="*80)
            print("\nThis may take 5-10 minutes...")
            lab.start()
            print("✓ Lab start initiated")
            print("\nCheck CML GUI to monitor device boot progress")
    else:
        print("\n" + "="*80)
        print("VISUALIZATION ONLY MODE")
        print("="*80)
        print("\nTo import this topology to CML, run:")
        print(f"  python3 {sys.argv[0]} {args.yaml_file} --import")
        print("\nTo import and start:")
        print(f"  python3 {sys.argv[0]} {args.yaml_file} --import --start")
    
    print("\n✓ Script completed successfully!\n")

if __name__ == "__main__":
    main()
