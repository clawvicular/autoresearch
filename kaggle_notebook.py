"""
Kaggle Notebook for AutoResearch
This notebook runs on Kaggle's free GPU and connects back to Mission Control.
"""

# Cell 1: Setup
!git clone https://github.com/karpathy/autoresearch.git
%cd autoresearch
!pip install uv -q
!uv sync -q

# Cell 2: Prepare Data
!uv run prepare.py --num-shards 2

# Cell 3: Configure for this run
import os
import json

# Get experiment config from environment or use defaults
EXPERIMENT_GEN = os.environ.get('EXPERIMENT_GEN', '0')
EXPERIMENT_DESC = os.environ.get('EXPERIMENT_DESC', 'Kaggle baseline')
MISSION_CONTROL_URL = os.environ.get('MISSION_CONTROL_URL', '')

print(f"Running Experiment #{EXPERIMENT_GEN}: {EXPERIMENT_DESC}")

# Cell 4: Run Training
!uv run python train.py

# Cell 5: Parse Results and Report Back
import re
import json
from pathlib import Path

def parse_log_file(log_path="run.log"):
    """Parse training results from log file"""
    if not Path(log_path).exists():
        return None
    
    with open(log_path) as f:
        content = f.read()
    
    # Extract val_bpb from final line
    lines = content.strip().split('\n')
    for line in reversed(lines):
        match = re.search(r'val_bpb:\s*([\d.]+)', line)
        if match:
            return float(match.group(1))
    return None

# Get results
val_bpb = parse_log_file()

results = {
    "gen": int(EXPERIMENT_GEN),
    "val_bpb": val_bpb,
    "status": "complete" if val_bpb else "failed",
    "description": EXPERIMENT_DESC,
    "timestamp": json.dumps(datetime.now(), default=str) if 'datetime' in dir() else None,
    "provider": "kaggle",
    "gpu": "T4"
}

print(json.dumps(results, indent=2))

# Cell 6: Upload results back to Mission Control (if URL provided)
if MISSION_CONTROL_URL:
    import requests
    try:
        response = requests.post(
            f"{MISSION_CONTROL_URL}/api/autoresearch",
            json={
                "action": "report_results",
                "results": results
            },
            timeout=10
        )
        print(f"Results uploaded: {response.status_code}")
    except Exception as e:
        print(f"Upload failed: {e}")
else:
    print("No Mission Control URL configured. Results saved locally.")
    with open("kaggle_results.json", "w") as f:
        json.dump(results, f, indent=2)
