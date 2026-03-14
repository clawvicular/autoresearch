#!/usr/bin/env python3
"""
Meta-Improver: AutoResearch experiments on the Control Center
Proposes and evaluates improvements to the dashboard, agents, and workflows
"""

import json
import random
import re
from datetime import datetime
from pathlib import Path

AUTORESEARCH_DIR = Path("/home/workspace/autoresearch")
META_STATE_FILE = AUTORESEARCH_DIR / ".meta_improvements.json"
CONTROL_CENTER_DIR = Path("/home/workspace")

# Possible improvement categories
IMPROVEMENT_TYPES = [
    "ui_component",      # Add/modify dashboard components
    "agent_behavior",    # Adjust agent instructions
    "workflow",          # Modify task flows
    "api_endpoint",      # Add new API capabilities
    "visualization",     # Improve charts/displays
    "integration",       # Connect new tools
]

EXPERIMENT_TEMPLATES = [
    {
        "name": "Add Real-time Notifications",
        "type": "ui_component",
        "description": "Add WebSocket-based live notifications for agent activity",
        "success_metric": "User engagement time increase",
        "difficulty": 3
    },
    {
        "name": "Agent Priority Queue",
        "type": "workflow",
        "description": "Implement priority-based task scheduling for agents",
        "success_metric": "Task completion speed improvement",
        "difficulty": 4
    },
    {
        "name": "Memory Context Injection",
        "type": "agent_behavior",
        "description": "Auto-inject relevant memories into agent prompts",
        "success_metric": "Agent response relevance score",
        "difficulty": 3
    },
    {
        "name": "Experiment Results Widget",
        "type": "visualization",
        "description": "Add live experiment results to dashboard home",
        "success_metric": "Dashboard views per session",
        "difficulty": 2
    },
    {
        "name": "Cross-Agent Memory Sync",
        "type": "integration",
        "description": "Enable agents to share memories via Gigabrain",
        "success_metric": "Memory reuse across agents",
        "difficulty": 4
    },
    {
        "name": "Auto-Optimize Agent Schedules",
        "type": "workflow",
        "description": "Use experiment data to optimize when agents run",
        "success_metric": "System resource efficiency",
        "difficulty": 5
    }
]

def get_meta_state():
    """Get meta-improvement state"""
    if META_STATE_FILE.exists():
        with open(META_STATE_FILE) as f:
            return json.load(f)
    return {
        "improvements": [],
        "active_experiment": None,
        "total_proposed": 0,
        "total_completed": 0,
        "success_rate": 0.0
    }

def save_meta_state(state):
    """Save meta-improvement state"""
    with open(META_STATE_FILE, 'w') as f:
        json.dump(state, f, indent=2)

def propose_improvement():
    """Propose a new improvement based on current system state"""
    template = random.choice(EXPERIMENT_TEMPLATES)
    
    improvement = {
        "id": f"meta_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        "name": template["name"],
        "type": template["type"],
        "description": template["description"],
        "hypothesis": f"Implementing {template['name']} will improve {template['success_metric']}",
        "status": "proposed",
        "difficulty": template["difficulty"],
        "proposed_at": datetime.now().isoformat(),
        "started_at": None,
        "completed_at": None,
        "result": None,
        "impact_score": None
    }
    
    state = get_meta_state()
    state["improvements"].append(improvement)
    state["total_proposed"] += 1
    save_meta_state(state)
    
    return improvement

def start_improvement(improvement_id):
    """Begin implementing an improvement"""
    state = get_meta_state()
    
    for imp in state["improvements"]:
        if imp["id"] == improvement_id:
            imp["status"] = "in_progress"
            imp["started_at"] = datetime.now().isoformat()
            state["active_experiment"] = improvement_id
            save_meta_state(state)
            return imp
    
    return None

def complete_improvement(improvement_id, success, impact_score, notes=""):
    """Mark improvement as complete"""
    state = get_meta_state()
    
    for imp in state["improvements"]:
        if imp["id"] == improvement_id:
            imp["status"] = "completed" if success else "failed"
            imp["completed_at"] = datetime.now().isoformat()
            imp["result"] = "success" if success else "failed"
            imp["impact_score"] = impact_score
            imp["notes"] = notes
            
            if success:
                state["total_completed"] += 1
            
            # Recalculate success rate
            completed = [i for i in state["improvements"] if i["status"] in ["completed", "failed"]]
            if completed:
                successful = len([i for i in completed if i["status"] == "completed"])
                state["success_rate"] = successful / len(completed)
            
            state["active_experiment"] = None
            save_meta_state(state)
            return imp
    
    return None

def get_improvements_by_type(imp_type):
    """Get improvements of a specific type"""
    state = get_meta_state()
    return [i for i in state["improvements"] if i["type"] == imp_type]

