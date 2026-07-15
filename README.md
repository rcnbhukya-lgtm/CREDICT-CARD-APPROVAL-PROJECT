# Credit Card Approval Automation using Machine Learning

This project automates the credit card approval decision process using Machine Learning. By training predictive classifiers on historical applicant data and payment histories, it evaluates financial and demographic attributes to predict whether a credit card application will be approved or rejected.

Four classification algorithms are evaluated and compared:
- **Logistic Regression** (Baseline model)
- **Decision Tree** (Rule-based model)
- **Random Forest** (Bagging ensemble)
- **XGBoost** (Gradient Boosting ensemble)

The best-performing model is saved and integrated into a Python Flask web application. The codebase also includes a deployment script for the IBM Watson Machine Learning (WML) pipeline.

To accommodate environments where Python is not currently in the PATH, a zero-dependency **Node.js Mock Web Server** is included. This enables instantaneous previewing and testing of the beautiful dashboard user interface.

---

## Workspace Directory Structure

- `data_generation.py`: Generates synthetic `application_record.csv` and `credit_record.csv` files.
- `train.py`: Preprocesses the synthetic data, builds the feature engineering pipeline, trains and evaluates the 4 models, and saves the best model.
- `deploy_watson.py`: Demonstrates how to connect, save, and deploy the model on IBM Watson Machine Learning.
- `app.py`: Production-ready Python Flask application serving real ML predictions.
- `server.js`: Zero-dependency Node.js web server that simulates the Flask endpoints using a mock heuristic model.
- `static/`: Contains the front-end dashboard files (`index.html`, `style.css`, `script.js`).
- `requirements.txt`: Python package dependencies list.
- `PROJECT_DOCUMENTATION.md`: Exhaustive technical project documentation.
- `Credit_Card_Approval_Documentation.doc`: Professional MS Word-ready document containing full formatting, styles, and tables.
- `generate_word_doc.py`: Python generator script utilizing `python-docx` to dynamically build a native `.docx` document file.

---

## Quick Start: Running the Interactive Web UI

You can start the web server instantly using the built-in Node.js runner:

```powershell
# In Windows PowerShell, run:
agy-node.cmd server.js
```

This starts the mock web server on **`http://localhost:5000`**. Open this URL in your web browser to interact with:
- **Scenario 1: Credit Analyst Portal**: Input individual applicant data and check the decision results with detailed credit metrics.
- **Scenario 2: Compliance Officer Panel**: Monitor applicant past-due statuses and run a simulated batch screening pipeline.
- **Scenario 4: Customer Self-Service Eligibility Check**: A customer-facing wizard that calculates their approval probability and gives tips on how to improve.
- **Model Dashboard**: Interactive graphs displaying accuracy, F1-scores, a confusion matrix, and feature importances.

---

## Python Machine Learning Pipeline Setup

Once you have Python installed, you can train the real models and run the Flask production web server by following these steps:

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Generate Synthetic Dataset
To create a realistic credit card dataset resembling the Kaggle schema:
```bash
python data_generation.py
```
This generates:
- `data/application_record.csv`: Demographic and financial information.
- `data/credit_record.csv`: Month-by-month historical payment records.

### 3. Preprocess and Train Models
```bash
python train.py
```
This merges the tables, performs binary risk labeling (flagging any applicant with a 30+ day past-due record as a bad risk), trains the 4 algorithms, outputs their performance metrics, and saves the best model to `models/best_model.joblib`.

### 4. Run the Production Flask App
```bash
python app.py
```
The production Flask server will run on `http://127.0.0.1:5000/`.

---

## IBM Watson Machine Learning Cloud Deployment
The deployment pipeline is illustrated in `deploy_watson.py`. Run it to see how to programmatically publish your trained model:
```bash
python deploy_watson.py
```
You will need your IBM Cloud API Key, Watson Machine Learning Instance URL, and Space ID.

---

## Technical Documentation & Report Generation
The project includes professional technical documentation covering dataset engineering, model architecture, metrics, and operations guides:

1. **Inline Report**: View [PROJECT_DOCUMENTATION.md](file:///c:/Users/konda/OneDrive/Desktop/nayak/PROJECT_DOCUMENTATION.md) directly in the workspace.
2. **Word Document File (.doc)**: Open [Credit_Card_Approval_Documentation.doc](file:///c:/Users/konda/OneDrive/Desktop/nayak/Credit_Card_Approval_Documentation.doc) directly with Microsoft Word. This file includes pre-formatted styles and tables matching the project theme.
3. **Word Document Generator (.docx)**: Run the script [generate_word_doc.py](file:///c:/Users/konda/OneDrive/Desktop/nayak/generate_word_doc.py) (once python-docx is installed) to compile a native `.docx` document on your system:
   ```bash
   python generate_word_doc.py
   ```
