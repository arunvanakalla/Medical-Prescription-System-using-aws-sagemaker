"""
Data processing utilities for the medical prescription recommendation system.
Replaces AWS S3 and SageMaker data handling with local processing.
"""

import pandas as pd
import numpy as np
from scipy.sparse import csr_matrix
import pickle
import os

class DataProcessor:
    def __init__(self, data_dir='data'):
        self.data_dir = data_dir
        self.patient_data_path = os.path.join(data_dir, 'specific_synthetic_patient_data.csv')
        self.prescriptions_path = os.path.join(data_dir, 'prescriptions.csv')
        
        # Data storage
        self.df = None
        self.patient_index = None
        self.medication_index = None
        self.train_df = None
        self.test_df = None
        
    def load_data(self):
        """Load and preprocess the patient data."""
        print("Loading patient data...")
        self.df = pd.read_csv(self.patient_data_path, on_bad_lines='skip', header=None)
        self.df.columns = ['patient_id', 'medication_id', 'symptom_id', 'rating', 'timestamp']
        
        # Filter data to include only patients and medications with sufficient records
        patients = self.df['patient_id'].value_counts()
        medications = self.df['medication_id'].value_counts()
        
        # Filter for patients with at least 5 records and medications with at least 10 prescriptions
        patients = patients[patients >= 5]
        medications = medications[medications >= 10]
        
        # Reduce dataframe based on filtered patients and medications
        self.df = self.df[self.df['patient_id'].isin(patients.index) & 
                         self.df['medication_id'].isin(medications.index)]
        
        print(f"Filtered data: {len(self.df)} records")
        return self.df
    
    def create_indices(self):
        """Create patient and medication indices."""
        if self.df is None:
            self.load_data()
            
        patients = self.df['patient_id'].value_counts()
        medications = self.df['medication_id'].value_counts()
        
        # Assign unique integer indices to patients and medications
        self.patient_index = pd.DataFrame({
            'patient_id': patients.index, 
            'patient': np.arange(patients.shape[0])
        })
        self.medication_index = pd.DataFrame({
            'medication_id': medications.index, 
            'medication': np.arange(medications.shape[0])
        })
        
        # Merge indices back into the dataframe
        self.df = self.df.merge(self.patient_index).merge(self.medication_index)
        
        print(f"Created indices: {len(self.patient_index)} patients, {len(self.medication_index)} medications")
        return self.patient_index, self.medication_index
    
    def add_temporal_features(self):
        """Add temporal features to the data."""
        if self.df is None:
            self.load_data()
            self.create_indices()
            
        # Convert timestamp to datetime and calculate days since first prescription
        self.df['timestamp'] = pd.to_datetime(self.df['timestamp'])
        patient_first_date = self.df.groupby('patient_id')['timestamp'].min().reset_index()
        patient_first_date.columns = ['patient_id', 'first_date']
        self.df = self.df.merge(patient_first_date)
        self.df['days_since_first'] = (self.df['timestamp'] - self.df['first_date']).dt.days
        
        print("Added temporal features")
        return self.df
    
    def split_data(self, test_size=0.2, random_state=42):
        """Split data into train and test sets."""
        from sklearn.model_selection import train_test_split
        
        if self.df is None:
            self.load_data()
            self.create_indices()
            self.add_temporal_features()
            
        self.train_df, self.test_df = train_test_split(
            self.df, test_size=test_size, random_state=random_state
        )
        
        print(f"Data split: {len(self.train_df)} train, {len(self.test_df)} test")
        return self.train_df, self.test_df
    
    def to_csr_matrix(self, df):
        """Convert dataframe to CSR matrix for ML training."""
        if self.patient_index is None or self.medication_index is None:
            raise ValueError("Indices not created. Call create_indices() first.")
            
        num_patients = len(self.patient_index)
        num_medications = len(self.medication_index)
        feature_dim = num_patients + num_medications + 1
        
        data = np.concatenate([
            np.ones(df.shape[0]), 
            np.ones(df.shape[0]), 
            df['days_since_first'].values
        ])
        row = np.concatenate([np.arange(df.shape[0])] * 3)
        col = np.concatenate([
            df['patient'].values, 
            df['medication'].values + num_patients, 
            [feature_dim - 1] * df.shape[0]
        ])
        
        return csr_matrix((data, (row, col)), shape=(df.shape[0], feature_dim), dtype=np.float32)
    
    def get_prescriptions_data(self):
        """Load prescriptions database."""
        prescriptions_df = pd.read_csv(self.prescriptions_path, encoding='ISO-8859-1')
        prescriptions_df['medication_id'] = prescriptions_df['medication_id'].astype(str).str.strip()
        return prescriptions_df
    
    def save_indices(self, models_dir='models'):
        """Save patient and medication indices for later use."""
        os.makedirs(models_dir, exist_ok=True)
        
        with open(os.path.join(models_dir, 'patient_index.pkl'), 'wb') as f:
            pickle.dump(self.patient_index, f)
            
        with open(os.path.join(models_dir, 'medication_index.pkl'), 'wb') as f:
            pickle.dump(self.medication_index, f)
            
        print("Indices saved to models directory")
    
    def load_indices(self, models_dir='models'):
        """Load patient and medication indices."""
        with open(os.path.join(models_dir, 'patient_index.pkl'), 'rb') as f:
            self.patient_index = pickle.load(f)
            
        with open(os.path.join(models_dir, 'medication_index.pkl'), 'rb') as f:
            self.medication_index = pickle.load(f)
            
        print("Indices loaded from models directory")
        return self.patient_index, self.medication_index
