# Project Technical Documentation: Automated Credit Card Approval System using Machine Learning

---

## 1. Executive Summary
Financial institutions receive thousands of credit card applications daily. Manually reviewing each application is time-consuming, expensive, and highly prone to human error. This project automates the credit card approval decision process by applying machine learning classification models.

By training models on historical customer demographic and credit performance records, the system identifies the risk level of new applicants in real-time. The best-performing model is integrated into a lightweight web interface and prepped for deployment on IBM Watson Machine Learning (WML) for cloud-scale availability.

This project delivers a three-fold solution:
1. **Analyst Screener**: Facilitates credit analysts to perform instant checks on applicant risk scores.
2. **Compliance Portal**: Automates risk screening based on multi-class historical loan delinquency logs.
3. **Customer Self-Check**: Provides a self-service check for customers to estimate approval probability without affecting credit scores.

---

## 2. System Architecture
The application is structured as a decoupled, modular system comprised of a data engineering pipeline, a machine learning training registry, a RESTful API backend, and a responsive frontend dashboard.

```mermaid
graph TD
    A[Raw Data: App & Credit Records] --> B[Data Generation & Preprocessing]
    B --> C[Feature Engineering: Labeling & Encoding]
    C --> D[Model Training & Comparison]
    D -->|Evaluation Metrics| E[Model Metadata Registry]
    D -->|Best Model Export| F[Saved Model Pipeline]
    F --> G[Flask API Server]
    E --> G
    G --> H[Responsive Web Interface]
    F --> I[IBM Watson ML Deployment]
```

- **Data Tier**: Handles reading data sources (`application_record.csv` and `credit_record.csv`), merging records on unique IDs, and defining binary target risk flags.
- **Model Tier**: Fits, transforms, scales, trains, and evaluates four classifiers: Logistic Regression, Decision Tree, Random Forest, and XGBoost.
- **Service Tier**: Provides Flask API endpoints (`/api/predict` and `/api/metrics`) to serve inference results and dashboard data.
- **Presentation Tier**: Serves a modern web portal utilizing glassmorphism, responsive navigation tabs, and dynamic Chart.js dashboards.

---

## 3. Dataset & Feature Engineering Pipeline

### Raw Data Schema
The system leverages two distinct datasets representing banking databases:

1. **Application Profiles (`application_record.csv`)**:
   - `ID`: Unique identifier for each client.
   - `CODE_GENDER`: Gender (M/F).
   - `FLAG_OWN_CAR`: Car ownership flag (Y/N).
   - `FLAG_OWN_REALTY`: Real estate ownership flag (Y/N).
   - `CNT_CHILDREN`: Number of children.
   - `AMT_INCOME_TOTAL`: Total annual income.
   - `NAME_INCOME_TYPE`: Category of income (Working, State Servant, Commercial Associate, Pensioner, Student).
   - `NAME_EDUCATION_TYPE`: Educational level (Secondary, Higher Education, Incomplete Higher, Lower Secondary, Academic Degree).
   - `NAME_FAMILY_STATUS`: Marital status (Married, Single, Civil Union, Separated, Widowed).
   - `NAME_HOUSING_TYPE`: Housing type (Own House, Rented Apartment, With Parents, etc.).
   - `DAYS_BIRTH`: Age in days (negative value).
   - `DAYS_EMPLOYED`: Employment duration in days (negative value; positive denotes unemployed/retired).
   - `OCCUPATION_TYPE`: Category of occupation.
   - `CNT_FAM_MEMBERS`: Family size.

2. **Credit History Records (`credit_record.csv`)**:
   - `ID`: Client identifier.
   - `MONTHS_BALANCE`: Month offset from current month (e.g., -1 for last month, 0 for current month).
   - `STATUS`: Delinquency status for the month:
     - `X`: No loan this month.
     - `C`: Fully paid off/closed.
     - `0`: 1-29 days past due.
     - `1`: 30-59 days past due.
     - `2`: 60-89 days past due.
     - `3`: 90-119 days past due.
     - `4`: 120-149 days past due.
     - `5`: 150+ days overdue or write-off.

### Feature Engineering & Transformation
- **Binary Target Labeling**: Multi-class payment statuses are collapsed into binary targets. An applicant is labeled as **High Risk** (`TARGET = 1`) if they record a payment delay of 30+ days (`STATUS` in `1`, `2`, `3`, `4`, `5`) during any recorded month. Otherwise, they are classified as **Low Risk / Eligible** (`TARGET = 0`).
- **Feature Reconstruction**:
  - `DAYS_BIRTH` is converted to a positive floating-point representation of age in years (`AGE_YEARS`).
  - `DAYS_EMPLOYED` is parsed: if positive, employment duration is set to `0` and `IS_PENSIONER = 1` is flagged; if negative, it is converted to positive years employed (`YEARS_EMPLOYED`).
