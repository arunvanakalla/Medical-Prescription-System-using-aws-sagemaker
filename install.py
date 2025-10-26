#!/usr/bin/env python3
"""
Installation script for Medical Prescription Recommendation System
"""

import subprocess
import sys
import os

def install_requirements():
    """Install required packages."""
    print("Installing required packages...")
    
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
        print("✓ All packages installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install packages: {e}")
        return False

def check_python_version():
    """Check if Python version is compatible."""
    print(f"Python version: {sys.version}")
    
    if sys.version_info < (3, 7):
        print("✗ Python 3.7 or higher is required")
        return False
    
    print("✓ Python version is compatible")
    return True

def create_directories():
    """Create necessary directories."""
    print("Creating directories...")
    
    directories = ['models', 'data', 'static/css', 'static/js', 'static/images', 'templates']
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✓ Created directory: {directory}")
    
    return True

def main():
    """Main installation process."""
    print("Medical Prescription Recommendation System - Installation")
    print("=" * 60)
    
    # Check Python version
    if not check_python_version():
        return False
    
    # Create directories
    if not create_directories():
        return False
    
    # Install requirements
    if not install_requirements():
        return False
    
    print("\n" + "=" * 60)
    print("✓ Installation completed successfully!")
    print("\nNext steps:")
    print("1. Run the application: python run.py")
    print("2. Open http://localhost:5000 in your browser")
    print("3. Go to Admin page to train the model")
    print("4. Start getting recommendations!")
    
    return True

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)




