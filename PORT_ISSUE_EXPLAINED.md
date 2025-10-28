# Port Confusion Issue - Explained and Fixed

## What You Saw

```
============================================================
ACCENT TUTOR WEB APPLICATION
============================================================

⚠️  Port 5000 was in use, using port 5002 instead

✨ Server started at:
   http://localhost:5002

============================================================

🌐 Opened browser to http://localhost:5001

Flask says: Running on http://127.0.0.1:5001
```

The app said port 5002, but Flask reported 5001, and the browser opened to both!

## Root Causes

### 1. Flask's Debug Reloader
Flask's debug mode spawns a **subprocess** that restarts when code changes:
- Parent process: Detects port 5002
- Subprocess (reloader): Runs port detection again, finds 5001
- Both processes print messages → confusion!

### 2. Multiple Instances Running
You had old instances still running:
```bash
$ lsof -iTCP:5000-5005 -sTCP:LISTEN
python3.1 90443  Port 5001 (old instance)
python3.1 90548  Port 5001 (reloader)
```

### 3. Message Interleaving
The startup banner printed twice:
- Once from parent process (port 5002)
- Once from reloader subprocess (port 5001)

## The Fix

### Changed in `app.py:265-321`

**Before:**
```python
port = find_available_port()  # Runs in BOTH parent and child
print(f"Starting on {port}")  # Prints TWICE
open_browser(port)             # Opens TWICE
app.run(port=port)
```

**After:**
```python
is_reloader = os.environ.get('WERKZEUG_RUN_MAIN') == 'true'

if not is_reloader:
    # ONLY in parent process:
    port = find_available_port()
    os.environ['ACCENT_TUTOR_PORT'] = str(port)  # Save for child
    print(f"Starting on {port}")  # Prints ONCE
    open_browser(port)             # Opens ONCE
else:
    # Reloader child gets port from environment
    port = int(os.environ['ACCENT_TUTOR_PORT'])

app.run(port=port)  # Both use same port
```

## How the Fix Works

1. **Detect if Reloader**: Check `WERKZEUG_RUN_MAIN` environment variable
2. **Parent Process Only**:
   - Finds available port
   - Stores port in environment variable
   - Prints startup banner ONCE
   - Opens browser ONCE
3. **Child Process (Reloader)**:
   - Reads port from environment
   - Skips banner and browser opening
   - Uses same port as parent

## Stopping Old Instances

Created `stop_app.sh`:
```bash
#!/bin/bash
pkill -f "python.*app.py"

for port in 5000 5001 5002 5003 5004 5005; do
    pid=$(lsof -ti:$port 2>/dev/null)
    if [ ! -z "$pid" ]; then
        kill $pid
    fi
done
```

Usage:
```bash
./stop_app.sh
python app.py  # Clean start!
```

## Testing the Fix

### Before Fix:
```bash
$ python app.py

============================================================
ACCENT TUTOR WEB APPLICATION
============================================================

⚠️  Port 5000 was in use, using port 5002 instead

✨ Server started at:
   http://localhost:5002

============================================================

🌐 Opened browser to http://localhost:5001  # WRONG PORT!

 * Running on http://127.0.0.1:5001        # DIFFERENT PORT!

🌐 Opened browser to http://localhost:5002  # OPENED TWICE!
```

### After Fix:
```bash
$ ./stop_app.sh  # Clean slate
$ python app.py

============================================================
ACCENT TUTOR WEB APPLICATION
============================================================

⚠️  Port 5000 was in use, using port 5001 instead

✨ Starting server on port 5001...
   Open: http://localhost:5001

📝 Press Ctrl+C to stop the server
============================================================

🌐 Opened browser to http://localhost:5001  # CORRECT!

 * Running on http://127.0.0.1:5001        # MATCHES!
```

## Why This Matters

### User Experience Impact

**Before:**
- ❌ Confusing messages
- ❌ Wrong port in browser
- ❌ Duplicate browser tabs
- ❌ Unclear which instance is running

**After:**
- ✅ Clear, single startup message
- ✅ Correct port displayed
- ✅ Browser opens once to correct port
- ✅ Port number matches Flask output

## Technical Details

### Flask Reloader Process Tree
```
python app.py (PID 1000)
  ├─ Detects port 5001
  ├─ Prints banner
  ├─ Opens browser
  └─ Spawns reloader child (PID 1001)
      ├─ Re-runs app.py
      ├─ Should NOT detect port again
      ├─ Should NOT print banner
      ├─ Should NOT open browser
      └─ Just runs Flask server
```

### Environment Variable Communication
```python
# Parent Process
os.environ['ACCENT_TUTOR_PORT'] = '5001'

# Child Process (after restart)
port = os.environ['ACCENT_TUTOR_PORT']  # Gets '5001'
```

### Reloader Detection
```python
is_reloader = os.environ.get('WERKZEUG_RUN_MAIN') == 'true'
```

When Flask restarts with the reloader, it sets `WERKZEUG_RUN_MAIN=true` so the child process knows it's a reloader.

## Alternative Solutions Considered

### 1. Disable Reloader (Rejected)
```python
app.run(debug=True, use_reloader=False)  # No auto-restart
```
**Why not:** Loses auto-reload during development

### 2. Use Production Server (Overkill)
```python
from waitress import serve
serve(app, host='0.0.0.0', port=port)
```
**Why not:** Adds dependency, loses debug features

### 3. Manual Port Specification (User burden)
```python
python app.py --port 5001
```
**Why not:** Defeats purpose of auto-detection

### 4. Current Solution (Best) ✅
- Detect reloader process
- Share port via environment
- Print banner only once
- Open browser only once

## Files Changed

1. `app.py` - Fixed port handling and reloader detection
2. `stop_app.sh` - Helper to kill old instances
3. `README.md` - Added troubleshooting section
4. `PORT_ISSUE_EXPLAINED.md` - This detailed explanation

## Lessons Learned

1. **Flask's reloader complicates startup logic** - Need to detect parent vs child
2. **Environment variables are the way to share state** between parent and child
3. **Always check for existing instances** before starting new ones
4. **User-facing messages should be consistent** with actual behavior
5. **Port detection race conditions** can occur between check and bind

## Summary

The port confusion was caused by Flask's debug reloader running the startup code twice (parent + child process). The fix ensures port detection and browser opening only happen once in the parent process, with the port shared to the child via environment variable.

**Bottom line:** The app now displays the correct port and opens the browser to that same port, exactly once.
