#!/usr/bin/env python
"""Verify all 12 core requirements."""
from pathlib import Path
import json
import csv

PROJ_ROOT = Path('.')
RESULTS_DIR = PROJ_ROOT / 'results'

print("\n=== REQUIREMENTS VERIFICATION CHECKLIST ===\n")

checks_passed = 0
checks_total = 0

# Requirement 1: Docker & Docker Compose
checks_total += 1
dockerfile = PROJ_ROOT / 'Dockerfile'
docker_compose = PROJ_ROOT / 'docker-compose.yml'
if dockerfile.exists() and docker_compose.exists():
    print("✓ REQ 1: Docker & Docker Compose files exist")
    with open(dockerfile) as f:
        dockerfile_content = f.read()
    with open(docker_compose) as f:
        docker_compose_content = f.read()
    if ('streamlit run app.py' in dockerfile_content or 'streamlit run app.py' in docker_compose_content) and 'streamlit-app' in docker_compose_content and '8501' in docker_compose_content:
        print("         - Streamlit configured to run on port 8501")
        checks_passed += 1
    else:
        print("         ✗ Streamlit configuration incomplete")
else:
    print("✗ REQ 1: Missing Dockerfile or docker-compose.yml")

# Requirement 2: .env.example
checks_total += 1
env_example = PROJ_ROOT / '.env.example'
if env_example.exists():
    with open(env_example) as f:
        content = f.read()
        required_vars = ['STREAMLIT_PORT', 'RESULTS_DIR', 'EPOCHS', 'BATCH_SIZE', 'LEARNING_RATE', 'SEED']
        if all(var in content for var in required_vars):
            print("✓ REQ 2: .env.example exists with all required variables")
            checks_passed += 1
        else:
            print("✗ REQ 2: .env.example missing some environment variables")
else:
    print("✗ REQ 2: .env.example not found")

# Requirement 3: generate_model_summary.py
checks_total += 1
summary_script = PROJ_ROOT / 'generate_model_summary.py'
model_arch = RESULTS_DIR / 'model_architecture.txt'
if summary_script.exists() and model_arch.exists():
    try:
        with open(model_arch, encoding='utf-8', errors='ignore') as f:
            content = f.read()
            if 'shared_backbone' in content and 'head_a' in content and 'head_b' in content:
                print("✓ REQ 3: generate_model_summary.py exists and produces model_architecture.txt")
                print("         - Shared backbone and two task heads present")
                checks_passed += 1
            else:
                print("✗ REQ 3: model_architecture.txt missing required components")
    except Exception as e:
        print(f"✗ REQ 3: Error reading model_architecture.txt: {e}")
else:
    print("✗ REQ 3: generate_model_summary.py or model_architecture.txt not found")

# Requirement 4: train_baseline.py
checks_total += 1
baseline_script = PROJ_ROOT / 'train_baseline.py'
baseline_metrics = RESULTS_DIR / 'baseline_metrics.csv'
if baseline_script.exists() and baseline_metrics.exists():
    with open(baseline_metrics) as f:
        reader = csv.DictReader(f)
        if reader and list(reader):
            print("✓ REQ 4: train_baseline.py exists and generates baseline_metrics.csv")
            checks_passed += 1
        else:
            print("✗ REQ 4: baseline_metrics.csv is empty")
else:
    print("✗ REQ 4: train_baseline.py or baseline_metrics.csv not found")

# Requirement 5: train_pcgrad.py
checks_total += 1
pcgrad_script = PROJ_ROOT / 'train_pcgrad.py'
pcgrad_metrics = RESULTS_DIR / 'pcgrad_metrics.csv'
if pcgrad_script.exists() and pcgrad_metrics.exists():
    with open(pcgrad_metrics) as f:
        reader = csv.DictReader(f)
        if reader and list(reader):
            print("✓ REQ 5: train_pcgrad.py exists and generates pcgrad_metrics.csv")
            checks_passed += 1
        else:
            print("✗ REQ 5: pcgrad_metrics.csv is empty")
else:
    print("✗ REQ 5: train_pcgrad.py or pcgrad_metrics.csv not found")

# Requirement 6: Gradient conflict logging
checks_total += 1
gradient_file = RESULTS_DIR / 'gradient_conflict.csv'
if gradient_file.exists():
    with open(gradient_file) as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        rows = list(reader)
        if fieldnames and 'step' in fieldnames and 'cosine_similarity' in fieldnames and rows:
            print(f"✓ REQ 6: gradient_conflict.csv exists with correct schema ({len(rows)} steps logged)")
            checks_passed += 1
        else:
            print("✗ REQ 6: gradient_conflict.csv missing required columns")
