"""
Flask web application for Medical Prescription Recommendation System.
Provides REST API and web interface for medication recommendations.
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
import pandas as pd
import os
from ml_engine import MedicalRecommendationEngine
from data_processor import DataProcessor
from auth import UserManager, User
from sms_service import SMSService

app = Flask(__name__)
app.secret_key = 'medical_prescription_secret_key_2024'

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'

# Initialize ML engine, user manager, and email service
ml_engine = MedicalRecommendationEngine()
data_processor = DataProcessor()
user_manager = UserManager()
sms_service = SMSService()

# Load prescriptions data
prescriptions_df = None

@login_manager.user_loader
def load_user(user_id):
    return user_manager.get_user_by_id(user_id)

def load_prescriptions():
    """Load prescriptions database."""
    global prescriptions_df
    if prescriptions_df is None:
        prescriptions_df = data_processor.get_prescriptions_data()
    return prescriptions_df

@app.route('/')
@login_required
def index():
    """Main page with patient input form."""
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page."""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = user_manager.authenticate_user(username, password)
        if user:
            login_user(user)
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    """Signup page."""
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'send_otp':
            # Send OTP
            phone_number = request.form.get('phone_number')
            username = request.form.get('username')
            
            if not phone_number or not username:
                flash('Phone number and username are required', 'error')
                return render_template('signup.html')
            
            # Check if username already exists
            existing_user = user_manager.get_user_by_username(username)
            if existing_user:
                flash('Username already exists', 'error')
                return render_template('signup.html')
            
            # Send OTP
            success, message = sms_service.send_otp_sms(phone_number, username)
            if success:
                session['pending_phone'] = phone_number
                session['pending_username'] = username
                session['pending_role'] = request.form.get('role', 'doctor')
                flash('OTP sent to your phone! Please check your messages.', 'success')
            else:
                flash(f'Failed to send OTP: {message}', 'error')
            
            return render_template('signup.html', show_otp_form=True)
        
        elif action == 'verify_otp':
            # Verify OTP and create account
            phone_number = session.get('pending_phone')
            username = session.get('pending_username')
            role = session.get('pending_role', 'doctor')
            otp = request.form.get('otp')
            password = request.form.get('password')
            confirm_password = request.form.get('confirm_password')
            
            if not phone_number or not username:
                flash('Session expired. Please start over.', 'error')
                return redirect(url_for('signup'))
            
            if not otp:
                flash('Please enter the OTP', 'error')
                return render_template('signup.html', show_otp_form=True)
            
            if not password or not confirm_password:
                flash('Password fields are required', 'error')
                return render_template('signup.html', show_otp_form=True)
            
            if password != confirm_password:
                flash('Passwords do not match', 'error')
                return render_template('signup.html', show_otp_form=True)
            
            if len(password) < 6:
                flash('Password must be at least 6 characters long', 'error')
                return render_template('signup.html', show_otp_form=True)
            
            # Verify OTP
            is_valid, message = sms_service.verify_otp(phone_number, otp)
            if not is_valid:
                flash(message, 'error')
                return render_template('signup.html', show_otp_form=True)
            
            # Create user (using phone as email for now)
            user, error = user_manager.create_user(username, phone_number, password, role)
            if user:
                # Clear session
                session.pop('pending_phone', None)
                session.pop('pending_username', None)
                session.pop('pending_role', None)
                
                login_user(user)
                flash(f'Account created and verified successfully! Welcome, {user.username}!', 'success')
                return redirect(url_for('index'))
            else:
                flash(error, 'error')
                return render_template('signup.html', show_otp_form=True)
    
    return render_template('signup.html')

@app.route('/logout')
@login_required
def logout():
    """Logout user."""
    logout_user()
    flash('You have been logged out', 'info')
    return redirect(url_for('login'))

@app.route('/admin')
def admin():
    """Admin page for model management."""
    return render_template('admin.html')

@app.route('/api/patients')
def get_patients():
    """Get list of available patients."""
    try:
        patients = ml_engine.get_available_patients()
        return jsonify({'patients': patients})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/medications')
def get_medications():
    """Get list of available medications."""
    try:
        medications = ml_engine.get_available_medications()
        return jsonify({'medications': medications})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/predict', methods=['POST'])
