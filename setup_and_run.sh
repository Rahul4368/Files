#!/bin/bash

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  Sports Tracking Pipeline Setup${NC}"
echo -e "${BLUE}========================================${NC}\n"

# Check Python installation
echo -e "${YELLOW}[1/5]${NC} Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}✗ Python3 not found. Please install Python 3.8+${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo -e "${GREEN}✓ Python ${PYTHON_VERSION} found${NC}\n"

# Create virtual environment
echo -e "${YELLOW}[2/5]${NC} Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${GREEN}✓ Virtual environment already exists${NC}"
fi

# Activate virtual environment
echo -e "\n${YELLOW}[3/5]${NC} Activating virtual environment..."
source venv/bin/activate
echo -e "${GREEN}✓ Virtual environment activated${NC}"

# Install dependencies
echo -e "\n${YELLOW}[4/5]${NC} Installing dependencies..."
pip install --upgrade pip setuptools wheel > /dev/null 2>&1
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Dependencies installed successfully${NC}"
else
    echo -e "${RED}✗ Failed to install dependencies${NC}"
    exit 1
fi

# Create necessary directories
echo -e "\n${YELLOW}[5/5]${NC} Creating project directories..."
mkdir -p sample_videos
mkdir -p outputs
mkdir -p logs
echo -e "${GREEN}✓ Directories created${NC}"

echo -e "\n${BLUE}========================================${NC}"
echo -e "${GREEN}✓ Setup Complete!${NC}"
echo -e "${BLUE}========================================${NC}\n"

echo -e "${YELLOW}Next steps:${NC}\n"

echo -e "1. ${BLUE}Place your sports video in${NC} ${YELLOW}sample_videos/input.mp4${NC}"
echo -e "   Or update config.py with your video path\n"

echo -e "2. ${BLUE}Option A - Run CLI:${NC}"
echo -e "   ${YELLOW}python3 main.py --input sample_videos/input.mp4 --output outputs/tracked.mp4${NC}\n"

echo -e "3. ${BLUE}Option B - Run Web Dashboard (Recommended):${NC}"
echo -e "   ${YELLOW}streamlit run app.py${NC}\n"

echo -e "4. ${BLUE}View results:${NC}"
echo -e "   ${YELLOW}outputs/tracked_output.mp4${NC} (video with tracking)\n"

echo -e "${BLUE}========================================${NC}"
echo -e "For more options, run:"
echo -e "${YELLOW}python3 main.py --help${NC}"
echo -e "${BLUE}========================================${NC}\n"
