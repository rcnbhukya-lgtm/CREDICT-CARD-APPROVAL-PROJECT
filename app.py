import os
import json
import numpy as np
import pandas as pd
import joblib
from flask import Flask, request, jsonify, send_from_directory

app = Flask(__name__, static_folder='static', static_url_path='')

# Paths
MODEL_PATH = 'models/best_model.joblib'
METADATA_PATH = 'models/metadata.json'

# Global model and metadata variables
model_pipeline = None
model_metadata = None

def load_resources():
    global model_pipeline, model_metadata
    
    # 1. Try to load saved model pipeline
    if os.path.exists(MODEL_PATH):
        try:
            model_pipeline = joblib.load(MODEL_PATH)
            print("Successfully loaded trained machine learning model.")
        except Exception as e:
            print(f"Error loading model: {e}. App will use fallback heuristic model.")
            model_pipeline = None
    else:
        print(f"Warning: Model not found at '{MODEL_PATH}'. App will run in demo/heuristic mode.")
        model_pipeline = None
        
    # 2. Try to load saved evaluation metrics/metadata
    if os.path.exists(METADATA_PATH):
        try:
            with open(METADATA_PATH, 'r') as f:
                model_metadata = json.load(f)
            print("Successfully loaded model training metadata.")
        except Exception as e:
            print(f"Error loading metadata: {e}. Fallback to mock metadata.")
            model_metadata = get_mock_metadata()
    else:
        print("Warning: Metadata not found. Using mock metadata.")
        model_metadata = get_mock_metadata()

def get_mock_metadata():
    """Generates realistic metrics for demonstration when model hasn't been trained yet."""
    return {
        'best_model': 'Random Forest (Demo)',
        'metrics': {
            'Logistic Regression': {'accuracy': 0.812, 'precision': 0.725, 'recall': 0.512, 'f1': 0.600, 'auc': 0.824, 'cm': [[152, 11], [23, 24]]},
            'Decision Tree': {'accuracy': 0.835, 'precision': 0.763, 'recall': 0.617, 'f1': 0.682, 'auc': 0.841, 'cm': [[148, 15], [18, 29]]},
            'Random Forest': {'accuracy': 0.871, 'precision': 0.814, 'recall': 0.745, 'f1': 0.778, 'auc': 0.908, 'cm': [[155, 8], [12, 35]]},
            'XGBoost': {'accuracy': 0.866, 'precision': 0.805, 'recall': 0.732, 'f1': 0.767, 'auc': 0.899, 'cm': [[154, 9], [13, 34]]}
        },
        'feature_importances': [
            {'feature': 'YEARS_EMPLOYED', 'importance': 0.285},
            {'feature': 'AMT_INCOME_TOTAL', 'importance': 0.214},
            {'feature': 'AGE_YEARS', 'importance': 0.162},
            {'feature': 'NAME_EDUCATION_TYPE_Higher education', 'importance': 0.095},
            {'feature': 'OCCUPATION_TYPE_Laborers', 'importance': 0.052},
            {'feature': 'CNT_FAM_MEMBERS', 'importance': 0.048},
            {'feature': 'CODE_GENDER_M', 'importance': 0.041},
            {'feature': 'FLAG_OWN_CAR_Y', 'importance': 0.038},
            {'feature': 'FLAG_OWN_REALTY_Y', 'importance': 0.035},
            {'feature': 'CNT_CHILDREN', 'importance': 0.030}
        ],
        'roc_curves': {} # simplified for mock
    }

def run_fallback_prediction(data):
    """Heuristic prediction rules in case Python scikit-learn model isn't built yet."""
    # Features
    income = float(data.get('AMT_INCOME_TOTAL', 100000))
    years_employed = float(data.get('YEARS_EMPLOYED', 1.0))
    age = float(data.get('AGE_YEARS', 30.0))
    education = data.get('NAME_EDUCATION_TYPE', 'Secondary')
    
    # Calculate a score between 0 and 100
    # Higher score = lower risk (higher approval probability)
    score = 40.0
    
    if income > 250000:
        score += 25
    elif income > 150000:
        score += 15
    elif income > 80000:
        score += 8
        
    if years_employed > 5:
        score += 20
    elif years_employed > 2:
        score += 12
    elif years_employed > 0.5:
        score += 5
        
    if age > 25:
        score += 10
    if 'Higher education' in education or 'Academic degree' in education:
        score += 15
        
    # Scale score to a probability of being "bad" (delinquent)
    # Target 1 = Bad, Target 0 = Good (Approved)
    # If score is 80+, prob of bad is very low (e.g. 5%)
    # If score is 40-, prob of bad is high (e.g. 70%)
    prob_bad = max(0.02, min(0.98, 1.0 - (score / 100.0)))
    prediction = 1 if prob_bad > 0.4 else 0
    
    return prediction, prob_bad

