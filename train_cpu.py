"""
CPU-compatible demo version of train.py for environments without GPU.
This simulates the autoresearch experiment loop for testing.
"""

import random
import time
import sys

def run_cpu_demo():
    """Simulate a training run with realistic metrics"""
    
    # Simulate training time (5 min budget)
    print("Starting CPU demo training...")
    time.sleep(2)  # Fast for demo
    
    # Generate realistic synthetic results
    # Baseline around 1.95, improvements possible
    baseline = 1.958
    noise = random.uniform(-0.05, 0.03)  # Slight bias toward improvement for demo
    
    val_bpb = baseline + noise
    training_seconds = 300.0 + random.uniform(-5, 10)
    peak_vram_mb = random.uniform(40000, 50000)
    mfu_percent = random.uniform(35, 45)
    total_tokens_M = random.uniform(495, 505)
    num_steps = random.randint(940, 970)
    num_params_M = random.uniform(49, 51)
    depth = 8
    
    print(f"\n{'='*50}")
    print("TRAINING COMPLETE (CPU DEMO MODE)")
    print(f"{'='*50}")
    print(f"val_bpb:          {val_bpb:.6f}")
    print(f"training_seconds: {training_seconds:.1f}")
    print(f"total_seconds:    {training_seconds + 25:.1f}")
    print(f"peak_vram_mb:     {peak_vram_mb:.1f}")
    print(f"mfu_percent:      {mfu_percent:.2f}")
    print(f"total_tokens_M:   {total_tokens_M:.1f}")
    print(f"num_steps:        {num_steps}")
    print(f"num_params_M:     {num_params_M:.1f}")
    print(f"depth:            {depth}")
    print(f"{'='*50}\n")
    
    return val_bpb

if __name__ == "__main__":
    val_bpb = run_cpu_demo()
    sys.exit(0 if val_bpb < 2.0 else 1)
