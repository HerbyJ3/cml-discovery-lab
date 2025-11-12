#!/usr/bin/env python3
"""Verify lab deployment and connectivity"""

from netmiko import ConnectHandler
import sys

def test_device_connectivity(device_params):
    """Test SSH connectivity to a device"""
    try:
        connection = ConnectHandler(**device_params)
        output = connection.send_command("show version | include IOS")
        connection.disconnect()
        return True, output
    except Exception as e:
        return False, str(e)

def main():
    devices = [
        {"host": "10.0.0.11", "hostname": "Core-RTR-01"},
        {"host": "10.0.0.12", "hostname": "Core-RTR-02"},
        {"host": "10.0.0.21", "hostname": "Dist-SW-01"},
        {"host": "10.0.0.22", "hostname": "Dist-SW-02"},
        {"host": "10.0.0.31", "hostname": "Access-SW-01"},
        {"host": "10.0.0.32", "hostname": "Access-SW-02"},
        {"host": "10.0.0.33", "hostname": "Access-SW-03"},
        {"host": "10.0.0.34", "hostname": "Access-SW-04"},
        {"host": "10.0.0.35", "hostname": "Access-SW-05"},
        {"host": "10.0.0.36", "hostname": "Access-SW-06"},
        {"host": "10.0.0.41", "hostname": "Edge-RTR-01"},
        {"host": "10.0.0.42", "hostname": "Edge-RTR-02"},
        {"host": "10.0.0.43", "hostname": "Edge-RTR-03"},
    ]
    
    print("\nDevice Connectivity Test")
    print("=" * 60)
    
    for device in devices:
        device_params = {
            "device_type": "cisco_ios",
            "host": device["host"],
            "username": "admin",
            "password": "admin123",
            "secret": "cisco123"
        }
        
        print(f"Testing {device['hostname']}...", end=" ")
        success, result = test_device_connectivity(device_params)
        
        if success:
            print("✓ Connected")
        else:
            print(f"✗ Failed: {result}")

if __name__ == "__main__":
    main()