else:
    print("✗ REQ 6: gradient_conflict.csv not found")

# Requirement 7: final_metrics.json
checks_total += 1
final_metrics = RESULTS_DIR / 'final_metrics.json'
if final_metrics.exists():
    try:
        with open(final_metrics) as f:
            data = json.load(f)
            if 'baseline' in data and 'pcgrad' in data:
                baseline_ok = 'task_a' in data['baseline'] and 'task_b' in data['baseline']
                pcgrad_ok = 'task_a' in data['pcgrad'] and 'task_b' in data['pcgrad']
                if baseline_ok and pcgrad_ok:
                    print("✓ REQ 7: final_metrics.json exists with correct structure")
                    checks_passed += 1
                else:
                    print("✗ REQ 7: final_metrics.json missing task data")
            else:
                print("✗ REQ 7: final_metrics.json missing baseline/pcgrad keys")
    except json.JSONDecodeError:
        print("✗ REQ 7: final_metrics.json is not valid JSON")
else:
    print("✗ REQ 7: final_metrics.json not found")

# Requirement 8: analysis.md
checks_total += 1
analysis_file = RESULTS_DIR / 'analysis.md'
if analysis_file.exists():
    with open(analysis_file) as f:
        content = f.read()
        required_sections = [
            '### Gradient Conflict Analysis',
            '### Shared Representation Analysis',
            '### Final Performance Comparison'
        ]
        if all(section in content for section in required_sections):
            print("✓ REQ 8: analysis.md exists with all required sections")
            checks_passed += 1
        else:
            missing = [s for s in required_sections if s not in content]
            print(f"✗ REQ 8: analysis.md missing sections: {missing}")
else:
    print("✗ REQ 8: analysis.md not found")

# Requirement 9: Streamlit in Docker
checks_total += 1
docker_compose_file = PROJ_ROOT / 'docker-compose.yml'
if docker_compose_file.exists():
    with open(docker_compose_file) as f:
        content = f.read()
        has_streamlit = 'streamlit-app' in content
        has_port = '8501' in content
        has_build = 'build' in content or 'image' in content
        if has_streamlit and has_port and has_build:
            print("✓ REQ 9: Streamlit configured in docker-compose.yml on port 8501")
            checks_passed += 1
        else:
            print("✗ REQ 9: Streamlit not properly configured in docker-compose.yml")
else:
    print("✗ REQ 9: docker-compose.yml not found")

# Requirement 10: Gradient conflict monitor with data-testid
checks_total += 1
app_file = PROJ_ROOT / 'app.py'
if app_file.exists():
    with open(app_file) as f:
        content = f.read()
        if 'data-testid="gradient-conflict-monitor"' in content:
            print('✓ REQ 10: Gradient conflict monitor has data-testid="gradient-conflict-monitor"')
            checks_passed += 1
        else:
            print("✗ REQ 10: Gradient conflict monitor missing data-testid attribute")
else:
    print("✗ REQ 10: app.py not found")

# Requirement 11: Performance dashboard with data-testid
checks_total += 1
if app_file.exists():
    with open(app_file) as f:
        content = f.read()
        if 'data-testid="performance-dashboard"' in content:
            print('✓ REQ 11: Performance dashboard has data-testid="performance-dashboard"')
            checks_passed += 1
        else:
            print("✗ REQ 11: Performance dashboard missing data-testid attribute")
else:
    print("✗ REQ 11: app.py not found")

# Requirement 12: Representation inspector with data-testid
checks_total += 1
if app_file.exists():
    with open(app_file) as f:
        content = f.read()
        if 'data-testid="representation-inspector"' in content:
            print('✓ REQ 12: Representation inspector has data-testid="representation-inspector"')
            checks_passed += 1
        else:
            print("✗ REQ 12: Representation inspector missing data-testid attribute")
else:
    print("✗ REQ 12: app.py not found")

print(f"\n=== SUMMARY ===")
print(f"Passed: {checks_passed}/{checks_total}")
if checks_passed == checks_total:
    print("\n✅ ALL REQUIREMENTS VERIFIED - PROJECT 100% COMPLIANT")
else:
    print(f"\n⚠️  {checks_total - checks_passed} requirement(s) need attention")
