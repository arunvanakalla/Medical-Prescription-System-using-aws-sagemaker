"""
Machine Learning engine for medical prescription recommendations.
Replaces AWS SageMaker with local scikit-learn implementation.
"""

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from sklearn.decomposition import TruncatedSVD
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, mean_absolute_error
import pickle
import os
from data_processor import DataProcessor

class MedicalRecommendationEngine:
    def __init__(self, models_dir='models'):
        self.models_dir = models_dir
        self.data_processor = DataProcessor()
        self.model = None
        self.patient_index = None
        self.medication_index = None
        self.feature_dim = None
        self.is_trained = False
        
    def train_model(self):
        """Train the recommendation model using matrix factorization."""
        print("Starting model training...")
        
        # Load and process data
        self.data_processor.load_data()
        self.data_processor.create_indices()
        self.data_processor.add_temporal_features()
        train_df, test_df = self.data_processor.split_data()
        
        # Store indices
        self.patient_index = self.data_processor.patient_index
        self.medication_index = self.data_processor.medication_index
        self.feature_dim = len(self.patient_index) + len(self.medication_index) + 1
        
        # Create sparse matrices
        train_csr = self.data_processor.to_csr_matrix(train_df)
        test_csr = self.data_processor.to_csr_matrix(test_df)
        
        # Use TruncatedSVD for matrix factorization (similar to Factorization Machines)
        print("Training matrix factorization model...")
        n_components = min(256, min(train_csr.shape) - 1)  # Similar to SageMaker's num_factors
        
        # Decompose the interaction matrix
        svd = TruncatedSVD(n_components=n_components, random_state=42)
        train_reduced = svd.fit_transform(train_csr)
        
        # Train a linear regression on the reduced features
        self.model = LinearRegression()
        self.model.fit(train_reduced, train_df['rating'].values)
        
        # Evaluate on test set
        test_reduced = svd.transform(test_csr)
        predictions = self.model.predict(test_reduced)
        
        mse = mean_squared_error(test_df['rating'].values, predictions)
        mae = mean_absolute_error(test_df['rating'].values, predictions)
        
        print(f"Training completed!")
        print(f"Test MSE: {mse:.4f}")
        print(f"Test MAE: {mae:.4f}")
        
        # Store the SVD model and our regression model
        self.svd_model = svd
        self.is_trained = True
        
        # Save the model
        self.save_model()
        
        return mse, mae
    
    def predict(self, patient_id, medication_id, days_since_first=0):
        """Predict medication effectiveness for a patient."""
        if not self.is_trained:
            self.load_model()
            
        if not self.is_trained:
            raise ValueError("Model not trained. Call train_model() first.")
        
        # Get patient and medication indices
        patient_idx = self.patient_index[self.patient_index['patient_id'] == patient_id]['patient'].values
        medication_idx = self.medication_index[self.medication_index['medication_id'] == medication_id]['medication'].values
        
        if len(patient_idx) == 0:
            raise ValueError(f"Patient ID {patient_id} not found in training data")
        if len(medication_idx) == 0:
            raise ValueError(f"Medication ID {medication_id} not found in training data")
        
        # Create feature vector
        feature_vector = np.zeros(self.feature_dim)
        feature_vector[patient_idx[0]] = 1
        feature_vector[medication_idx[0] + len(self.patient_index)] = 1
        feature_vector[-1] = days_since_first
        
        # Convert to sparse matrix
        feature_csr = csr_matrix(feature_vector.reshape(1, -1))
        
        # Transform using SVD
        feature_reduced = self.svd_model.transform(feature_csr)
        
        # Predict
        prediction = self.model.predict(feature_reduced)[0]
        
        # Ensure prediction is within valid range
        prediction = max(1.0, min(5.0, prediction))
        
        return prediction
    
    def get_recommendations(self, patient_id, top_k=5, days_since_first=0):
        """Get top medication recommendations for a patient."""
        if not self.is_trained:
            self.load_model()
            
        if not self.is_trained:
            raise ValueError("Model not trained. Call train_model() first.")
        
        recommendations = []
        
        for _, med_row in self.medication_index.iterrows():
            medication_id = med_row['medication_id']
            try:
                score = self.predict(patient_id, medication_id, days_since_first)
                recommendations.append({
                    'medication_id': medication_id,
                    'score': score,
                    'medication_index': med_row['medication']
                })
            except ValueError:
                continue
        
        # Sort by score and return top k
        recommendations.sort(key=lambda x: x['score'], reverse=True)
        return recommendations[:top_k]
    
    def save_model(self):
        """Save the trained model to disk."""
        os.makedirs(self.models_dir, exist_ok=True)
        
        model_data = {
            'model': self.model,
            'svd_model': self.svd_model,
            'patient_index': self.patient_index,
            'medication_index': self.medication_index,
            'feature_dim': self.feature_dim,
            'is_trained': self.is_trained
        }
        
        with open(os.path.join(self.models_dir, 'medical_recommendation_model.pkl'), 'wb') as f:
            pickle.dump(model_data, f)
            
        print("Model saved successfully")
    
    def load_model(self):
        """Load the trained model from disk."""
        model_path = os.path.join(self.models_dir, 'medical_recommendation_model.pkl')
        
        if not os.path.exists(model_path):
            print("No trained model found. Please train the model first.")
            return False
        
        with open(model_path, 'rb') as f:
            model_data = pickle.load(f)
        
        self.model = model_data['model']
        self.svd_model = model_data['svd_model']
        self.patient_index = model_data['patient_index']
        self.medication_index = model_data['medication_index']
        self.feature_dim = model_data['feature_dim']
        self.is_trained = model_data['is_trained']
        
        print("Model loaded successfully")
        return True
    
    def get_available_patients(self):
        """Get list of available patient IDs."""
        if self.patient_index is None:
            self.load_model()
        return self.patient_index['patient_id'].tolist()
    
    def get_available_medications(self):
        """Get list of available medication IDs."""
        if self.medication_index is None:
            self.load_model()
        return self.medication_index['medication_id'].tolist()