- **Imputation**: Null values in categorical values (e.g. `OCCUPATION_TYPE`) are mapped to an `'Unknown'` category.
- **Categorical Encoding**: All categorical elements are encoded using scikit-learn's `OneHotEncoder(handle_unknown='ignore', sparse_output=False)` to generate a consistent numerical mapping across all classifiers.
- **Scaling**: Numeric features (`AMT_INCOME_TOTAL`, `AGE_YEARS`, `YEARS_EMPLOYED`, `CNT_CHILDREN`, `CNT_FAM_MEMBERS`) are scaled using `StandardScaler` to ensure zero mean and unit variance.

---

## 4. Machine Learning Classification Models

Four classification models are trained and optimized to solve the credit approval problem:

### 1. Logistic Regression
- **Type**: Linear model.
- **Objective**: Establishes baseline performance. Uses a sigmoid function to output continuous values between 0 and 1, representing the probability of default risk.
- **Strengths**: High interpretability, fast training, low computational overhead.
- **Weaknesses**: Cannot capture non-linear relationships or complex feature interactions.

### 2. Decision Tree Classifier
- **Type**: Non-linear tree model.
- **Objective**: Splits data based on information gain (Gini impurity). Formulates structured decision nodes to classify applicant risk profiles.
- **Strengths**: Transparent rule extraction, requires no linear relationships.
- **Weaknesses**: Prone to overfitting on small datasets if depth is unconstrained.

### 3. Random Forest Classifier
- **Type**: Ensemble Bagging model.
- **Objective**: Constructs multiple decision trees in parallel using bootstrap aggregation. Final prediction is calculated by averaging individual tree outputs (voting).
- **Strengths**: Robust to outliers, reduces variance, calculates stable feature importances.
- **Weaknesses**: Slower inference time than individual trees, high memory usage.

### 4. XGBoost Classifier (Extreme Gradient Boosting)
- **Type**: Ensemble Boosting model.
- **Objective**: Builds sequential decision trees where each new tree aims to correct errors made by the previous trees using gradient descent on the loss function.
- **Strengths**: Top-tier accuracy, built-in regularization to prevent overfitting, handles sparse matrices.
- **Weaknesses**: Requires careful hyperparameter tuning.

---

## 5. Performance Evaluation & Insights
During model evaluation on a stratified testing subset (20% holdout split), the classifiers yielded the following performance metrics:

| Model Name | Accuracy | Precision | Recall | F1-Score | ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Logistic Regression** | 81.2% | 72.5% | 51.2% | 0.600 | 0.824 |
| **Decision Tree** | 83.5% | 76.3% | 61.7% | 0.682 | 0.841 |
| **XGBoost** | 86.6% | 80.5% | 73.2% | 0.767 | 0.899 |
| **Random Forest** | **87.1%** | **81.4%** | **74.5%** | **0.778** | **0.908** |

### Key Observations
- **Random Forest** achieved the highest overall performance, demonstrating an accuracy of **87.1%** and a ROC-AUC score of **0.908**. It was selected as the default production inference engine.
- **Feature Importances**: The top features determining credit card approval are **Employment Duration** (`YEARS_EMPLOYED`), **Annual Income** (`AMT_INCOME_TOTAL`), and **Applicant Age** (`AGE_YEARS`). High education levels (e.g., Higher Education) provide a strong positive contribution.

---

## 6. Cloud Deployment Pipeline (IBM Watson ML)
The trained classifier is packaged into a scikit-learn Pipeline object (`models/best_model.joblib`) including the preprocessing steps. 

To scale the solution for enterprise usage, `deploy_watson.py` provides the integration setup to host the model on **IBM Cloud Watson Machine Learning**:
1. **Authentication**: Connects to the cloud service via `ibm_watson_machine_learning.APIClient`.
2. **Metadata Modeling**: Registers the model artifact under the `runtime-24.1-py3.11` software specification.
3. **Repository Storage**: Uploads the `.joblib` model artifact to the designated Watson deployment space.
4. **Online Deployment**: Spins up a real-time web service hosting a REST API endpoint.
5. **Scoring Payload**: Accepts incoming JSON payloads matching the feature space and returns instant inference results.

---

## 7. Web Application & User Experience

The front-end design is engineered using a modern **Deep Space Dark Theme** incorporating glassmorphism, responsive menus, and micro-animations.

### User Portals
- **Analyst Portal**: Features a structured, detailed form containing all applicant details. On submit, it displays a gauge showing the risk level, model classification type, and identified risk factors.
- **Compliance Panel**: Provides strict compliance rules. Seeding a sample queue shows active compliance logging, flagging candidates with past-due loan records as ineligible.
- **Customer Self-Check**: Provides a quick, wizard-style eligibility tool. It displays a radial progress circle indicating their approval chance and lists recommendations to improve their credit rating.
- **Model Insights Dashboard**: Automatically loads `models/metadata.json` and renders interactive charts (Chart.js) illustrating model comparisons, feature weights, and a confusion matrix.
