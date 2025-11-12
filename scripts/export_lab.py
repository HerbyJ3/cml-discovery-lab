#!/usr/bin/env python3
"""
Export CML lab topology to file
"""

import os
import sys
from virl2_client import ClientLibrary
from getpass import getpass
from datetime import datetime

# Configuration
CML_HOST = os.getenv('CML_HOST', 'https://your-cml-server')
CML_USERNAME = os.getenv('CML_USERNAME', 'admin')
CML_PASSWORD = os.getenv('CML_PASSWORD')

def main():
    """Export a CML lab to YAML file"""
    
    if not CML_PASSWORD:
        password = getpass("Enter CML password: ")
    else:
        password = CML_PASSWORD
    
    print("Connecting to CML...")
    client = ClientLibrary(CML_HOST, CML_USERNAME, password, ssl_verify=False)
    
    # List all labs
    print("\nAvailable labs:")
    print("="*70)
    labs = client.all_labs()
    
    for idx, lab in enumerate(labs, 1):
        try:
            state = lab.state if isinstance(lab.state, str) else lab.state()
        except:
            state = "Unknown"
        print(f"{idx}. {lab.title} (State: {state}, ID: {lab.id})")
    
    print("="*70)
    
    # Get user selection
    if len(labs) == 0:
        print("\nNo labs found!")
        sys.exit(1)
    
    selection = input("\nEnter lab number to export (or lab name): ").strip()
    
    # Find the lab
    target_lab = None
    try:
        # Try as number first
        lab_num = int(selection)
        if 1 <= lab_num <= len(labs):
            target_lab = labs[lab_num - 1]
    except ValueError:
        # Try as name
        for lab in labs:
            if lab.title.lower() == selection.lower():
                target_lab = lab
                break
    
    if not target_lab:
        print(f"✗ Lab not found: {selection}")
        sys.exit(1)
    
    print(f"\nExporting lab: {target_lab.title}")
    print(f"Lab ID: {target_lab.id}")
    
    # Get export filename
    default_filename = f"{target_lab.title.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.yaml"
    filename = input(f"\nEnter filename [{default_filename}]: ").strip()
    
    if not filename:
        filename = default_filename
    
    # Ensure .yaml extension
    if not filename.endswith('.yaml') and not filename.endswith('.yml'):
        filename += '.yaml'
    
    # Determine output path
    output_dir = input("Enter output directory [./topologies]: ").strip()
    if not output_dir:
        output_dir = "./topologies"
    
    # Create directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    output_path = os.path.join(output_dir, filename)
    
    # Download the lab
    print(f"\nDownloading lab topology...")
    try:
        lab_data = target_lab.download()
        
        # Write to file
        with open(output_path, 'wb') as f:
            f.write(lab_data)
        
        file_size = len(lab_data) / 1024  # KB
        
        print("="*70)
        print("✅ EXPORT SUCCESSFUL!")
        print("="*70)
        print(f"Lab: {target_lab.title}")
        print(f"Output file: {output_path}")
        print(f"File size: {file_size:.2f} KB")
        
        # Show lab statistics
        try:
            nodes = list(target_lab.nodes())
            links = list(target_lab.links())
            print(f"\nLab Statistics:")
            print(f"  Nodes: {len(nodes)}")
            print(f"  Links: {len(links)}")
        except:
            pass
        
        print("\nYou can now:")
        print(f"  1. Import this topology into another CML server")
        print(f"  2. Edit the YAML file manually")
        print(f"  3. Version control it (git add {output_path})")
        print(f"  4. Share it with others")
        
    except Exception as e:
        print(f"\n✗ Export failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