def predict():
    """Get medication recommendation for a patient."""
    try:
        data = request.get_json()
        patient_id = str(data.get('patient_id'))  # Convert to string
        medication_id = str(data.get('medication_id'))  # Convert to string
        days_since_first = int(data.get('days_since_first', 0))
        
        # Get prediction
        score = ml_engine.predict(patient_id, medication_id, days_since_first)
        
        # Get prescription details
        prescriptions = load_prescriptions()
        prescription_info = prescriptions[prescriptions['medication_id'] == str(medication_id)]
        
        result = {
            'patient_id': patient_id,
            'medication_id': medication_id,
            'score': round(score, 2),
            'prescription': prescription_info['prescriptions'].iloc[0] if not prescription_info.empty else 'No prescription details available',
            'symptom': prescription_info['Symptom Name'].iloc[0] if not prescription_info.empty else 'Unknown'
        }
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/recommendations', methods=['POST'])
def get_recommendations():
    """Get top medication recommendations for a patient."""
    try:
        data = request.get_json()
        patient_id = str(data.get('patient_id'))  # Convert to string
        top_k = int(data.get('top_k', 5))
        days_since_first = int(data.get('days_since_first', 0))
        symptoms = data.get('symptoms', [])  # Get selected symptoms
        
        # Get recommendations
        recommendations = ml_engine.get_recommendations(patient_id, top_k, days_since_first)
        
        # Add prescription details and filter by symptoms
        prescriptions = load_prescriptions()
        results = []
        
        for rec in recommendations:
            medication_id = rec['medication_id']
            prescription_info = prescriptions[prescriptions['medication_id'] == str(medication_id)]
            
            if not prescription_info.empty:
                medication_symptoms = prescription_info['Symptom Name'].iloc[0].lower()
                
                # Filter by selected symptoms if provided
                if symptoms:
                    # Improved symptom matching for combinations
                    medication_symptoms_lower = medication_symptoms.lower()
                    symptom_match = False
                    
                    # Split medication symptoms by comma for combination matching
                    medication_symptom_list = [s.strip() for s in medication_symptoms_lower.split(',')]
                    
                    # Check if any selected symptom matches any medication symptom
                    for selected_symptom in symptoms:
                        selected_symptom_lower = selected_symptom.lower().strip()
                        
                        # Handle synonyms and variations
                        symptom_variations = [selected_symptom_lower]
                        if selected_symptom_lower == "stomach pain":
                            symptom_variations.extend(["stomachache", "stomach ache", "stomach pain"])
                        elif selected_symptom_lower == "stomachache":
                            symptom_variations.extend(["stomach pain", "stomach ache"])
                        elif selected_symptom_lower == "stomach ache":
                            symptom_variations.extend(["stomachache", "stomach pain"])
                        
                        # Direct match
                        if any(var in medication_symptom_list for var in symptom_variations):
                            symptom_match = True
                            break
                        
                        # Partial match within combinations
                        for med_symptom in medication_symptom_list:
                            if any(var in med_symptom or med_symptom in var for var in symptom_variations):
                                symptom_match = True
                                break
                        
                        if symptom_match:
                            break
                    
                    if not symptom_match:
                        continue  # Skip this medication if it doesn't match selected symptoms
                
                result = {
                    'medication_id': medication_id,
                    'score': round(rec['score'], 2),
                    'prescription': prescription_info['prescriptions'].iloc[0],
                    'symptom': prescription_info['Symptom Name'].iloc[0]
                }
                results.append(result)
        
        # If no results after filtering, try partial matches or return general recommendations
        if not results and symptoms:
            print(f"No exact matches for symptoms: {symptoms}")
            # Try to find medications that treat any of the selected symptoms
            for rec in recommendations:
                medication_id = rec['medication_id']
                prescription_info = prescriptions[prescriptions['medication_id'] == str(medication_id)]
                
                if not prescription_info.empty:
                    medication_symptoms = prescription_info['Symptom Name'].iloc[0].lower()
                    # Check if medication treats any of the selected symptoms
                    has_partial_match = any(
                        any(selected_symptom.lower() in med_symptom for med_symptom in medication_symptoms.split(','))
                        for selected_symptom in symptoms
                    )
                    
                    if has_partial_match:
                        result = {
                            'medication_id': medication_id,
                            'score': round(rec['score'], 2),
                            'prescription': prescription_info['prescriptions'].iloc[0],
                            'symptom': prescription_info['Symptom Name'].iloc[0]
                        }
                        results.append(result)
                        if len(results) >= top_k:
                            break
        
        return jsonify({'recommendations': results[:top_k]})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/train', methods=['POST'])
def train_model():
    """Train the recommendation model."""
    try:
        mse, mae = ml_engine.train_model()
        return jsonify({
            'status': 'success',
            'mse': round(mse, 4),
            'mae': round(mae, 4),
            'message': 'Model trained successfully'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/model_status')
def model_status():
    """Get model training status."""
    try:
        is_trained = ml_engine.is_trained
        if not is_trained:
            # Try to load existing model
            is_trained = ml_engine.load_model()
        
        return jsonify({
            'is_trained': is_trained,
            'message': 'Model is ready' if is_trained else 'Model needs training'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    # Ensure models directory exists
    os.makedirs('models', exist_ok=True)
    
    # Try to load existing model
    try:
        ml_engine.load_model()
        print("Loaded existing model")
    except:
        print("No existing model found. Please train the model first.")
    
    print("Starting Medical Prescription Recommendation System...")
    print("Visit http://localhost:5000 to access the application")
    app.run(debug=True, host='0.0.0.0', port=5000)
