#!/usr/bin/env python3
"""
Medical Prescription Recommendation System
Main entry point for the application.
"""

import os
import sys
from app import app

if __name__ == '__main__':
    # Ensure we're in the correct directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    # Ensure required directories exist
    os.makedirs('models', exist_ok=True)
    os.makedirs('data', exist_ok=True)
    
    print("=" * 60)
    print("Medical Prescription Recommendation System")
    print("=" * 60)
    print()
    print("Starting the application...")
    print("Visit http://localhost:5000 to access the web interface")
    print("Press Ctrl+C to stop the server")
    print()
    
    try:
        app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\nShutting down the server...")
        sys.exit(0)
    except Exception as e:
        print(f"Error starting server: {e}")
        sys.exit(1)




