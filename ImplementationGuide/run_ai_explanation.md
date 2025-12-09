# How `run_ai.sh` Runs Both Servers Simultaneously

## The Magic: Background Processes (`&`)

### Normal Command (Foreground)
```bash
# This BLOCKS - script waits until server stops
poetry run uvicorn app.main:app --reload --port 8000
```

### Background Command (`&` at the end)
```bash
# This runs in BACKGROUND - script continues immediately
poetry run uvicorn app.main:app --reload --port 8000 &
```

## Complete Flow

```
Terminal
│
├─> Start API server (background)
│   └─> poetry run uvicorn ... &          [Runs on port 8000]
│       └─> API_PID=$!                    [Save process ID]
│
├─> Continue script (doesn't wait!)
│
├─> Start Web server (background)
│   └─> pnpm dev --port 3000 &            [Runs on port 3000]
│       └─> WEB_PID=$!                    [Save process ID]
│
├─> Continue script (doesn't wait!)
│
├─> wait                                   [Keep script alive]
│   └─> Script waits here until Ctrl+C
│
└─> Both servers running simultaneously!
    ├─> API:  http://localhost:8000
    └─> Web:  http://localhost:3000
```

## Key Concepts

### 1. Background Execution (`&`)
```bash
command &          # Runs in background
```

### 2. Process ID Capture (`$!`)
```bash
command &          # Start background process
PID=$!             # Save its process ID
```

### 3. Output Redirection
```bash
command > logfile 2>&1 &    # Send all output to logfile, run in background
```

### 4. Keeping Script Alive (`wait`)
```bash
wait               # Wait for all background processes
```

## Example: Running Multiple Commands

```bash
#!/bin/bash

# Start 3 servers simultaneously
python server1.py > log1.txt 2>&1 &
PID1=$!

python server2.py > log2.txt 2>&1 &
PID2=$!

python server3.py > log3.txt 2>&1 &
PID3=$!

echo "All servers started!"
echo "Server 1 PID: $PID1"
echo "Server 2 PID: $PID2"
echo "Server 3 PID: $PID3"

# Keep script running
wait
```

## Real Example from `run_ai.sh`

```bash
# Start API (background)
cd api
poetry run uvicorn app.main:app --reload --port 8000 > /tmp/company-api.log 2>&1 &
API_PID=$!                    # Save PID
cd ..
sleep 2                       # Wait 2 seconds for startup

# Start Web (background)  
cd web
pnpm dev --port 3000 > /tmp/company-web.log 2>&1 &
WEB_PID=$!                    # Save PID
cd ..
sleep 3                       # Wait 3 seconds for startup

# Keep script alive
wait                          # Wait until Ctrl+C
```

## Cleanup on Exit

When you press Ctrl+C, the script's cleanup function kills both processes:

```bash
cleanup() {
    kill $API_PID             # Stop API server
    kill $WEB_PID             # Stop Web server
}
trap cleanup INT TERM EXIT    # Run cleanup on Ctrl+C
```

## Summary

- **`&`** = Run in background (don't block)
- **`$!`** = Get last background process ID
- **`> file 2>&1`** = Redirect all output to file
- **`wait`** = Keep script alive until interrupted
- **`trap`** = Run cleanup function on exit

This allows one terminal to manage multiple running servers!

