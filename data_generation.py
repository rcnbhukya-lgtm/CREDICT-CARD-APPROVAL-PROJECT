import os
import numpy as np
import pandas as pd

def generate_synthetic_data(num_applicants=1000, seed=42):
    np.random.seed(seed)
    
    # 1. Generate Application Records
    ids = np.random.choice(range(5000000, 5200000), size=num_applicants, replace=False)
    
    genders = np.random.choice(['M', 'F'], size=num_applicants, p=[0.4, 0.6])
    own_car = np.random.choice(['Y', 'N'], size=num_applicants, p=[0.35, 0.65])
    own_realty = np.random.choice(['Y', 'N'], size=num_applicants, p=[0.68, 0.32])
    
    # Children & Family members
    children = np.random.poisson(lam=0.42, size=num_applicants)
    # limit to max 5 children
    children = np.clip(children, 0, 5)
    
    family_statuses = np.random.choice(
        ['Married', 'Single / not married', 'Civil marriage', 'Separated', 'Widow'],
        size=num_applicants,
        p=[0.65, 0.15, 0.10, 0.06, 0.04]
    )
    
    family_sizes = []
    for i in range(num_applicants):
        status = family_statuses[i]
        kids = children[i]
        if status in ['Married', 'Civil marriage']:
            family_sizes.append(kids + 2)
        else:
            family_sizes.append(kids + 1)
    family_sizes = np.array(family_sizes)
    
    # Income (Log-normal distribution to look realistic)
    incomes = np.random.lognormal(mean=11.9, sigma=0.5, size=num_applicants)
    incomes = np.round(incomes / 1000) * 1000  # Round to nearest 1000
    # Clip extreme values
    incomes = np.clip(incomes, 30000, 800000)
    
    income_types = np.random.choice(
        ['Working', 'Commercial associate', 'Pensioner', 'State servant', 'Student'],
        size=num_applicants,
        p=[0.51, 0.25, 0.17, 0.069, 0.001]
    )
    
    education_types = np.random.choice(
        [
            'Secondary / secondary special', 
            'Higher education', 
            'Incomplete higher', 
            'Lower secondary', 
            'Academic degree'
        ],
        size=num_applicants,
        p=[0.62, 0.31, 0.04, 0.02, 0.01]
    )
    
    housing_types = np.random.choice(
        ['House / apartment', 'With parents', 'Rented apartment', 'Municipal apartment', 'Office apartment', 'Co-op apartment'],
        size=num_applicants,
        p=[0.88, 0.06, 0.03, 0.02, 0.007, 0.003]
    )
    
    # Age in days (negative value, from 21 to 68 years old)
    ages_years = np.random.uniform(21, 68, size=num_applicants)
    days_birth = -np.round(ages_years * 365.25).astype(int)
    
    # Days employed (negative value. If Pensioner, usually positive 365243 indicating unemployed/retired)
    days_employed = []
    for i in range(num_applicants):
        inc_type = income_types[i]
        age_days = -days_birth[i]
        if inc_type == 'Pensioner':
            days_employed.append(365243)
        else:
            # Employed years must be less than age minus 18
            max_employed_years = max(1, (age_days / 365.25) - 18)
            emp_years = np.random.uniform(0.1, max_employed_years)
            days_employed.append(-int(emp_years * 365.25))
    days_employed = np.array(days_employed)
    
    # Flags
    mobil = np.ones(num_applicants, dtype=int)
    work_phone = np.random.choice([0, 1], size=num_applicants, p=[0.78, 0.22])
    phone = np.random.choice([0, 1], size=num_applicants, p=[0.71, 0.29])
    email = np.random.choice([0, 1], size=num_applicants, p=[0.90, 0.10])
    
    # Occupations list
    occupations_list = [
        'Laborers', 'Core staff', 'Sales staff', 'Managers', 'Drivers', 
        'High skill tech staff', 'Accountants', 'Medicine staff', 'Cooking staff', 
        'Security staff', 'Cleaning staff', 'Private service staff', 'Low-skill Laborers'
    ]
    occupations_p = [
        0.28, 0.20, 0.14, 0.10, 0.08, 0.05, 0.04, 0.04, 0.02, 0.02, 0.01, 0.01, 0.01
    ]
    
    occupations = []
    for i in range(num_applicants):
        inc_type = income_types[i]
        if inc_type == 'Pensioner':
            occupations.append(np.nan)
        else:
            occupations.append(np.random.choice(occupations_list, p=occupations_p))
            
    app_df = pd.DataFrame({
        'ID': ids,
        'CODE_GENDER': genders,
        'FLAG_OWN_CAR': own_car,
        'FLAG_OWN_REALTY': own_realty,
        'CNT_CHILDREN': children,
        'AMT_INCOME_TOTAL': incomes,
        'NAME_INCOME_TYPE': income_types,
        'NAME_EDUCATION_TYPE': education_types,
        'NAME_FAMILY_STATUS': family_statuses,
        'NAME_HOUSING_TYPE': housing_types,
        'DAYS_BIRTH': days_birth,
        'DAYS_EMPLOYED': days_employed,
        'FLAG_MOBIL': mobil,
        'FLAG_WORK_PHONE': work_phone,
        'FLAG_PHONE': phone,
        'FLAG_EMAIL': email,
        'OCCUPATION_TYPE': occupations,
        'CNT_FAM_MEMBERS': family_sizes
    })
    
    # 2. Generate Credit History Records
    credit_rows = []
    
    for i in range(num_applicants):
        app_id = ids[i]
        income = incomes[i]
        emp_days = days_employed[i]
        age = -days_birth[i] / 365.25
        
        # Calculate a custom "risk factor" to create statistical correlations
        # Higher score = higher risk of delinquency
        risk_score = 0.0
        if income < 100000:
            risk_score += 0.4
        elif income < 150000:
            risk_score += 0.2
            
        if emp_days != 365243:
            emp_years = -emp_days / 365.25
            if emp_years < 1.0:
                risk_score += 0.3
            elif emp_years < 3.0:
                risk_score += 0.15
        else:
            # Pensioner, low income is slightly higher risk
            risk_score += 0.1
            
        if age < 30:
            risk_score += 0.25
        elif age < 40:
            risk_score += 0.1
            
        # Add random noise
        risk_score += np.random.normal(0, 0.15)
        
        # Determine client quality based on risk score
        # Threshhold for high-risk credit behaviour
        is_bad_client = (risk_score > 0.45)
        
        # History length: 12 to 36 months
        history_length = np.random.randint(12, 37)
        
        for m in range(-history_length + 1, 1):
            if is_bad_client:
                # Delinquent clients will have higher chance of status 1, 2, 3, 4, 5
                status_probs = [0.45, 0.20, 0.10, 0.08, 0.05, 0.04, 0.04, 0.04]
            else:
                # Good clients will have status C, X or 0
                status_probs = [0.05, 0.70, 0.24, 0.01, 0.00, 0.00, 0.00, 0.00]
                
            status = np.random.choice(
                ['X', 'C', '0', '1', '2', '3', '4', '5'],
                p=status_probs
            )
            
            credit_rows.append({
                'ID': app_id,
                'MONTHS_BALANCE': m,
                'STATUS': status
            })
            
    credit_df = pd.DataFrame(credit_rows)
    
    # Create directories if they do not exist
    os.makedirs('data', exist_ok=True)
    
    # Save files
    app_df.to_csv('data/application_record.csv', index=False)
    credit_df.to_csv('data/credit_record.csv', index=False)
    print(f"Generated {num_applicants} applicant records in data/application_record.csv")
    print(f"Generated {len(credit_df)} credit history records in data/credit_record.csv")

if __name__ == '__main__':
    generate_synthetic_data()
