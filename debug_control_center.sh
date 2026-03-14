#!/bin/bash
# Control Center Debugger - Tests all features

echo "🔬 Control Center Debug Run"
echo "=========================="

# Test AutoResearch API
response=$(curl -s https://lora.zo.space/api/autoresearch)
if echo "$response" | grep -q "best_val_bpb"; then
    echo "✅ AutoResearch API: Working"
else
    echo "❌ AutoResearch API: Failed"
fi

# Test Memory API  
response=$(curl -s https://lora.zo.space/api/memory)
if echo "$response" | grep -q "memories"; then
    echo "✅ Memory API: Working"
else
    echo "❌ Memory API: Failed"
fi

# Test Dashboard API
response=$(curl -s https://lora.zo.space/api/data)
if echo "$response" | grep -q "agents"; then
    echo "✅ Dashboard API: Working"
else
    echo "❌ Dashboard API: Failed"
fi

echo "=========================="
echo "Debug complete: $(date)"