#!/usr/bin/env python3
"""Teardown CML lab"""

import sys
from virl2_client import ClientLibrary
from getpass import getpass
import os

CML_HOST = os.getenv('CML_HOST', 'https://your-cml-server')
CML_USERNAME = os.getenv('CML_USERNAME', 'admin')
CML_PASSWORD = os.getenv('CML_PASSWORD')

def main():
    if not CML_PASSWORD:
        password = getpass("Enter CML password: ")
    else:
        password = CML_PASSWORD
    
    client = ClientLibrary(CML_HOST, CML_USERNAME, password, ssl_verify=False)
    
    lab_title = "Discovery-TestBed"
    labs = client.all_labs()
    
    for lab in labs:
        if lab.title == lab_title:
            print(f"Found lab: {lab_title} (ID: {lab.id})")
            response = input("Stop and remove this lab? (yes/no): ")
            
            if response.lower() == 'yes':
                print("Stopping lab...")
                if lab.state() != "STOPPED":
                    lab.stop()
                    lab.wait_for_convergence()
                
                print("Wiping lab...")
                lab.wipe()
                
                print("Removing lab...")
                lab.remove()
                
                print("✓ Lab removed successfully")
                return
    
    print(f"Lab '{lab_title}' not found")

if __name__ == "__main__":
    main()
