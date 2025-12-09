#!/bin/bash

# Run the AI service - Complete application startup script
# This script sets up and runs both the FastAPI backend and Next.js frontend

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored messages
info() { echo -e "${BLUE}ℹ${NC} $1"; }
success() { echo -e "${GREEN}✓${NC} $1"; }
warning() { echo -e "${YELLOW}⚠${NC} $1"; }
error() { echo -e "${RED}✗${NC} $1"; }

# Get the script directory (project root)
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

info "Starting Company Vertical Slice Application..."
echo ""

# Check prerequisites
info "Checking prerequisites..."

# Check Python
if ! command -v python3 &> /dev/null; then
    error "Python 3 is not installed. Please install Python 3.11+"
    exit 1
fi
success "Python 3 found: $(python3 --version)"

# Check Poetry
if ! command -v poetry &> /dev/null; then
    warning "Poetry not found. Installing Poetry..."
    curl -sSL https://install.python-poetry.org | python3 -
    export PATH="$HOME/.local/bin:$PATH"
fi
success "Poetry found: $(poetry --version)"

# Check Node.js - try to find it in common Homebrew locations
NODE_PATHS=(
    "/opt/homebrew/opt/node@20/bin"
    "/usr/local/opt/node@20/bin"
    "/opt/homebrew/bin"
    "/usr/local/bin"
)

NODE_FOUND=false
for NODE_PATH in "${NODE_PATHS[@]}"; do
    if [ -f "$NODE_PATH/node" ]; then
        export PATH="$NODE_PATH:$PATH"
        NODE_FOUND=true
        break
    fi
done

if ! command -v node &> /dev/null; then
    error "Node.js is not installed or not in PATH."
    error "Please install Node.js 20+ or add it to your PATH:"
    error "  brew install node@20"
    error "  export PATH=\"/opt/homebrew/opt/node@20/bin:\$PATH\""
    exit 1
fi
success "Node.js found: $(node --version)"

# Check pnpm (or enable corepack)
if ! command -v pnpm &> /dev/null; then
    warning "pnpm not found. Enabling corepack..."
    corepack enable || {
        error "Failed to enable corepack. Please install pnpm manually"
        exit 1
    }
    # Refresh PATH after corepack enable
    export PATH="$PATH"
fi
success "pnpm found: $(pnpm --version)"

echo ""

# Setup API environment file
info "Setting up API environment..."
API_ENV_FILE="api/.env"
API_ENV_EXAMPLE="api/env.example"

if [ ! -f "$API_ENV_FILE" ]; then
    warning "api/.env not found. Creating from example..."
    if [ -f "$API_ENV_EXAMPLE" ]; then
        cp "$API_ENV_EXAMPLE" "$API_ENV_FILE"
        success "Created api/.env from example"
        warning "Please update api/.env with your API keys (GROQ_API_KEY, etc.)"
    else
        warning "env.example not found. Creating default .env..."
        cat > "$API_ENV_FILE" << EOF
# AI Provider Configuration
AI_PROVIDER=auto
AI_MODEL=gpt-4o-mini

# API Keys (set at least one)
AI_API_KEY=
GROQ_API_KEY=
HUGGINGFACE_API_KEY=

# Force mock mode
AI_MOCK_ENABLED=false

# Database
API_DATABASE_URL=sqlite:///./dev.db
EOF
        success "Created default api/.env"
    fi
else
    success "api/.env already exists"
fi

# Setup Web environment file
info "Setting up Web environment..."
WEB_ENV_FILE="web/.env.local"
if [ ! -f "$WEB_ENV_FILE" ]; then
    warning "web/.env.local not found. Creating..."
    cat > "$WEB_ENV_FILE" << EOF
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
EOF
    success "Created web/.env.local"
else
    success "web/.env.local already exists"
fi

echo ""

# Install API dependencies
info "Installing API dependencies..."
if [ ! -f "api/pyproject.toml" ]; then
    error "api/pyproject.toml not found. Are you in the project root?"
    exit 1
