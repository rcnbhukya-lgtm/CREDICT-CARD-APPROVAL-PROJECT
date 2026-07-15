import os
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix

# Models
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
try:
    from xgboost import XGBClassifier
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False

def load_and_preprocess_data():
    if not os.path.exists('data/application_record.csv') or not os.path.exists('data/credit_record.csv'):
        print("Data files not found. Please run data_generation.py first.")
        return None, None, None
        
    print("Loading data...")
    app_df = pd.read_csv('data/application_record.csv')
    credit_df = pd.read_csv('data/credit_record.csv')
    
    # 1. Feature Engineering on Credit Record: Convert multi-class status to binary
    # We define a "bad" customer (1) as someone who has had payments 30+ days past due (Status: 1, 2, 3, 4, 5)
    # Statuses 'C' (closed), 'X' (no loan), '0' (1-29 days past due) are "good" (0).
    print("Aggregating credit records...")
    credit_df['IS_BAD'] = credit_df['STATUS'].isin(['1', '2', '3', '4', '5']).astype(int)
    
    # Group by applicant ID and label as bad if they ever had a delinquent status
    grouped = credit_df.groupby('ID')['IS_BAD'].max().reset_index()
    
    # Rename target
    grouped.rename(columns={'IS_BAD': 'TARGET'}, inplace=True)
    
    # Merge with Application Record
    print("Merging datasets...")
    merged_df = pd.merge(app_df, grouped, on='ID', how='inner')
    
    # 2. Preprocess applicant profile features
    # Convert DAYS_BIRTH to positive Age in years
    merged_df['AGE_YEARS'] = (-merged_df['DAYS_BIRTH'] / 365.25).astype(float)
    
    # Convert DAYS_EMPLOYED to positive Years Employed
    # Positive values in DAYS_EMPLOYED mean unemployed/pensioner
    merged_df['YEARS_EMPLOYED'] = merged_df['DAYS_EMPLOYED'].apply(
        lambda x: 0.0 if x > 0 else (-x / 365.25)
    )
    merged_df['IS_PENSIONER'] = (merged_df['DAYS_EMPLOYED'] > 0).astype(int)
    
    # Drop raw date fields and constant flag
    merged_df.drop(columns=['DAYS_BIRTH', 'DAYS_EMPLOYED', 'FLAG_MOBIL'], inplace=True, errors='ignore')
    
    # Fill missing occupations
    merged_df['OCCUPATION_TYPE'] = merged_df['OCCUPATION_TYPE'].fillna('Unknown')
    
    # Split into features (X) and target (y)
    # The ID is not a predictor, so we drop it
    X = merged_df.drop(columns=['ID', 'TARGET'])
    y = merged_df['TARGET']
    
    print(f"Total merged records: {len(merged_df)}")
    print(f"Target distribution (0 = Approved/Good, 1 = Rejected/High-risk):")
    print(y.value_counts(normalize=True))
    
    return X, y, merged_df

def build_preprocessing_pipeline(X):
    # Numeric features
    num_features = ['AMT_INCOME_TOTAL', 'AGE_YEARS', 'YEARS_EMPLOYED', 'CNT_CHILDREN', 'CNT_FAM_MEMBERS']
    
    # Categorical features
    cat_features = [
        'CODE_GENDER', 'FLAG_OWN_CAR', 'FLAG_OWN_REALTY', 
        'NAME_INCOME_TYPE', 'NAME_EDUCATION_TYPE', 'NAME_FAMILY_STATUS', 
        'NAME_HOUSING_TYPE', 'OCCUPATION_TYPE'
    ]
    
    # Binary/boolean pass-through features
    bin_features = ['FLAG_WORK_PHONE', 'FLAG_PHONE', 'FLAG_EMAIL', 'IS_PENSIONER']
    
    # Preprocessors
    numeric_transformer = Pipeline(steps=[
        ('imputer', SimpleImputer(strategy='median')),
        ('scaler', StandardScaler())
    ])
    
    categorical_transformer = Pipeline(steps=[
        ('imputer', SimpleImputer(strategy='constant', fill_value='Unknown')),
        ('onehot', OneHotEncoder(handle_unknown='ignore', sparse_output=False))
    ])
    
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', numeric_transformer, num_features),
            ('cat', categorical_transformer, cat_features),
            ('bin', 'passthrough', bin_features)
        ]
    )
    
    return preprocessor

def evaluate_model(model, X_train, y_train, X_test, y_test):
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1] if hasattr(model, "predict_proba") else y_pred
    
    metrics = {
        'accuracy': accuracy_score(y_test, y_pred),
        'precision': precision_score(y_test, y_pred, zero_division=0),
        'recall': recall_score(y_test, y_pred, zero_division=0),
        'f1': f1_score(y_test, y_pred, zero_division=0),
        'auc': roc_auc_score(y_test, y_prob),
        'cm': confusion_matrix(y_test, y_pred).tolist(),
        'y_test': y_test.tolist(),
        'y_prob': y_prob.tolist()
    }
    
    return metrics

