#!/usr/bin/env python3
"""
Test connection to CML server
"""

import os
import sys
from getpass import getpass

try:
    from virl2_client import ClientLibrary
except ImportError:
    print("❌ virl2_client not installed!")
    print("\nPlease install it with:")
    print("   pip install virl2-client")
    sys.exit(1)

def test_connection():
    """Test CML server connection"""
    print("="*70)
    print("CML CONNECTION TEST")
    print("="*70)
    
    # Get connection details
    cml_host = os.getenv('CML_HOST')
    cml_username = os.getenv('CML_USERNAME', 'admin')
    cml_password = os.getenv('CML_PASSWORD')
    
    if not cml_host:
        cml_host = input("\nEnter CML server URL (e.g., https://10.10.20.161): ").strip()
    
    if not cml_password:
        cml_password = getpass(f"Enter password for {cml_username}: ")
    
    print(f"\n📡 Testing connection to: {cml_host}")
    print(f"   Username: {cml_username}")
    
    # Attempt connection
    try:
        print("\n⏳ Connecting to CML server...")
        client = ClientLibrary(cml_host, cml_username, cml_password, ssl_verify=False)
        
        # Test connection by trying to list labs
        print("✅ Successfully connected to CML!")
        
        # Get server info
        print("\n" + "="*70)
        print("SERVER INFORMATION")
        print("="*70)
        
        try:
            # Check if we can authenticate
            print(f"Authentication: Successful")
            print(f"Server URL: {cml_host}")
        except Exception as e:
            print(f"Server info not available: {e}")
        
        # List existing labs
        print("\n" + "="*70)
        print("EXISTING LABS")
        print("="*70)
        
        try:
            labs = client.all_labs()
            
            if labs:
                print(f"\nFound {len(labs)} lab(s):")
                for lab in labs:
                    try:
                        state = lab.state()
                    except:
                        state = "Unknown"
                    print(f"  - {lab.title} (ID: {lab.id}, State: {state})")
            else:
                print("\nNo labs found on server")
        except Exception as e:
            print(f"Could not retrieve labs: {e}")
        
        # List available node definitions
        print("\n" + "="*70)
        print("AVAILABLE NODE DEFINITIONS")
        print("="*70)
        
        try:
            definitions = client.definitions.all()
            print(f"\nFound {len(definitions)} node definition(s):")
            
            # Filter for common Cisco devices
            cisco_defs = [d for d in definitions if 'ios' in d.id.lower() or 'cisco' in d.id.lower()]
            
            if cisco_defs:
                print("\nCisco/IOS Definitions:")
                for defn in cisco_defs[:15]:  # Show first 15
                    print(f"  - {defn.id}")
                if len(cisco_defs) > 15:
                    print(f"  ... and {len(cisco_defs) - 15} more")
            
            # Show other common definitions
            other_defs = [d for d in definitions if 'ios' not in d.id.lower() and 'cisco' not in d.id.lower()]
            if other_defs:
                print("\nOther Definitions:")
                for defn in other_defs[:10]:  # Show first 10
                    print(f"  - {defn.id}")
                if len(other_defs) > 10:
                    print(f"  ... and {len(other_defs) - 10} more")
                    
        except Exception as e:
            print(f"Could not retrieve definitions: {e}")
        
        print("\n" + "="*70)
        print("✅ CONNECTION TEST SUCCESSFUL!")
        print("="*70)
        print("\nYou can now run the deployment script:")
        print("   python scripts/deploy_lab.py")
        print("\nOr set environment variables for automatic authentication:")
        print(f"   export CML_HOST='{cml_host}'")
        print(f"   export CML_USERNAME='{cml_username}'")
        print(f"   export CML_PASSWORD='your-password'")
        
        return True
        
    except Exception as e:
        print(f"\n❌ CONNECTION FAILED!")
        print(f"\nError: {e}")
        print(f"\nError Type: {type(e).__name__}")
        
        # More specific error messages
        error_str = str(e).lower()
        if 'ssl' in error_str or 'certificate' in error_str:
            print("\n⚠️  SSL/Certificate Issue Detected")
            print("  - The script already uses ssl_verify=False")
            print("  - Try accessing CML in browser first")
        elif 'connection' in error_str or 'timeout' in error_str:
            print("\n⚠️  Network Connection Issue Detected")
            print("  - Verify CML server is reachable")
            print(f"  - Test: ping {cml_host.replace('https://', '').replace('http://', '').split(':')[0]}")
        elif 'auth' in error_str or 'password' in error_str or '401' in error_str or '403' in error_str:
            print("\n⚠️  Authentication Issue Detected")
            print("  - Verify username and password")
            print("  - Check CML user account is active")
        else:
            print("\nPossible issues:")
            print("  1. CML server URL is incorrect")
            print("  2. Username or password is wrong")
            print("  3. Network connectivity issues")
            print("  4. CML server is not running")
            print("  5. Firewall blocking connection")
        
        print("\nTroubleshooting:")
        print(f"  - Try pinging: ping {cml_host.replace('https://', '').replace('http://', '').split(':')[0]}")
        print(f"  - Try accessing in browser: {cml_host}")
        print("  - Verify credentials")
        
        return False

if __name__ == "__main__":
    try:
        success = test_connection()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Test cancelled by user")
        sys.exit(1)
