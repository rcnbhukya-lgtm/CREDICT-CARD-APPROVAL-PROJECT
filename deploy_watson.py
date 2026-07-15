"""
IBM Watson Machine Learning Deployment Pipeline for Credit Card Approval Model.

This script demonstrates how to programmatically publish and deploy the trained 
Credit Card Approval model to IBM Cloud Watson Machine Learning (WML).

To run this pipeline on your IBM Cloud account:
1. Obtain an IBM Cloud API Key: https://cloud.ibm.com/iam/apikeys
2. Create a Watson Machine Learning Service instance.
3. Create a Deployment Space in IBM Cloud Pak for Data/WML and copy its Space ID.
4. Set the environment variables or edit the configuration in this file.
5. Run: python deploy_watson.py
"""

import os
import joblib

# IBM Cloud Credentials (normally read from environment variables)
API_KEY = os.environ.get("IBM_CLOUD_APIKEY", "YOUR_IBM_CLOUD_APIKEY")
WML_URL = os.environ.get("WML_URL", "https://us-south.ml.cloud.ibm.com") # Adjust region as needed
SPACE_ID = os.environ.get("WML_SPACE_ID", "YOUR_WML_SPACE_ID")

def deploy_model_to_wml():
    # Check if local model file exists
    model_path = 'models/best_model.joblib'
    if not os.path.exists(model_path):
        print(f"Error: Trained model not found at '{model_path}'. Please run 'python train.py' first.")
        return

    print("Loading locally trained best model pipeline...")
    best_model_pipeline = joblib.load(model_path)
    
    # We try to import the WML client
    try:
        from ibm_watson_machine_learning import APIClient
    except ImportError:
        print("\n[INFO] 'ibm-watson-machine-learning' package not installed.")
        print("To install, run: pip install ibm-watson-machine-learning")
        print("\n--- Expected Deployment Workflow Example ---")
        print("wml_credentials = {")
        print(f"    'url': '{WML_URL}',")
        print(f"    'apikey': '{API_KEY}'")
        print("}")
        print("client = APIClient(wml_credentials)")
        print(f"client.set.default_space('{SPACE_ID}')")
        print("\n# Define model metadata")
        print("software_spec_uid = client.software_specifications.get_id_by_name('runtime-24.1-py3.11') # or latest python version spec")
        print("metadata = {")
        print("    client.repository.ModelMetaNames.NAME: 'Credit_Card_Approval_Classifier',")
        print("    client.repository.ModelMetaNames.TYPE: 'scikit-learn_1.3', # Adjust based on scikit-learn version")
        print("    client.repository.ModelMetaNames.SOFTWARE_SPEC_UID: software_spec_uid")
        print("}")
        print("\n# Store model in repository")
        print("model_details = client.repository.store_model(model=best_model_pipeline, meta_props=metadata)")
        print("model_uid = client.repository.get_model_id(model_details)")
        print("\n# Create Online Deployment for Real-Time Predictions")
        print("deployment_props = {")
        print("    client.deployments.ConfigurationMetaNames.NAME: 'Credit_Card_Approval_Online_Deployment',")
        print("    client.deployments.ConfigurationMetaNames.ONLINE: {}")
        print("}")
        print("deployment_details = client.deployments.create(artifact_uid=model_uid, meta_props=deployment_props)")
        print("print('Model successfully deployed to IBM Cloud WML!')")
        return

    # If the library is installed and we have real credentials, we can attempt execution
    if API_KEY == "YOUR_IBM_CLOUD_APIKEY" or SPACE_ID == "YOUR_WML_SPACE_ID":
        print("\n[WARNING] Default credentials found. Please set IBM_CLOUD_APIKEY and WML_SPACE_ID to execute the live deployment.")
        print("Skipping execution and printing the script blueprint.")
        return

    print("Authenticating with IBM Cloud Watson Machine Learning...")
    wml_credentials = {
        "url": WML_URL,
        "apikey": API_KEY
    }
    
    client = APIClient(wml_credentials)
    
    print(f"Setting default deployment space: {SPACE_ID}")
    client.set.default_space(SPACE_ID)
    
    # Resolve software specification for scikit-learn
    # We look for scikit-learn in the WML specs
    print("Resolving software specification...")
    software_spec_uid = client.software_specifications.get_id_by_name("runtime-24.1-py3.11")
    if not software_spec_uid:
        # Fallback to default
        software_spec_uid = client.software_specifications.get_id_by_name("default_py3.10")
        
    model_props = {
        client.repository.ModelMetaNames.NAME: "Credit_Card_Approval_Classifier",
        client.repository.ModelMetaNames.TYPE: "scikit-learn_1.3",
        client.repository.ModelMetaNames.SOFTWARE_SPEC_UID: software_spec_uid
    }
    
    print("Storing model in Watson Machine Learning repository...")
    model_details = client.repository.store_model(
        model=best_model_pipeline, 
        meta_props=model_props
    )
    
    model_uid = client.repository.get_model_id(model_details)
    print(f"Model stored in WML with UID: {model_uid}")
    
    print("Creating online deployment (real-time REST endpoint)...")
    deployment_props = {
        client.deployments.ConfigurationMetaNames.NAME: "Credit_Card_Approval_Online_Deployment",
        client.deployments.ConfigurationMetaNames.ONLINE: {}
    }
    
    deployment_details = client.deployments.create(
        artifact_uid=model_uid, 
        meta_props=deployment_props
    )
    
    deployment_uid = client.deployments.get_uid(deployment_details)
    scoring_endpoint = client.deployments.get_scoring_href(deployment_details)
    
    print("\n=========================================")
    print("Deployment Successful!")
    print(f"Deployment UID: {deployment_uid}")
    print(f"Scoring End-point: {scoring_endpoint}")
    print("=========================================")
    print("\nTo query this model in real-time, send a POST request to the Scoring End-point:")
    print("""
    payload = {
        "input_data": [{
            "fields": ["CODE_GENDER", "FLAG_OWN_CAR", "FLAG_OWN_REALTY", "CNT_CHILDREN", "AMT_INCOME_TOTAL", "NAME_INCOME_TYPE", "NAME_EDUCATION_TYPE", "NAME_FAMILY_STATUS", "NAME_HOUSING_TYPE", "FLAG_WORK_PHONE", "FLAG_PHONE", "FLAG_EMAIL", "OCCUPATION_TYPE", "CNT_FAM_MEMBERS", "AGE_YEARS", "YEARS_EMPLOYED", "IS_PENSIONER"],
            "values": [["F", "N", "Y", 0, 150000, "Working", "Higher education", "Married", "House / apartment", 0, 1, 0, "Core staff", 2.0, 35.5, 4.2, 0]]
        }]
    }
    """)

if __name__ == '__main__':
    deploy_model_to_wml()
