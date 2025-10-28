#!/bin/bash
# Helper script to stop any running Accent Tutor instances

echo "Stopping Accent Tutor instances..."

# Find and kill processes running app.py
pkill -f "python.*app.py" && echo "✅ Stopped app.py processes" || echo "ℹ️  No app.py processes found"

# Check specific ports and kill if needed
for port in 5000 5001 5002 5003 5004 5005; do
    pid=$(lsof -ti:$port 2>/dev/null)
    if [ ! -z "$pid" ]; then
        ps -p $pid -o comm= | grep -q python && {
            echo "Stopping process on port $port (PID: $pid)"
            kill $pid 2>/dev/null && echo "  ✅ Port $port freed"
        }
    fi
done

echo ""
echo "Done! You can now run: python app.py"
