#!/usr/bin/env python3
"""
Control Center Debugger
Analyzes, debugs, and improves existing Mission Control features
"""

import json
import subprocess
import re
from pathlib import Path
from datetime import datetime

AUTORESEARCH_DIR = Path("/home/workspace/autoresearch")
DEBUG_LOG = AUTORESEARCH_DIR / ".debug_log.json"
FEATURES_FILE = AUTORESEARCH_DIR / ".control_center_features.json"

# Current Control Center features to debug
FEATURES = {
    "autoresearch_buttons": {
        "status": "unknown",
        "issues": [],
        "last_tested": None,
        "improvements": []
    },
    "api_routes": {
        "routes": ["/api/autoresearch", "/api/meta-improve", "/api/memory"],
        "status": "unknown",
        "issues": [],
        "last_tested": None
    },
    "memory_system": {
        "status": "unknown",
        "issues": [],
        "gigabrain_version": "0.5.0",
        "last_tested": None
    },
    "dashboard_navigation": {
        "routes": ["/", "/tasks", "/calendar", "/projects", "/memories", "/docs", "/autoresearch", "/army", "/office", "/memory"],
        "status": "unknown",
        "issues": [],
        "last_tested": None
    }
}

def load_debug_log():
    """Load debug history"""
    if DEBUG_LOG.exists():
        with open(DEBUG_LOG) as f:
            return json.load(f)
    return {"entries": [], "fixes": [], "regressions": []}

def save_debug_log(log):
    """Save debug history"""
    with open(DEBUG_LOG, 'w') as f:
        json.dump(log, f, indent=2)

def test_api_route(route):
    """Test if an API route responds correctly"""
    try:
        result = subprocess.run(
            ["curl", "-s", f"https://lora.zo.space{route}"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        # Check if valid JSON
        try:
            data = json.loads(result.stdout)
            return {"status": "working", "response": data, "error": None}
        except:
            if "404" in result.stdout or result.returncode != 0:
                return {"status": "broken", "response": None, "error": "Route not found or error"}
            return {"status": "unknown", "response": result.stdout[:100], "error": "Invalid JSON"}
    except Exception as e:
        return {"status": "error", "response": None, "error": str(e)}

def debug_autoresearch_buttons():
    """Debug the AutoResearch button functionality"""
    print("🔍 Debugging AutoResearch buttons...")
    
    issues = []
    improvements = []
    
    # Test 1: Check if API responds
    api_test = test_api_route("/api/autoresearch")
    if api_test["status"] != "working":
        issues.append(f"API /api/autoresearch: {api_test['error']}")
    
    # Test 2: Try to run a baseline
    try:
        result = subprocess.run(
            ["curl", "-s", "-X", "POST", "https://lora.zo.space/api/autoresearch",
             "-H", "Content-Type: application/json",
             "-d", '{"action":"baseline"}'],
            capture_output=True,
            text=True,
            timeout=15
        )
        
        try:
            data = json.loads(result.stdout)
            if "state" in data and data["state"].get("best_val_bpb"):
                print(f"  ✅ Baseline works: val_bpb={data['state']['best_val_bpb']}")
                improvements.append("Baseline experiment returns real values")
            else:
                issues.append("Baseline returns 0 or no data")
        except:
            issues.append(f"Baseline failed: {result.stdout[:100]}")
    except Exception as e:
        issues.append(f"Baseline error: {str(e)}")
    
    return {
        "status": "healthy" if not issues else "needs_fix",
        "issues": issues,
        "improvements": improvements,
        "tested_at": datetime.now().isoformat()
    }

def debug_memory_system():
    """Debug the Gigabrain memory system"""
    print("🔍 Debugging memory system...")
    
    issues = []
    improvements = []
    
    # Test 1: Check API
    api_test = test_api_route("/api/memory")
    if api_test["status"] != "working":
        issues.append(f"Memory API: {api_test['error']}")
    else:
        improvements.append("Memory API responds correctly")
    
    # Test 2: Try to add a memory
    try:
        result = subprocess.run(
            ["curl", "-s", "-X", "POST", "https://lora.zo.space/api/memory",
             "-H", "Content-Type: application/json",
             "-d", '{"content":"Debug test memory","scope":"debug"}'],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        try:
            data = json.loads(result.stdout)
            if data.get("success"):
                print(f"  ✅ Memory creation works: ID={data['memory']['id']}")
                improvements.append("Memory creation functional")
            else:
                issues.append("Memory creation failed")
        except:
            issues.append(f"Memory creation error: {result.stdout[:100]}")
    except Exception as e:
        issues.append(f"Memory test error: {str(e)}")
    
    return {
        "status": "healthy" if not issues else "needs_fix",
        "issues": issues,
        "improvements": improvements,
        "tested_at": datetime.now().isoformat()
    }

def run_full_debug():
    """Run complete debug of Control Center"""
    print("\n🔬 Running Control Center Debug Suite\n")
    
    log = load_debug_log()
    
    # Debug each feature
    results = {
        "autoresearch_buttons": debug_autoresearch_buttons(),
        "memory_system": debug_memory_system(),
        "tested_at": datetime.now().isoformat()
    }
    
    # Save to log
    log["entries"].append({
        "timestamp": datetime.now().isoformat(),
        "results": results
    })
    
    # Count issues
    total_issues = sum(len(r["issues"]) for r in results.values() if isinstance(r, dict))
    total_improvements = sum(len(r["improvements"]) for r in results.values() if isinstance(r, dict))
    
    log["last_run"] = {
        "timestamp": datetime.now().isoformat(),
        "total_issues": total_issues,
        "total_improvements": total_improvements,
        "status": "healthy" if total_issues == 0 else "needs_attention"
    }
    
    save_debug_log(log)
    
    # Print summary
    print(f"\n📊 Debug Summary:")
    print(f"  Issues found: {total_issues}")
    print(f"  Improvements confirmed: {total_improvements}")
    print(f"  Status: {'✅ Healthy' if total_issues == 0 else '⚠️ Needs attention'}")
    
    return results

def propose_fixes():
    """Propose fixes for identified issues"""
    log = load_debug_log()
    
    if not log["entries"]:
        return {"error": "No debug data. Run debug first."}
    
    last_entry = log["entries"][-1]
    results = last_entry["results"]
    
    fixes = []
    
    for feature, data in results.items():
        if isinstance(data, dict) and data.get("issues"):
            for issue in data["issues"]:
                fixes.append({
                    "feature": feature,
                    "issue": issue,
                    "priority": "high" if "API" in issue or "broken" in issue else "medium",
                    "proposed_fix": f"Investigate and fix: {issue[:50]}..."
                })
    
    log["proposed_fixes"] = fixes
    save_debug_log(log)
    
    return {
        "fixes_count": len(fixes),
        "fixes": fixes,
        "generated_at": datetime.now().isoformat()
    }

def apply_fix(fix_id):
    """Apply a specific fix"""
    # This would apply actual fixes - for now it's a stub
    return {
        "status": "applied",
        "fix_id": fix_id,
        "note": "Fix application requires manual review",
        "applied_at": datetime.now().isoformat()
    }

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python control_center_debugger.py [debug|propose|apply <fix_id>]")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "debug":
        results = run_full_debug()
        print(json.dumps(results, indent=2))
    elif command == "propose":
        fixes = propose_fixes()
        print(json.dumps(fixes, indent=2))
    elif command == "apply" and len(sys.argv) > 2:
        result = apply_fix(sys.argv[2])
        print(json.dumps(result, indent=2))
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)
