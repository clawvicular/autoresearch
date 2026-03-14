#!/usr/bin/env python3
"""
Autoresearch Experiment Runner
Manages experiment lifecycle: setup, run, log results
"""

import os
import sys
import json
import time
import subprocess
import re
from datetime import datetime
from pathlib import Path

# Detect GPU availability
try:
    import torch
    HAS_GPU = torch.cuda.is_available()
except:
    HAS_GPU = False

AUTORESEARCH_DIR = Path("/home/workspace/autoresearch")
RESULTS_FILE = AUTORESEARCH_DIR / "results.tsv"
LOG_FILE = AUTORESEARCH_DIR / "run.log"
STATE_FILE = AUTORESEARCH_DIR / ".experiment_state.json"

def get_state():
    """Get current experiment state"""
    if STATE_FILE.exists():
        with open(STATE_FILE) as f:
            return json.load(f)
    return {
        "status": "idle",
        "current_gen": 0,
        "best_val_bpb": None,
        "experiments": [],
        "start_time": None,
        "logs": []
    }

def save_state(state):
    """Save experiment state"""
    with open(STATE_FILE, 'w') as f:
        json.dump(state, f, indent=2)

def parse_train_output(log_text):
    """Parse training output for metrics"""
    metrics = {}
    
    # Extract val_bpb
    val_match = re.search(r'val_bpb:\s+([\d.]+)', log_text)
    if val_match:
        metrics['val_bpb'] = float(val_match.group(1))
    
    # Extract other metrics
    patterns = {
        'training_seconds': r'training_seconds:\s+([\d.]+)',
        'peak_vram_mb': r'peak_vram_mb:\s+([\d.]+)',
        'mfu_percent': r'mfu_percent:\s+([\d.]+)',
        'num_params_M': r'num_params_M:\s+([\d.]+)',
        'depth': r'depth:\s+(\d+)',
        'num_steps': r'num_steps:\s+(\d+)'
    }
    
    for key, pattern in patterns.items():
        match = re.search(pattern, log_text)
        if match:
            metrics[key] = float(match.group(1))
    
    return metrics

def run_experiment(gen_number, description=""):
    """Run a single experiment"""
    state = get_state()
    state["status"] = "running"
    state["current_gen"] = gen_number
    state["start_time"] = datetime.now().isoformat()
    save_state(state)
    
    # Clear previous log
    if LOG_FILE.exists():
        LOG_FILE.unlink()
    
    # Choose train script based on GPU availability
    train_script = "train.py" if HAS_GPU else "train_cpu.py"
    
    # Run training with timeout (5 min training + buffer)
    try:
        result = subprocess.run(
            ["uv", "run", train_script],
            cwd=AUTORESEARCH_DIR,
            capture_output=True,
            text=True,
            timeout=360  # 6 minutes max
        )
        
        # Write log
        with open(LOG_FILE, 'w') as f:
            f.write(result.stdout)
            f.write(result.stderr)
        
        # Parse results
        metrics = parse_train_output(result.stdout + result.stderr)
        
        if 'val_bpb' in metrics:
            # Success
            experiment = {
                "gen": gen_number,
                "val_bpb": metrics['val_bpb'],
                "memory_gb": metrics.get('peak_vram_mb', 0) / 1024,
                "status": "complete",
                "description": description,
                "metrics": metrics,
                "timestamp": datetime.now().isoformat()
            }
            
            # Check if improved
            if state['best_val_bpb'] is None or metrics['val_bpb'] < state['best_val_bpb']:
                experiment['improved'] = True
                state['best_val_bpb'] = metrics['val_bpb']
            else:
                experiment['improved'] = False
                
        else:
            # Failed to get metrics (crash)
            experiment = {
                "gen": gen_number,
                "val_bpb": None,
                "memory_gb": 0,
                "status": "crash",
                "description": description,
                "error": "Failed to parse metrics",
                "timestamp": datetime.now().isoformat()
            }
            
    except subprocess.TimeoutExpired:
        experiment = {
            "gen": gen_number,
            "val_bpb": None,
            "memory_gb": 0,
            "status": "timeout",
            "description": description,
            "error": "Experiment exceeded time limit",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        experiment = {
            "gen": gen_number,
            "val_bpb": None,
            "memory_gb": 0,
            "status": "error",
            "description": description,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }
    
    # Update state
    state["experiments"].append(experiment)
    state["status"] = "idle"
    state["logs"].append(f"[{datetime.now().strftime('%H:%M:%S')}] Gen {gen_number}: {experiment['status']} - val_bpb: {experiment.get('val_bpb', 'N/A')}")
    save_state(state)
    
    return experiment

def start_autoresearch(num_experiments=100):
    """Start continuous autoresearch"""
    state = get_state()
    state["status"] = "autonomous"
    state["target_experiments"] = num_experiments
    save_state(state)
    
    # This would run in background - for now we just set state
    print(f"Autoresearch mode enabled. Target: {num_experiments} experiments")
    return state

def stop_autoresearch():
    """Stop autoresearch"""
    state = get_state()
    state["status"] = "idle"
    save_state(state)
    return state

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["run", "start", "stop", "status"])
    parser.add_argument("--gen", type=int, default=1)
    parser.add_argument("--desc", default="")
    parser.add_argument("--count", type=int, default=100)
    args = parser.parse_args()
    
    if args.command == "run":
        result = run_experiment(args.gen, args.desc)
        print(json.dumps(result, indent=2))
    elif args.command == "start":
        start_autoresearch(args.count)
    elif args.command == "stop":
        stop_autoresearch()
    elif args.command == "status":
        print(json.dumps(get_state(), indent=2))
