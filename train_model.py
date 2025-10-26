#!/usr/bin/env python3
"""
Training script for the Medical Prescription Recommendation System
"""

import os
import sys
from ml_engine import MedicalRecommendationEngine

def main():
    print("Medical Prescription Recommendation System - Model Training")
    print("=" * 60)
    
    # Initialize the ML engine
    print("Initializing ML engine...")
    ml_engine = MedicalRecommendationEngine()
    
    # Train the model
    print("Starting model training...")
    print("This may take a few minutes...")
    
    try:
        mse, mae = ml_engine.train_model()
        
        print("\n" + "=" * 60)
        print("+ Model training completed successfully!")
        print(f"Test MSE: {mse:.4f}")
        print(f"Test MAE: {mae:.4f}")
        print("\nThe model is now ready for predictions!")
        print("You can now run the web application: python run.py")
        
        return True
        
    except Exception as e:
        print(f"\n- Training failed: {e}")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