@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/api/metrics', methods=['GET'])
def get_metrics():
    # Make sure we try to load latest resources in case model was trained after server started
    if model_metadata is None or len(model_metadata.get('roc_curves', {})) == 0:
        load_resources()
    return jsonify(model_metadata)

@app.route('/api/predict', methods=['POST'])
def predict():
    global model_pipeline
    
    if model_pipeline is None:
        # Reload just in case
        load_resources()
        
    data = request.json
    if not data:
        return jsonify({'error': 'No input data provided'}), 400
        
    # Prepare data for prediction
    # Format incoming values
    income_val = float(data.get('income', 150000))
    age_val = float(data.get('age', 35))
    employed_val = float(data.get('employment_years', 2.5))
    children_val = int(data.get('children', 0))
    family_members_val = int(data.get('family_members', 2))
    
    is_pensioner = 1 if data.get('income_type') == 'Pensioner' else 0
    if is_pensioner:
        employed_val = 0.0
        
    # Standard format dictionary mirroring X_train columns
    input_features = {
        'CODE_GENDER': [data.get('gender', 'F')],
        'FLAG_OWN_CAR': [data.get('own_car', 'N')],
        'FLAG_OWN_REALTY': [data.get('own_realty', 'Y')],
        'CNT_CHILDREN': [children_val],
        'AMT_INCOME_TOTAL': [income_val],
        'NAME_INCOME_TYPE': [data.get('income_type', 'Working')],
        'NAME_EDUCATION_TYPE': [data.get('education_type', 'Secondary / secondary special')],
        'NAME_FAMILY_STATUS': [data.get('family_status', 'Married')],
        'NAME_HOUSING_TYPE': [data.get('housing_type', 'House / apartment')],
        'FLAG_WORK_PHONE': [int(data.get('work_phone', 0))],
        'FLAG_PHONE': [int(data.get('phone', 0))],
        'FLAG_EMAIL': [int(data.get('email', 0))],
        'OCCUPATION_TYPE': [data.get('occupation_type', 'Unknown')],
        'CNT_FAM_MEMBERS': [family_members_val],
        'AGE_YEARS': [age_val],
        'YEARS_EMPLOYED': [employed_val],
        'IS_PENSIONER': [is_pensioner]
    }
    
    # Check if we have the trained machine learning pipeline
    if model_pipeline is not None:
        try:
            # Create a DataFrame
            df_input = pd.DataFrame(input_features)
            
            # Predict
            pred = int(model_pipeline.predict(df_input)[0])
            prob_bad = float(model_pipeline.predict_proba(df_input)[0][1])
            
            model_type = "Machine Learning Model"
        except Exception as e:
            print(f"Prediction error: {e}. Falling back to rule-based engine.")
            pred, prob_bad = run_fallback_prediction({
                'AMT_INCOME_TOTAL': income_val,
                'YEARS_EMPLOYED': employed_val,
                'AGE_YEARS': age_val,
                'NAME_EDUCATION_TYPE': data.get('education_type')
            })
            model_type = "Fallback Rule-based Engine"
    else:
        # Demo heuristic predictions
        pred, prob_bad = run_fallback_prediction({
            'AMT_INCOME_TOTAL': income_val,
            'YEARS_EMPLOYED': employed_val,
            'AGE_YEARS': age_val,
            'NAME_EDUCATION_TYPE': data.get('education_type')
        })
        model_type = "Heuristic Simulation Model"
        
    # Result response
    # In our labeling: Target 1 = Bad credit risk (Reject), Target 0 = Good credit risk (Approve)
    approval_status = "Approved" if pred == 0 else "Rejected"
    approval_probability = (1 - prob_bad) * 100 # Probability of being good
    
    # Calculate minor analytics insights
    risk_factors = []
    if employed_val < 1.0 and not is_pensioner:
        risk_factors.append("Short employment duration (less than 1 year)")
    if income_val < 90000:
        risk_factors.append("Low overall annual income bracket")
    if age_val < 26:
        risk_factors.append("Young applicant profile (under 26 years)")
    if data.get('has_past_due', 'N') == 'Y':
        risk_factors.append("History of past-due credit accounts")
        # Scenario 2 compatibility: force reject if high-risk compliance check is active
        if data.get('compliance_strict', False):
            approval_status = "Rejected"
            approval_probability = min(15.0, approval_probability)
            pred = 1
            risk_factors.append("Compliance flag: Active past-due loan records detected")
            
    return jsonify({
        'status': approval_status,
        'approved': int(pred == 0),
        'probability': round(approval_probability, 1),
        'risk_score': round(prob_bad * 100, 1),
        'model_type': model_type,
        'risk_factors': risk_factors
    })

if __name__ == '__main__':
    load_resources()
    print("Starting Flask Credit Card Approval Server...")
    app.run(host='0.0.0.0', port=5000, debug=True)
