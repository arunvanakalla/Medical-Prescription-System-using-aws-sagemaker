# Medical Prescription Recommendation System

An AI-powered web application with AWS cloud integration that provides personalized medication recommendations for patients based on their medical history and symptoms using collaborative filtering.

## Features

- **AI-Powered Recommendations**: Machine learning-based medication effectiveness prediction
- **Collaborative Filtering**: Patient similarity-based personalized suggestions
- **Professional Web Interface**: Modern UI for healthcare professionals
- **Real-time Predictions**: Instant medication recommendations
- **Prescription Details**: Complete medication instructions and dosage information
- **Cloud Scalability**: AWS SageMaker integration for production deployment
- **Secure Authentication**: OTP-based user verification

## Technology Stack

- **Backend**: Flask (Python), AWS SageMaker (for cloud deployment)
- **Machine Learning**: scikit-learn, factorization machines
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Data Processing**: pandas, numpy, scipy
- **Cloud Storage**: AWS S3
- **Authentication**: Flask-Login, SMS OTP

## Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package installer)

### Setup

1. **Clone or download the project**
   ```bash
   # If you have git
   git clone <repository-url>
   cd medical-prescription-ui
   
   # Or simply navigate to the project folder
   cd medical-prescription-ui
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Ensure data files are present**
   - `data/specific_synthetic_patient_data.csv` - Patient interaction data
   - `data/prescriptions.csv` - Medication database

## Usage

### Starting the Application

1. **Run the application**
   ```bash
   python run.py
   ```
   
   Or alternatively:
   ```bash
   python app.py
   ```

2. **Open your web browser**
   - Navigate to `http://localhost:5000`
   - The application will be ready to use

### First Time Setup

1. **Train the Model**
   - Go to the Admin page (`http://localhost:5000/admin`)
   - Click "Train Model" to train the machine learning model
   - Wait for training to complete (may take a few minutes)

2. **Get Recommendations**
   - Go to the Home page (`http://localhost:5000`)
   - Select a patient from the dropdown
   - Click "Get Recommendations" to see AI-powered medication suggestions

### Using the System

#### Home Page
- **Patient Selection**: Choose from available patients in the system
- **Parameter Setting**: Set days since first prescription
- **Quick Recommendations**: Get top medication recommendations
- **Specific Medication Check**: Test individual medications

#### Recommendations Page
- **Advanced Search**: More detailed recommendation options
- **Customizable Results**: Choose number of recommendations (3, 5, or 10)
- **Detailed View**: See effectiveness scores and prescription details

#### Admin Page
- **Model Management**: Train and monitor the ML model
- **System Status**: Check if the model is ready for predictions
- **Data Information**: View information about the training data

## API Endpoints

The application provides a REST API for programmatic access:

- `GET /api/patients` - Get list of available patients
- `GET /api/medications` - Get list of available medications
- `POST /api/predict` - Predict effectiveness for specific patient-medication pair
- `POST /api/recommendations` - Get top recommendations for a patient
- `POST /api/train` - Train the machine learning model
- `GET /api/model_status` - Check model training status

### Example API Usage

```python
import requests

# Get recommendations for patient 1
response = requests.post('http://localhost:5000/api/recommendations', 
                        json={'patient_id': 1, 'top_k': 5})
recommendations = response.json()['recommendations']
```

## Data Format

### Patient Data (`specific_synthetic_patient_data.csv`)
- `patient_id`: Unique patient identifier
- `medication_id`: Medication identifier
- `symptom_id`: Symptom identifier
- `rating`: Effectiveness rating (1-5)
- `timestamp`: Date of prescription

### Prescription Data (`prescriptions.csv`)
- `medication_id`: Medication identifier
- `Symptom Name`: Associated symptoms
- `prescriptions`: Detailed prescription instructions

## Model Details

- **Algorithm**: Matrix Factorization using TruncatedSVD
- **Features**: Patient ID, Medication ID, Temporal features
- **Training**: Collaborative filtering on patient-medication interactions
- **Prediction Range**: 1-5 effectiveness rating
- **Storage**: Local pickle files (no cloud dependencies)

## Troubleshooting

### Common Issues

1. **Model not trained**
   - Go to Admin page and click "Train Model"
   - Wait for training to complete

2. **No patients available**
   - Ensure data files are in the `data/` directory
   - Check that the CSV files are properly formatted

3. **Port already in use**
   - Change the port in `run.py` or `app.py`
   - Kill any process using port 5000

4. **Dependencies not found**
   - Ensure virtual environment is activated
   - Run `pip install -r requirements.txt`

### Logs and Debugging

- The application runs in debug mode by default
- Check the console output for error messages
- Logs are displayed in the terminal where you started the application

## Development

### Project Structure
```
medical-prescription-ui/
├── app.py                 # Flask application
├── ml_engine.py          # Machine learning engine
├── data_processor.py     # Data processing utilities
├── run.py               # Application entry point
├── requirements.txt     # Python dependencies
├── models/              # Trained models storage
├── data/                # Data files
├── static/              # Static assets (CSS, JS, images)
├── templates/           # HTML templates
└── README.md           # This file
```

### Adding New Features

1. **Backend**: Modify `app.py` for new API endpoints
2. **ML Engine**: Update `ml_engine.py` for new algorithms
3. **Frontend**: Add new templates in `templates/` directory
4. **Styling**: Update `static/css/style.css`

## License

This project is for educational and research purposes. Please ensure compliance with medical data regulations when using with real patient data.

## Support

For issues and questions:
1. Check the troubleshooting section above
2. Review the console output for error messages
3. Ensure all dependencies are properly installed
4. Verify data files are in the correct format and location




