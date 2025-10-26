# Medical Prescription Recommendation System
## AI-Driven Healthcare Solution with AWS Integration

### Project Overview

This project implements a comprehensive **Medical Prescription Recommendation System** that uses machine learning and artificial intelligence to provide personalized medication recommendations based on patient symptoms, medical history, and collaborative filtering algorithms.

The system consists of two integrated components:
1. **Web-based UI Application** - Full-stack web interface for healthcare professionals
2. **AWS Cloud Infrastructure** - Scalable cloud-based ML pipeline for enterprise deployment

---

## 🏗️ System Architecture

### Web UI Component (Current Implementation)

**Technology Stack:**
- **Backend**: Python 3.7+, Flask 2.3.3
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Machine Learning**: scikit-learn 1.3.0, NumPy, Pandas, SciPy
- **Database**: CSV files for data storage, JSON for user management
- **Authentication**: Flask-Login, bcrypt
- **Communication**: SMS-based OTP verification

**Key Features:**
- User authentication with OTP verification
- Real-time medication recommendations
- Admin panel for model management
- RESTful API for external integrations
- Responsive web interface
- Patient-medication interaction tracking

### AWS Cloud Component (Theoretical Architecture)

**AWS Services Used:**
- **Amazon SageMaker** - ML model training and deployment
- **Amazon S3** - Data storage and model artifacts
- **IAM Roles** - Secure access management
- **SageMaker Endpoints** - Real-time inference

**AWS Integration Benefits:**
- Scalable distributed training for large datasets
- Managed infrastructure eliminates server management
- Automatic model versioning and A/B testing
- Production-ready ML pipeline
- Cost-effective pay-as-you-go pricing
- HIPAA compliance capabilities

---

## 📊 Machine Learning Pipeline

### Algorithm: Collaborative Filtering with Factorization Machines

**Local Implementation (Web UI):**
- **Algorithm**: TruncatedSVD (Singular Value Decomposition)
- **Method**: Matrix Factorization
- **Features**: Patient ID, Medication ID, Temporal features
- **Training**: 80/20 train-test split
- **Storage**: Local pickle files

**AWS Implementation (Cloud):**
- **Algorithm**: Factorization Machines via SageMaker
- **Format**: Sparse tensor representation with Protobuf
- **Training**: Distributed on GPU instances
- **Deployment**: Real-time inference endpoints
- **Storage**: S3 buckets for datasets and models

### Model Architecture

```
Input Data → Feature Engineering → ML Training → Model Deployment → Inference
     ↓              ↓                  ↓               ↓                ↓
Patient Data → Sparse Matrix → Factorization → Endpoint → Recommendations
```

**Data Processing:**
- Patient filtering: ≥5 records per patient
- Medication filtering: ≥10 prescriptions per medication
- Temporal features: Days since first prescription
- Sparse matrix representation for memory efficiency

**Performance Metrics:**
- Mean Squared Error (MSE)
- Mean Absolute Error (MAE)
- Prediction range: 1-5 effectiveness rating

---

## 🔄 Data Flow

### Web Application Flow
1. User logs in with authentication
2. Selects patient and symptoms
3. Frontend sends API request to Flask backend
4. Backend loads trained model and makes predictions
5. Recommendations filtered by symptoms
6. Results displayed with prescription details

### AWS Cloud Flow (Theoretical)
1. Data uploaded to S3 buckets
2. SageMaker training job initiated
3. Model trained using Factorization Machines
4. Trained model stored in S3
5. Endpoint deployed for real-time inference
6. Web application queries SageMaker endpoint
7. Results returned and displayed

---

## 🚀 Deployment Architecture

### Current (Web UI)
```
User Browser → Flask Application (Local)
                  ↓
         ML Engine (scikit-learn)
                  ↓
         Local Model Storage
```

### Future (AWS Integration)
```
User Browser → Flask Application
                  ↓
         AWS SageMaker Endpoint
                  ↓
         S3 Data Storage
```

---

