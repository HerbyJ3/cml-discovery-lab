#!/usr/bin/env python3
"""
Debug script to inspect node interfaces in CML
"""

import os
import sys
from virl2_client import ClientLibrary
from getpass import getpass

# Configuration
CML_HOST = os.getenv('CML_HOST', 'https://your-cml-server')
CML_USERNAME = os.getenv('CML_USERNAME', 'admin')
CML_PASSWORD = os.getenv('CML_PASSWORD')

def main():
    """Inspect interfaces of nodes in Discovery-TestBed"""
    
    if not CML_PASSWORD:
        password = getpass("Enter CML password: ")
    else:
        password = CML_PASSWORD
    
    print("Connecting to CML...")
    client = ClientLibrary(CML_HOST, CML_USERNAME, password, ssl_verify=False)
    
    # Find the Discovery-TestBed lab
    lab_title = "Discovery-TestBed"
    lab = None
    
    for l in client.all_labs():
        if l.title == lab_title:
            lab = l
            break
    
    if not lab:
        print(f"Lab '{lab_title}' not found!")
        sys.exit(1)
    
    print(f"\nFound lab: {lab_title} (ID: {lab.id})")
    print(f"State: {lab.state()}\n")
    
    print("="*80)
    print("NODE INTERFACE INSPECTION")
    print("="*80)
    
    nodes = list(lab.nodes())
    
    for node in sorted(nodes, key=lambda n: n.label):
        print(f"\n{node.label} ({node.node_definition}):")
        print(f"  Node ID: {node.id}")
        
        try:
            interfaces = list(node.interfaces())
            print(f"  Total Interfaces: {len(interfaces)}")
            
            for idx, iface in enumerate(interfaces):
                print(f"    [{idx}] {iface.label if hasattr(iface, 'label') else 'N/A'} - ID: {iface.id}")
                
        except Exception as e:
            print(f"  Error getting interfaces: {e}")

if __name__ == "__main__":
    main()
