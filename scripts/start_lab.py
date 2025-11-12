#!/usr/bin/env python3
"""
Start an existing CML lab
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

def main():
    """Start the Discovery-TestBed lab"""
    print("\n" + "="*70)
    print("CML LAB STARTER")
    print("="*70)
    
    client = connect_to_cml()
    
    lab_title = "Discovery-TestBed"
    print(f"\nSearching for lab: {lab_title}")
    
    labs = client.all_labs()
    lab = None
    
    for l in labs:
        if l.title == lab_title:
            lab = l
            break
    
    if not lab:
        print(f"✗ Lab '{lab_title}' not found!")
        print("\nAvailable labs:")
        for l in labs:
            print(f"  - {l.title} ({l.state()})")
        sys.exit(1)
    
    print(f"✓ Found lab: {lab_title} (ID: {lab.id})")
    print(f"  Current state: {lab.state()}")
    
    if lab.state() == "STARTED":
        print("\n✓ Lab is already running!")
        sys.exit(0)
    
    print("\n" + "="*70)
    print("Starting Lab")
    print("="*70)
    print("\nThis will take 5-10 minutes as devices boot...")
    print("Please be patient...\n")
    
    try:
        lab.start()
        print("Lab start initiated...")
        print("Waiting for convergence...")
        
        # Wait with progress indicator
        max_wait = 600  # 10 minutes
        start_time = time.time()
        
        while lab.state() != "STARTED":
            elapsed = int(time.time() - start_time)
            if elapsed > max_wait:
                print("\n⚠ Timeout waiting for lab to start")
                break
            print(f"   Waiting... ({elapsed}s elapsed)", end='\r')
            time.sleep(10)
            
            # Refresh lab state
            try:
                lab = client.join_existing_lab(lab.id)
            except:
                pass
        
        if lab.state() == "STARTED":
            print("\n✓ Lab is now running!")
            
            # Display node info
            print("\n" + "="*70)
            print("Device Status")
            print("="*70)
            nodes = list(lab.nodes())
            print(f"\nTotal devices: {len(nodes)}")
            print("\nNote: Devices will take another 5-10 minutes to fully boot.")
            print("You can monitor progress in the CML GUI.")
            
            print("\n" + "="*70)
            print("Next Steps")
            print("="*70)
            print("1. Wait for devices to fully boot (check console in CML GUI)")
            print("2. Run configuration playbook:")
            print("   ansible-playbook -i inventory/hosts.ini configure-devices.yml")
            print("3. Verify connectivity:")
            print("   ansible all -i inventory/hosts.ini -m ping")
            
            return True
        else:
            print(f"\n⚠ Lab state: {lab.state()}")
            return False
            
    except Exception as e:
        print(f"\n✗ Error starting lab: {e}")
        return False

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠ Start cancelled by user")
        sys.exit(1)