## 📁 Project Structure

```
medical-prescription-ui/
├── app.py                    # Main Flask application
├── ml_engine.py              # ML engine (local/could use AWS)
├── data_processor.py         # Data processing utilities
├── auth.py                   # User authentication
├── sms_service.py            # SMS OTP service
├── run.py                    # Application entry point
├── install.py                # Installation script
├── train_model.py            # Model training script
├── requirements.txt          # Python dependencies
├── README.md                 # User documentation
├── .gitignore               # Git ignore rules
├── data/                    # Data files
│   ├── prescriptions.csv
│   └── specific_synthetic_patient_data.csv
├── models/                  # Trained models
│   └── medical_recommendation_model.pkl
├── static/                  # Frontend assets
│   ├── css/
│   ├── js/
│   └── images/
└── templates/               # HTML templates
    ├── base.html
    ├── index.html
    ├── login.html
    ├── signup.html
    └── admin.html
```

---

## 💻 Installation & Setup

### Prerequisites
- Python 3.7 or higher
- pip (Python package installer)
- Git (for version control)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd medical-prescription-ui
   ```

2. **Install dependencies**
   ```bash
   python install.py
   ```

3. **Train the model**
   ```bash
   python train_model.py
   ```

4. **Run the application**
   ```bash
   python run.py
   ```

5. **Access the application**
   - Open browser: http://localhost:5000
   - Create account with OTP verification
   - Use the system to get recommendations

---

## 🔐 Security Features

- Password hashing with bcrypt
- OTP-based user verification
- Session management with Flask-Login
- API endpoint protection
- Input validation and sanitization
- Secure data handling

---

## 📈 Scalability & Future Enhancements

**Current Capabilities:**
- Local deployment for small to medium datasets
- Real-time recommendations
- Support for 100+ concurrent users

**AWS Scalability:**
- Handle millions of patient records
- Distributed training on large datasets
- Auto-scaling endpoints based on demand
- Global deployment with multiple regions
- Cost optimization with spot instances

**Future Enhancements:**
- Integration with EHR systems
- Real-time prescription validation
- Drug interaction checking
- Multi-language support
- Mobile application
- AI-powered chatbot for patient queries

---

## 🎓 Technical Concepts

### Collaborative Filtering
Uses patient similarity to predict medication effectiveness based on historical interactions.

### Matrix Factorization
Decomposes patient-medication interaction matrix into lower-dimensional space.

### Temporal Features
Incorporates time-based information to improve recommendation accuracy.

### Sparse Representation
Memory-efficient storage of patient-medication interactions.

---

## 📝 API Endpoints

- `GET /api/patients` - Get list of patients
- `GET /api/medications` - Get list of medications
- `POST /api/predict` - Predict medication effectiveness
- `POST /api/recommendations` - Get top recommendations
- `POST /api/train` - Train ML model
- `GET /api/model_status` - Check model status

---

## 🏥 Use Cases

1. **Healthcare Providers** - Quick medication recommendations
2. **Pharmacists** - Prescription verification and alternatives
3. **Medical Students** - Learning medication-indication relationships
4. **Emergency Care** - Rapid decision support
5. **Telemedicine** - Remote consultation support

---

## ⚠️ Important Notes

- This system uses synthetic data for development
- For production use with real patient data, ensure HIPAA compliance
- AWS integration provides enterprise-grade scalability
- Local implementation suitable for research and prototyping
- Always consult healthcare professionals for actual prescriptions

---

## 📞 Support

For technical issues or questions:
- Check README.md for detailed documentation
- Review code comments for implementation details
- Ensure all dependencies are installed correctly
- Verify data files are in the correct location

---

## 📄 License

This project is for educational and research purposes. Please ensure compliance with healthcare data regulations when using with real patient data.

---

**Developed for:** Medical AI and Healthcare Technology  
**Technology:** Python, Flask, scikit-learn, AWS SageMaker  
**Domain:** Healthcare, Medical Informatics, Artificial Intelligence