fi

cd api
if [ ! -d ".venv" ] && [ ! -f "poetry.lock" ]; then
    warning "API dependencies not installed. Installing now..."
    poetry install
else
    info "Checking API dependencies..."
    poetry install --no-interaction
fi
cd ..
success "API dependencies ready"

echo ""

# Install Web dependencies
info "Installing Web dependencies..."
if [ ! -f "web/package.json" ]; then
    error "web/package.json not found. Are you in the project root?"
    exit 1
fi

cd web
if [ ! -d "node_modules" ]; then
    warning "Web dependencies not installed. Installing now..."
    pnpm install
else
    info "Checking Web dependencies..."
    pnpm install
fi
cd ..
success "Web dependencies ready"

echo ""

# Function to check and free up port if needed
check_and_free_port() {
    local PORT=$1
    local SERVICE_NAME=$2
    
    info "Checking if port $PORT is available..."
    if lsof -i :$PORT > /dev/null 2>&1; then
        warning "Port $PORT is already in use. Attempting to free it..."
        
        # Find and kill processes using the port
        local PIDS=$(lsof -ti :$PORT 2>/dev/null)
        if [ ! -z "$PIDS" ]; then
            for PID in $PIDS; do
                info "Killing process $PID using port $PORT..."
                kill $PID 2>/dev/null || true
                sleep 1
                # Force kill if still running
                kill -9 $PID 2>/dev/null || true
            done
            sleep 1
        fi
        
        # Verify port is now free
        if lsof -i :$PORT > /dev/null 2>&1; then
            error "Port $PORT is still in use. Please free it manually:"
            error "  lsof -i :$PORT"
            error "  kill <PID>"
            exit 1
        else
            success "Port $PORT is now free"
        fi
    else
        success "Port $PORT is available"
    fi
}

# Function to cleanup background processes on exit
cleanup() {
    info "Shutting down services..."
    if [ ! -z "$API_PID" ]; then
        kill $API_PID 2>/dev/null || true
        info "Stopped API server (PID: $API_PID)"
    fi
    if [ ! -z "$WEB_PID" ]; then
        kill $WEB_PID 2>/dev/null || true
        info "Stopped Web server (PID: $WEB_PID)"
    fi
    exit 0
}

# Set up trap to cleanup on script exit
trap cleanup INT TERM EXIT

# Check and free ports
check_and_free_port 8000 "API"
check_and_free_port 3000 "Web"

echo ""

# Start API server
info "Starting API server on http://localhost:8000..."
cd api
poetry run uvicorn app.main:app --reload --port 8000 > /tmp/company-api.log 2>&1 &
API_PID=$!
cd ..
sleep 2

# Check if API started successfully
if ps -p $API_PID > /dev/null; then
    success "API server started (PID: $API_PID)"
    info "API logs: tail -f /tmp/company-api.log"
else
    error "Failed to start API server. Check logs: cat /tmp/company-api.log"
    exit 1
fi

echo ""

# Start Web server
info "Starting Web server on http://localhost:3000..."
cd web
pnpm dev --port 3000 > /tmp/company-web.log 2>&1 &
WEB_PID=$!
cd ..
sleep 3

# Check if Web started successfully
if ps -p $WEB_PID > /dev/null; then
    success "Web server started (PID: $WEB_PID)"
    info "Web logs: tail -f /tmp/company-web.log"
else
    error "Failed to start Web server. Check logs: cat /tmp/company-web.log"
    cleanup
    exit 1
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
success "Application is running!"
echo ""
echo "  Frontend:  ${GREEN}http://localhost:3000${NC}"
echo "  API:       ${GREEN}http://localhost:8000${NC}"
echo "  API Docs:  ${GREEN}http://localhost:8000/docs${NC}"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
info "Press Ctrl+C to stop all services"
echo ""

# Wait for user interrupt
wait
