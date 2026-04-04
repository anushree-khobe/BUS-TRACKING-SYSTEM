#!/bin/bash

# ═══════════════════════════════════════════════════════════════════════════════
# SVPCET BusTrack — Quick Start for macOS/Linux
# Run with: bash run_project.sh or chmod +x run_project.sh && ./run_project.sh
# ═══════════════════════════════════════════════════════════════════════════════

clear

cat << "EOF"

╔═══════════════════════════════════════════════════════════════════════════╗
║                   🚌 SVPCET BusTrack - Complete Project                   ║
║   St. Vincent Pallotti College of Engineering & Technology, Nagpur        ║
╚═══════════════════════════════════════════════════════════════════════════╝

EOF

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "✗ Python 3 is not installed"
    echo "Install Python from: https://www.python.org/downloads/"
    exit 1
fi

echo "[1/4] Python 3 found ✓"
echo ""

# Check if MongoDB is running
if ! command -v mongosh &> /dev/null; then
    echo "⚠  Warning: MongoDB CLI tool not found (optional)"
    echo ""
fi

echo "[2/4] Preparing to start servers..."
echo ""

# Navigate to project directory
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
echo "📁 Project Directory: $PROJECT_DIR"
echo ""

# Function to start backend
start_backend() {
    echo "📡 Starting Backend API Server (FastAPI)..."
    echo "   Port: 8000"
    echo "   URL: http://localhost:8000"
    echo ""
    
    cd "$PROJECT_DIR/backend"
    
    # Activate virtual environment if it exists
    if [ -f "venv/bin/activate" ]; then
        source venv/bin/activate
    fi
    
    # Start uvicorn
    python3 -m uvicorn main:app --reload --port 8000
}

# Function to start frontend
start_frontend() {
    echo "🌐 Starting Frontend Server..."
    echo "   Port: 5000"
    echo "   URL: http://localhost:5000"
    echo ""
    
    cd "$PROJECT_DIR/frontend"
    python3 -m http.server 5000
}

# Start servers in background
start_backend &
BACKEND_PID=$!

sleep 3

start_frontend &
FRONTEND_PID=$!

sleep 2

# Open in browser
echo ""
echo "🌍 Opening application in default browser..."
echo ""

if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    open http://localhost:5000
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux
    xdg-open http://localhost:5000 &
fi

# Show startup info
clear

cat << "EOF"

╔═══════════════════════════════════════════════════════════════════════════╗
║                        🚀 PROJECT IS RUNNING 🚀                           ║
╠═══════════════════════════════════════════════════════════════════════════╣
║                                                                           ║
║  🌐 Frontend (Web Interface)                                              ║
║     → http://localhost:5000                                              ║
║                                                                           ║
║  🔌 Backend API (FastAPI)                                                 ║
║     → http://localhost:8000                                              ║
║     → API Docs: http://localhost:8000/api/docs                           ║
║     → ReDoc: http://localhost:8000/api/redoc                             ║
║                                                                           ║
║  📊 Default Credentials:                                                  ║
║                                                                           ║
║     STUDENT:  21BCE0001  /  student123                                    ║
║     DRIVER:   DRV-101    /  driver123                                     ║
║     ADMIN:    admin@svpcet.ac.in  /  admin123                             ║
║                                                                           ║
║  ⚙️  Configuration:                                                        ║
║     • Backend Port: 8000                                                  ║
║     • Frontend Port: 5000                                                 ║
║     • MongoDB: mongodb://localhost:27017                                  ║
║     • Database: svpcet_bustrack                                           ║
║                                                                           ║
║  💡 Important Notes:                                                      ║
║     1. Backend will show logs in this terminal                            ║
║     2. Frontend server is running in background                           ║
║     3. Application is opening in your default browser                     ║
║     4. Press Ctrl+C to stop all servers                                   ║
║     5. Ensure MongoDB is running on your system                           ║
║                                                                           ║
║  🆘 Troubleshooting:                                                       ║
║     • If frontend doesn't load, visit: http://localhost:5000             ║
║     • If you see "Connection refused", MongoDB might not be running       ║
║     • Check SETUP_GUIDE.md for detailed troubleshooting                   ║
║                                                                           ║
╚═══════════════════════════════════════════════════════════════════════════╝

Backend Output:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

EOF

# Wait for backend process
wait $BACKEND_PID

# Cleanup on exit
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null" EXIT
