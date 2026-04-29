#!/usr/bin/env python
"""Validate all result files format and content."""
import json
import csv
import numpy as np
from pathlib import Path

print("\n=== FILE VALIDATION REPORT ===\n")

# Check analysis.md
print("1. Checking analysis.md...")
with open('results/analysis.md') as f:
    content = f.read()
    required_sections = ['### Gradient Conflict Analysis', '### Shared Representation Analysis', '### Final Performance Comparison']
    for section in required_sections:
        if section in content:
            print(f"   ✓ Found section: {section}")
        else:
            print(f"   ✗ Missing section: {section}")

# Check .npz files
print("\n2. Checking .npz files...")
for fname in ['representations_baseline.npz', 'representations_pcgrad.npz']:
    try:
        data = np.load(f'results/{fname}')
        print(f"   ✓ {fname} is valid NPZ")
        for key in data.keys():
            arr = data[key]
            print(f"      - {key}: shape {arr.shape}, dtype {arr.dtype}")
    except Exception as e:
        print(f"   ✗ Error reading {fname}: {e}")

# Check model_architecture.txt
print("\n3. Checking model_architecture.txt...")
try:
    with open('results/model_architecture.txt', encoding='utf-8') as f:
        content = f.read()
        if 'shared_backbone' in content and 'head_a' in content and 'head_b' in content:
            print("   ✓ model_architecture.txt contains shared backbone and task heads")
        else:
            print("   ✗ model_architecture.txt missing required components")
except UnicodeDecodeError:
    with open('results/model_architecture.txt', encoding='cp1252', errors='ignore') as f:
        content = f.read()
        if 'shared_backbone' in content and 'head_a' in content and 'head_b' in content:
            print("   ✓ model_architecture.txt contains shared backbone and task heads")
        else:
            print("   ✗ model_architecture.txt missing required components")

print("\n=== VALIDATION COMPLETE ===\n")
