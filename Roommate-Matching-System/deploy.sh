#!/bin/bash

# Mumbai Roommate Finder Deployment Script
# Author: Gayatri Kamdar

set -e

echo "🏠 Mumbai Roommate Finder - Deployment Script"
echo "=============================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Python is installed
check_python() {
    print_status "Checking Python installation..."
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 --version)
        print_status "Found: $PYTHON_VERSION"
    else
        print_error "Python 3 is not installed. Please install Python 3.8 or higher."
        exit 1
    fi
}

# Check if required files exist
check_files() {
    print_status "Checking required files..."
    
    required_files=(
        "mumbai_roommate_dataset.csv"
        "requirements.txt"
        "main.py"
        "app.py"
        "data_preprocessing.py"
        "model_training.py"
    )
    
    for file in "${required_files[@]}"; do
        if [[ -f "$file" ]]; then
            print_status "✓ $file found"
        else
            print_error "✗ $file not found"
            exit 1
        fi
    done
}

# Create virtual environment
setup_venv() {
    print_status "Setting up virtual environment..."
    
    if [[ ! -d "venv" ]]; then
        python3 -m venv venv
        print_status "Virtual environment created"
    else
        print_warning "Virtual environment already exists"
    fi
    
    # Activate virtual environment
    # shellcheck source=venv/bin/activate
    source venv/bin/activate
    print_status "Virtual environment activated"
}

# Install dependencies
install_dependencies() {
    print_status "Installing dependencies..."
    
    # Upgrade pip
    pip install --upgrade pip
    
    # Install requirements
    pip install -r requirements.txt
    
    print_status "Dependencies installed successfully"
}

# Run data preprocessing
run_preprocessing() {
    print_status "Running data preprocessing..."
    
    if python3 main.py --mode preprocess; then
        print_status "Data preprocessing completed successfully"
    else
        print_error "Data preprocessing failed"
        exit 1
    fi
}

# Train model
train_model() {
    print_status "Training machine learning model..."
    
    if python3 main.py --mode train; then
        print_status "Model training completed successfully"
    else
        print_error "Model training failed"
        exit 1
    fi
}

# Run tests
run_tests() {
    print_status "Running tests..."
    
    if [[ -d "tests" ]]; then
        python3 -m pytest tests/ -v
        print_status "Tests completed"
    else
        print_warning "No tests directory found, skipping tests"
    fi
}

# Start web application
start_web_app() {
    print_status "Starting web application..."
    
    echo "Web application will be available at:"
    echo "  Local:   http://localhost:5000"
    echo "  Network: http://$(hostname -I | awk '{print $1}'):5000"
    echo ""
    echo "Press Ctrl+C to stop the application"
    echo ""
    
    python3 main.py --mode web --host 0.0.0.0 --port 5000
}

# Docker deployment
deploy_docker() {
    print_status "Deploying with Docker..."
    
    if command -v docker &> /dev/null; then
        # Build Docker image
        docker build -t mumbai-roommate-finder .
        
        # Run Docker container
        docker run -d \
            --name mumbai-roommate-app \
            -p 5000:5000 \
            -v "$(pwd)/models":/app/models \
            -v "$(pwd)/processed_data":/app/processed_data \
            mumbai-roommate-finder
        
        print_status "Docker container started successfully"
        print_status "Application available at http://localhost:5000"
    else
        print_error "Docker is not installed. Please install Docker for containerized deployment."
        exit 1
    fi
}

# Main deployment function
main() {
    echo "Starting deployment process..."
    echo ""
    
    # Parse command line arguments
    DEPLOY_MODE="local"
    SKIP_TRAINING=false
    
    while [[ $# -gt 0 ]]; do
        case $1 in
            --docker)
                DEPLOY_MODE="docker"
                shift
                ;;
            --skip-training)
                SKIP_TRAINING=true
                shift
                ;;
            --help)
                echo "Usage: $0 [OPTIONS]"
                echo ""
                echo "Options:"
                echo "  --docker         Deploy using Docker"
                echo "  --skip-training  Skip model training (use existing model)"
                echo "  --help          Show this help message"
                echo ""
                exit 0
                ;;
            *)
                print_error "Unknown option: $1"
                echo "Use --help for usage information"
                exit 1
                ;;
        esac
    done
    
    # Run deployment steps
    check_python
    check_files
    
    if [[ "$DEPLOY_MODE" == "docker" ]]; then
        deploy_docker
    else
        setup_venv
        install_dependencies
        
        if [[ "$SKIP_TRAINING" == false ]]; then
            run_preprocessing
            train_model
        else
            print_warning "Skipping model training as requested"
        fi
        
        run_tests
        start_web_app
    fi
}

# Handle script interruption
trap 'echo -e "\n${YELLOW}Deployment interrupted by user${NC}"; exit 1' INT

# Run main function
main "$@"