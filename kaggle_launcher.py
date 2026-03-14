#!/usr/bin/env python3
"""
Kaggle Launcher for AutoResearch
Handles Kaggle notebook creation, execution, and result retrieval.
"""

import os
import sys
import json
import time
import subprocess
from pathlib import Path
from typing import Optional, Dict, Any

# Kaggle API config
KAGGLE_CONFIG_DIR = Path.home() / ".kaggle"
KAGGLE_CONFIG_FILE = KAGGLE_CONFIG_DIR / "kaggle.json"

class KaggleLauncher:
    def __init__(self):
        self.notebook_name = "autoresearch-experiment"
        self.kernel_dir = Path("/tmp/kaggle_kernel")
        
    def check_kaggle_auth(self) -> bool:
        """Check if Kaggle API credentials are configured"""
        if not KAGGLE_CONFIG_FILE.exists():
            return False
        try:
            with open(KAGGLE_CONFIG_FILE) as f:
                config = json.load(f)
                return "username" in config and "key" in config
        except:
            return False
    
    def setup_kaggle_auth(self, username: str, key: str):
        """Set up Kaggle API credentials"""
        KAGGLE_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        config = {"username": username, "key": key}
        with open(KAGGLE_CONFIG_FILE, "w") as f:
            json.dump(config, f)
        os.chmod(KAGGLE_CONFIG_FILE, 0o600)
        print(f"✓ Kaggle credentials saved to {KAGGLE_CONFIG_FILE}")
    
    def install_kaggle_api(self) -> bool:
        """Install and verify Kaggle API"""
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", "kaggle", "-q"], 
                          check=True, capture_output=True)
            # Test API
            result = subprocess.run(["kaggle", "config", "view"], 
                                   capture_output=True, text=True)
            return result.returncode == 0
        except Exception as e:
            print(f"✗ Kaggle API installation failed: {e}")
            return False
    
    def create_kernel(self, experiment_gen: int = 0, description: str = "Kaggle experiment") -> str:
        """Create Kaggle kernel (notebook)"""
        # Create kernel metadata
        metadata = {
            "id": f"{self._get_username()}/{self.notebook_name}",
            "title": f"AutoResearch Experiment #{experiment_gen}",
            "code_file": "notebook.ipynb",
            "language": "python",
            "kernel_type": "notebook",
            "is_private": False,
            "enable_gpu": True,
            "enable_internet": True,
            "dataset_sources": [],
            "competition_sources": [],
            "kernel_sources": []
        }
        
        # Create notebook content
        notebook = self._create_notebook_content(experiment_gen, description)
        
        # Save kernel files
        self.kernel_dir.mkdir(parents=True, exist_ok=True)
        
        with open(self.kernel_dir / "kernel-metadata.json", "w") as f:
            json.dump(metadata, f, indent=2)
        
        with open(self.kernel_dir / "notebook.ipynb", "w") as f:
            json.dump(notebook, f, indent=2)
        
        return str(self.kernel_dir)
    
    def _get_username(self) -> str:
        """Get Kaggle username from config"""
        if KAGGLE_CONFIG_FILE.exists():
            with open(KAGGLE_CONFIG_FILE) as f:
                return json.load(f)["username"]
        return "username"
    
    def _create_notebook_content(self, gen: int, desc: str) -> Dict:
        """Create the actual notebook JSON"""
        return {
            "cells": [
                {
                    "cell_type": "code",
                    "execution_count": None,
                    "metadata": {},
                    "outputs": [],
                    "source": [
                        "# AutoResearch Experiment Runner\n",
                        f"# Generation: {gen}\n",
                        f"# Description: {desc}\n",
                        "\n",
                        "import os\n",
                        "os.environ['EXPERIMENT_GEN'] = str({gen})\n".format(gen=gen),
                        "os.environ['EXPERIMENT_DESC'] = '{desc}'\n".format(desc=desc)
                    ]
                },
                {
                    "cell_type": "code",
                    "execution_count": None,
                    "metadata": {},
                    "outputs": [],
                    "source": [
                        "# Clone and setup\n",
                        "!git clone https://github.com/karpathy/autoresearch.git\n",
                        "%cd autoresearch\n",
                        "!pip install uv -q\n",
                        "!uv sync -q"
                    ]
                },
                {
                    "cell_type": "code",
                    "execution_count": None,
                    "metadata": {},
                    "outputs": [],
                    "source": [
                        "# Prepare data (reduced shards for T4 memory)\n",
                        "!uv run prepare.py --num-shards 2"
                    ]
                },
                {
                    "cell_type": "code",
                    "execution_count": None,
                    "metadata": {},
                    "outputs": [],
                    "source": [
                        "# Run training\n",
                        "!uv run python train.py 2>&1 | tee run.log"
                    ]
                },
                {
                    "cell_type": "code",
                    "execution_count": None,
                    "metadata": {},
                    "outputs": [],
                    "source": [
                        "# Parse and display results\n",
                        "import re\n",
                        "import json\n",
                        "\n",
                        "with open('run.log') as f:\n",
                        "    log = f.read()\n",
                        "\n",
                        "# Find val_bpb\n",
                        "match = re.search(r'val_bpb:\\s*([\\d.]+)', log)\n",
                        "val_bpb = float(match.group(1)) if match else None\n",
                        "\n",
                        "results = {\n",
                        "    'gen': {gen},\n".format(gen=gen),
                        "    'val_bpb': val_bpb,\n",
                        "    'status': 'complete' if val_bpb else 'failed',\n",
                        "    'description': '{desc}',\n".format(desc=desc),
                        "    'gpu': 'T4',\n",
                        "    'provider': 'kaggle'\n",
                        "}\n",
                        "\n",
                        "print('\\n' + '='*50)\n",
                        "print('EXPERIMENT RESULTS')\n",
                        "print('='*50)\n",
                        "print(json.dumps(results, indent=2))\n",
                        "\n",
                        "# Save to file for download\n",
                        "with open('experiment_results.json', 'w') as f:\n",
                        "    json.dump(results, f, indent=2)"
                    ]
                }
            ],
            "metadata": {
                "kernelspec": {
                    "display_name": "Python 3",
                    "language": "python",
                    "name": "python3"
                },
                "language_info": {
                    "name": "python",
                    "version": "3.10.0"
                },
                "kaggle": {
                    "accelerator": "gpu"
                }
            },
            "nbformat": 4,
            "nbformat_minor": 4
        }
    
    def push_kernel(self) -> bool:
        """Push kernel to Kaggle"""
        try:
            result = subprocess.run(
                ["kaggle", "kernels", "push", "-p", str(self.kernel_dir)],
                capture_output=True, text=True, timeout=60
            )
            if result.returncode == 0:
                print(f"✓ Kernel pushed to Kaggle")
                return True
            else:
                print(f"✗ Push failed: {result.stderr}")
                return False
        except Exception as e:
            print(f"✗ Push error: {e}")
            return False
    
    def run_kernel(self) -> bool:
        """Execute kernel on Kaggle"""
        try:
            username = self._get_username()
            result = subprocess.run(
                ["kaggle", "kernels", "run", "-p", str(self.kernel_dir)],
                capture_output=True, text=True, timeout=300
            )
            if result.returncode == 0:
                print(f"✓ Kernel execution started")
                return True
            else:
                print(f"✗ Run failed: {result.stderr}")
                return False
        except Exception as e:
            print(f"✗ Run error: {e}")
            return False
    
    def check_status(self) -> Dict[str, Any]:
        """Check kernel execution status"""
        try:
            username = self._get_username()
            result = subprocess.run(
                ["kaggle", "kernels", "status", f"{username}/{self.notebook_name}"],
                capture_output=True, text=True, timeout=30
            )
            # Parse status output
            status = "unknown"
            if "complete" in result.stdout.lower():
                status = "complete"
            elif "running" in result.stdout.lower():
                status = "running"
            elif "error" in result.stdout.lower():
                status = "error"
            
            return {"status": status, "raw": result.stdout}
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def download_results(self) -> Optional[Dict]:
        """Download experiment results from Kaggle"""
        try:
            output_dir = "/tmp/kaggle_output"
            username = self._get_username()
            
            result = subprocess.run(
                ["kaggle", "kernels", "output", f"{username}/{self.notebook_name}", "-p", output_dir],
                capture_output=True, text=True, timeout=60
            )
            
            if result.returncode == 0:
                results_file = Path(output_dir) / "experiment_results.json"
                if results_file.exists():
                    with open(results_file) as f:
                        return json.load(f)
            return None
        except Exception as e:
            print(f"✗ Download failed: {e}")
            return None
    
    def run_experiment(self, gen: int = 0, desc: str = "Kaggle experiment") -> Dict[str, Any]:
        """Full experiment workflow"""
        print(f"\n{'='*60}")
        print(f"KAGGLE AUTO-RESEARCH EXPERIMENT #{gen}")
        print(f"Description: {desc}")
        print(f"{'='*60}\n")
        
        # Step 1: Check auth
        if not self.check_kaggle_auth():
            return {"success": False, "error": "Kaggle not authenticated. Run: kaggle_launcher.py setup"}
        print("✓ Kaggle authenticated")
        
        # Step 2: Install API
        if not self.install_kaggle_api():
            return {"success": False, "error": "Failed to install Kaggle API"}
        print("✓ Kaggle API ready")
        
        # Step 3: Create kernel
        kernel_path = self.create_kernel(gen, desc)
        print(f"✓ Kernel created: {kernel_path}")
        
        # Step 4: Push kernel
        if not self.push_kernel():
            return {"success": False, "error": "Failed to push kernel"}
        
        # Step 5: Run kernel
        if not self.run_kernel():
            return {"success": False, "error": "Failed to start kernel"}
        
        print(f"\n⏳ Waiting for experiment to complete (5-10 min)...")
        
        # Step 6: Poll for completion
        max_wait = 600  # 10 minutes
        waited = 0
        while waited < max_wait:
            time.sleep(30)
            waited += 30
            status = self.check_status()
            print(f"  [{waited}s] Status: {status['status']}")
            
            if status['status'] == 'complete':
                break
            elif status['status'] == 'error':
                return {"success": False, "error": "Kernel execution failed"}
        
        # Step 7: Download results
        results = self.download_results()
        if results:
            print(f"\n✓ Experiment complete!")
            print(f"  val_bpb: {results.get('val_bpb')}")
            return {"success": True, "results": results}
        
        return {"success": False, "error": "Could not retrieve results"}

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Kaggle AutoResearch Launcher")
    parser.add_argument("command", choices=["setup", "run", "status", "results"])
    parser.add_argument("--gen", type=int, default=0)
    parser.add_argument("--desc", default="Kaggle experiment")
    parser.add_argument("--username", help="Kaggle username for setup")
    parser.add_argument("--key", help="Kaggle API key for setup")
    
    args = parser.parse_args()
    
    launcher = KaggleLauncher()
    
    if args.command == "setup":
        if not args.username or not args.key:
            print("Usage: kaggle_launcher.py setup --username USERNAME --key API_KEY")
            print("\nGet your API key from: https://www.kaggle.com/settings/account")
            sys.exit(1)
        launcher.setup_kaggle_auth(args.username, args.key)
        print("\n✓ Setup complete! You can now run experiments.")
        
    elif args.command == "run":
        result = launcher.run_experiment(args.gen, args.desc)
        print(json.dumps(result, indent=2))
        
    elif args.command == "status":
        status = launcher.check_status()
        print(json.dumps(status, indent=2))
        
    elif args.command == "results":
        results = launcher.download_results()
        if results:
            print(json.dumps(results, indent=2))
        else:
            print("No results available")

if __name__ == "__main__":
    main()
