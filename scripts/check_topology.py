#!/usr/bin/env python3
"""
Topology Visualization Script
Displays device placements from CML topology YAML files
"""

import yaml
import sys
from pathlib import Path

def visualize_topology(yaml_file):
    """Parse and visualize the topology layout"""
    
    with open(yaml_file, 'r') as f:
        topology = yaml.safe_load(f)
    
    print(f"\n{'='*80}")
    print(f"Topology: {topology['lab']['title']}")
    print(f"Description: {topology['lab']['description']}")
    print(f"Version: {topology['lab']['version']}")
    print(f"{'='*80}\n")
    
    # Get nodes and their positions
    nodes = topology['nodes']
    
    # Calculate bounds
    x_coords = [n['x'] for n in nodes]
    y_coords = [n['y'] for n in nodes]
    
    x_min, x_max = min(x_coords), max(x_coords)
    y_min, y_max = min(y_coords), max(y_coords)
    
    print(f"Topology Bounds: X({x_min} to {x_max}), Y({y_min} to {y_max})\n")
    
    # Group by floors (based on annotations)
    print("Device Placement by Floor:\n")
    
    floor_ranges = {
        'Floor 1': (-360, -40),
        'Floor 2': (-40, 280),
        'Floor 3': (280, 520)
    }
    
    # Sort nodes by y-coordinate (top to bottom) then x-coordinate
    sorted_nodes = sorted(nodes, key=lambda n: (n['y'], n['x']))
    
    # Core devices (top layer)
    print("Core Layer (y < 100):")
    print("-" * 70)
    core_devices = [n for n in sorted_nodes if n['y'] < 100]
    for node in core_devices:
        node_type = node['node_definition']
        print(f"  [{node['id']:4}] {node['label']:20} ({node_type:15}) @ ({node['x']:4}, {node['y']:4})")
    
    # Distribution layer
    print("\nDistribution Layer (y 100-500):")
    print("-" * 70)
    dist_devices = [n for n in sorted_nodes if 100 <= n['y'] < 500]
    for node in dist_devices:
        node_type = node['node_definition']
        print(f"  [{node['id']:4}] {node['label']:20} ({node_type:15}) @ ({node['x']:4}, {node['y']:4})")
    
    # Access layer
    print("\nAccess Layer (y >= 500):")
    print("-" * 70)
    access_devices = [n for n in sorted_nodes if n['y'] >= 500]
    for node in access_devices:
        node_type = node['node_definition']
        floor = "Unknown"
        for f_name, (x_start, x_end) in floor_ranges.items():
            if x_start <= node['x'] < x_end:
                floor = f_name
                break
        print(f"  [{node['id']:4}] {node['label']:20} ({node_type:15}) @ ({node['x']:4}, {node['y']:4}) - {floor}")
    
    # Summary by device type
    print("\n" + "="*80)
    print("Device Summary by Type:")
    print("-" * 70)
    
    device_types = {}
    for node in nodes:
        dtype = node['node_definition']
        device_types[dtype] = device_types.get(dtype, 0) + 1
    
    for dtype, count in sorted(device_types.items()):
        devices = [n['label'] for n in nodes if n['node_definition'] == dtype]
        print(f"  {dtype:20}: {count:2} device(s) - {', '.join(devices)}")
    
    # Links summary
    print("\n" + "="*80)
    print(f"Total Links: {len(topology['links'])}")
    print("-" * 70)
    
    return topology

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python check_topology.py <topology.yaml>")
        print("\nAvailable topologies:")
        topologies_dir = Path("/home/ahead/cml-discovery-lab/topologies")
        if topologies_dir.exists():
            for topo in topologies_dir.glob("*.yaml"):
                print(f"  - {topo}")
        sys.exit(1)
    
    yaml_file = sys.argv[1]
    
    if not Path(yaml_file).exists():
        print(f"Error: File '{yaml_file}' not found")
        sys.exit(1)
    
    visualize_topology(yaml_file)