def get_improvements_by_status(status):
    """Get improvements by status"""
    state = get_meta_state()
    return [i for i in state["improvements"] if i["status"] == status]

def generate_improvement_summary():
    """Generate summary of all improvements"""
    state = get_meta_state()
    
    by_type = {}
    for imp_type in IMPROVEMENT_TYPES:
        by_type[imp_type] = len(get_improvements_by_type(imp_type))
    
    by_status = {
        "proposed": len(get_improvements_by_status("proposed")),
        "in_progress": len(get_improvements_by_status("in_progress")),
        "completed": len(get_improvements_by_status("completed")),
        "failed": len(get_improvements_by_status("failed"))
    }
    
    # Get top improvements by impact
    completed = get_improvements_by_status("completed")
    top_improvements = sorted(
        completed, 
        key=lambda x: x.get("impact_score", 0), 
        reverse=True
    )[:5]
    
    return {
        "total_proposed": state["total_proposed"],
        "total_completed": state["total_completed"],
        "success_rate": state["success_rate"],
        "by_type": by_type,
        "by_status": by_status,
        "top_improvements": top_improvements,
        "active_experiment": state["active_experiment"]
    }

def auto_run_meta_experiment():
    """Automatically propose and potentially start an experiment"""
    # 70% chance to propose a new improvement
    if random.random() < 0.7:
        improvement = propose_improvement()
        
        # 30% chance to auto-start if difficulty <= 3
        if improvement["difficulty"] <= 3 and random.random() < 0.3:
            start_improvement(improvement["id"])
            return {
                "action": "proposed_and_started",
                "improvement": improvement
            }
        
        return {
            "action": "proposed",
            "improvement": improvement
        }
    
    return {"action": "none", "reason": "Random skip"}

def debug_feat():
    """Debugging and feature improvement for each improvement"""
    state = get_meta_state()
    for imp in state["improvements"]:
        if imp["status"] == "proposed":
            # Debugging: Check if the improvement is a duplicate
            if len([i for i in state["improvements"] if i["name"] == imp["name"]]) > 1:
                print(f"Debug: Duplicate improvement found - {imp['name']}")
                # Feature: Remove duplicate proposals
                state["improvements"] = [i for i in state["improvements"] if i["id"] != imp["id"]]
                save_meta_state(state)
                print(f"Feature: Removed duplicate proposal - {imp['name']}")
        elif imp["status"] == "in_progress":
            # Debugging: Check if the improvement has been started for more than 24 hours
            if imp["started_at"]:
                started = datetime.fromisoformat(imp["started_at"])
                if (datetime.now() - started).total_seconds() > 86400:
                    print(f"Debug: Improvement in progress for more than 24 hours - {imp['name']}")
                    # Feature: Mark as failed if no progress in 24 hours
                    imp["status"] = "failed"
                    imp["completed_at"] = datetime.now().isoformat()
                    imp["result"] = "failed"
                    imp["impact_score"] = 0
                    imp["notes"] = "No progress in 24 hours"
                    save_meta_state(state)
                    print(f"Feature: Marked as failed - {imp['name']}")
        elif imp["status"] == "completed":
            # Debugging: Check if the improvement has a valid impact score
            if imp["impact_score"] is None:
                print(f"Debug: Missing impact score for completed improvement - {imp['name']}")
                # Feature: Set a default impact score of 0.5
                imp["impact_score"] = 0.5
                save_meta_state(state)
                print(f"Feature: Set default impact score to 0.5 - {imp['name']}")
        elif imp["status"] == "failed":
            # Debugging: Check if the improvement has a valid notes field
            if not imp.get("notes"):
                print(f"Debug: Missing notes for failed improvement - {imp['name']}")
                # Feature: Add a default note
                imp["notes"] = "No notes provided"
                save_meta_state(state)
                print(f"Feature: Added default note - {imp['name']}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["propose", "start", "complete", "status", "auto", "debug"])
    parser.add_argument("--id", default=None)
    parser.add_argument("--success", type=bool, default=None)
    parser.add_argument("--impact", type=float, default=None)
    parser.add_argument("--notes", default="")
    args = parser.parse_args()
    
    if args.command == "propose":
        result = propose_improvement()
        print(json.dumps(result, indent=2))
    elif args.command == "start" and args.id:
        result = start_improvement(args.id)
        print(json.dumps(result, indent=2))
    elif args.command == "complete" and args.id:
        result = complete_improvement(args.id, args.success or True, args.impact or 0.5, args.notes)
        print(json.dumps(result, indent=2))
    elif args.command == "status":
        result = generate_improvement_summary()
        print(json.dumps(result, indent=2))
    elif args.command == "auto":
        result = auto_run_meta_experiment()
        print(json.dumps(result, indent=2))
    elif args.command == "debug":
        debug_feat()
        print(json.dumps({"status": "debug_complete"}, indent=2))