def train_and_evaluate_all():
    X, y, df = load_and_preprocess_data()
    if X is None:
        return
        
    # Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    # Preprocess
    preprocessor = build_preprocessing_pipeline(X)
    X_train_proc = preprocessor.fit_transform(X_train)
    X_test_proc = preprocessor.transform(X_test)
    
    # Define models
    models = {
        'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),
        'Decision Tree': DecisionTreeClassifier(max_depth=6, random_state=42),
        'Random Forest': RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42)
    }
    if XGBOOST_AVAILABLE:
        models['XGBoost'] = XGBClassifier(n_estimators=100, max_depth=6, learning_rate=0.1, eval_metric='logloss', random_state=42)
    else:
        print("XGBoost is not installed. Training will proceed with Logistic Regression, Decision Tree, and Random Forest.")
    
    results = {}
    print("\nTraining models and evaluating...")
    for name, model in models.items():
        print(f"Training {name}...")
        results[name] = evaluate_model(model, X_train_proc, y_train, X_test_proc, y_test)
        print(f"{name} F1-Score: {results[name]['f1']:.4f} | Accuracy: {results[name]['accuracy']:.4f} | AUC: {results[name]['auc']:.4f}")
        
    # Select the best model based on F1-Score
    best_model_name = max(results, key=lambda k: results[k]['f1'])
    best_model = models[best_model_name]
    print(f"\nBest Model: {best_model_name} with F1-Score: {results[best_model_name]['f1']:.4f}")
    
    # Save the pipeline (preprocessing + best model)
    full_pipeline = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('classifier', best_model)
    ])
    
    # Retrain full pipeline on complete dataset
    print("Retraining the best model pipeline on all data...")
    full_pipeline.fit(X, y)
    
    os.makedirs('models', exist_ok=True)
    joblib.dump(full_pipeline, 'models/best_model.joblib')
    print("Saved best model pipeline to 'models/best_model.joblib'")
    
    # Save feature names for explanation/feature importance
    # Get feature names from onehot encoder
    onehot_encoder = preprocessor.named_transformers_['cat'].named_steps['onehot']
    cat_features = [
        'CODE_GENDER', 'FLAG_OWN_CAR', 'FLAG_OWN_REALTY', 
        'NAME_INCOME_TYPE', 'NAME_EDUCATION_TYPE', 'NAME_FAMILY_STATUS', 
        'NAME_HOUSING_TYPE', 'OCCUPATION_TYPE'
    ]
    encoded_cat_features = onehot_encoder.get_feature_names_out(cat_features).tolist()
    
    num_features = ['AMT_INCOME_TOTAL', 'AGE_YEARS', 'YEARS_EMPLOYED', 'CNT_CHILDREN', 'CNT_FAM_MEMBERS']
    bin_features = ['FLAG_WORK_PHONE', 'FLAG_PHONE', 'FLAG_EMAIL', 'IS_PENSIONER']
    
    feature_names = num_features + encoded_cat_features + bin_features
    
    # Calculate feature importances for the best model if available
    importances = []
    if hasattr(best_model, 'feature_importances_'):
        importances = best_model.feature_importances_.tolist()
    elif hasattr(best_model, 'coef_'):
        importances = np.abs(best_model.coef_[0]).tolist() # absolute coefficient as a proxy
        
    feat_imp = []
    if importances:
        feat_imp = sorted(zip(feature_names, importances), key=lambda x: x[1], reverse=True)[:10]
        
    # Save metadata for UI Dashboard
    # We will format this metadata as JSON to be loaded by Flask and the mock Node.js server
    import json
    metadata = {
        'best_model': best_model_name,
        'metrics': {
            name: {
                'accuracy': results[name]['accuracy'],
                'precision': results[name]['precision'],
                'recall': results[name]['recall'],
                'f1': results[name]['f1'],
                'auc': results[name]['auc'],
                'cm': results[name]['cm']
            } for name in results
        },
        'feature_importances': [{'feature': f, 'importance': imp} for f, imp in feat_imp],
        # Sample test set curve details for plotting (ROC Curve data)
        'roc_curves': {
            name: {
                # Sample 10 points for simpler rendering
                'y_test': results[name]['y_test'][:100],
                'y_prob': results[name]['y_prob'][:100]
            } for name in results
        }
    }
    
    with open('models/metadata.json', 'w') as f:
        json.dump(metadata, f, indent=4)
    print("Saved model metadata to 'models/metadata.json'")

if __name__ == '__main__':
    train_and_evaluate_all()
