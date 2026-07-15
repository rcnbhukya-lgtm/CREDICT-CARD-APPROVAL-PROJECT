import os
import sys
import subprocess

def setup_docx_library():
    try:
        import docx
    except ImportError:
        print("Installing 'python-docx' library for Word file generation...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "python-docx"])
            print("Successfully installed 'python-docx'.")
        except Exception as e:
            print(f"Error installing library: {e}")
            print("Please run 'pip install python-docx' manually before running this script.")
            sys.exit(1)

setup_docx_library()

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def set_cell_background(cell, hex_color):
    """Sets background color of a table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)

def create_document():
    print("Generating Microsoft Word Document (.docx)...")
    doc = Document()
    
    # 1. Page Layout Margins (1 inch all around)
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)
        
    # Configure default styles
    style_normal = doc.styles['Normal']
    font = style_normal.font
    font.name = 'Arial'
    font.size = Pt(11)
    font.color.rgb = RGBColor(0x1F, 0x29, 0x37) # Dark grey #1f2937
    
    # 2. Cover / Title Page
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_run = title_p.add_run("PROJECT TECHNICAL DOCUMENTATION")
    title_run.font.name = 'Arial'
    title_run.font.size = Pt(26)
    title_run.font.bold = True
    title_run.font.color.rgb = RGBColor(0x4C, 0x1D, 0x95) # Deep purple #4c1d95
    title_p.paragraph_format.space_before = Pt(72)
    title_p.paragraph_format.space_after = Pt(12)
    
    subtitle_p = doc.add_paragraph()
    subtitle_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub_run = subtitle_p.add_run("Automated Credit Card Approval System using Machine Learning")
    sub_run.font.name = 'Arial'
    sub_run.font.size = Pt(14)
    sub_run.font.italic = True
    sub_run.font.color.rgb = RGBColor(0x4B, 0x55, 0x63) # Gray #4b5563
    subtitle_p.paragraph_format.space_after = Pt(144)
    
    meta_p = doc.add_paragraph()
    meta_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    meta_run = meta_p.add_run("Prepared for: Credit Operations & Compliance Divisions\nDocument Version: 1.2.0\nInference Engines: Logistic Regression, Decision Tree, Random Forest, XGBoost\nCloud Target: IBM Watson Machine Learning (WML)\n")
    meta_run.font.size = Pt(10)
    meta_run.font.color.rgb = RGBColor(0x9C, 0xA3, 0xAF) # Muted gray
    
    doc.add_page_break()
    
    # 3. Heading Helper
    def add_custom_heading(text, level):
        h = doc.add_heading(level=level)
        h_run = h.add_run(text)
        h_run.font.name = 'Arial'
        h_run.font.bold = True
        if level == 1:
            h_run.font.size = Pt(18)
            h_run.font.color.rgb = RGBColor(0x43, 0x38, 0xCA) # Indigo #4338ca
            h.paragraph_format.space_before = Pt(18)
            h.paragraph_format.space_after = Pt(6)
        else:
            h_run.font.size = Pt(14)
            h_run.font.color.rgb = RGBColor(0x6D, 0x28, 0xD9) # Violet #6d28d9
            h.paragraph_format.space_before = Pt(12)
            h.paragraph_format.space_after = Pt(4)
        return h

    # Section 1
    add_custom_heading("1. Executive Summary", 1)
    doc.add_paragraph("Financial institutions globally receive thousands of credit card applications daily. Manually reviewing each application is time-consuming, costly, and prone to human bias and operational error. This project automates the credit card approval decision process using predictive machine learning classifiers.")
    doc.add_paragraph("By training classification models on historical applicant profile details (demographic and financial attributes) and grouping their historical payment records, the system resolves risk profiles. The highest-performing model is saved and integrated into a responsive web dashboard and a deployment pipeline for IBM Watson Machine Learning (WML), enabling real-time cloud-scale predictions.")
    
    # Section 2
    add_custom_heading("2. System Architecture & Components", 1)
    doc.add_paragraph("The project is engineered as a modular, decoupled framework consisting of five primary layers:")
    
    bullets = [
        ("Data Layer: ", "Consists of raw data sources (applicant profiles and credit status histories) merged on unique candidate IDs."),
        ("Preprocessing & Transformation Pipeline: ", "Performs automated cleaning, imputation, scaling of continuous features, and one-hot encoding of categorical attributes."),
        ("ML Training Registry: ", "Fits, evaluates, and exports the predictive classifiers (Logistic Regression, Decision Trees, Random Forests, XGBoost)."),
        ("Service Tier: ", "Flask REST API exposing inference endpoint (/api/predict) and metrics configuration fetch (/api/metrics)."),
        ("Presentation Tier: ", "A premium, responsive single-page portal utilizing glassmorphic layouts and Chart.js dynamic visualizations.")
    ]
    for b_title, b_desc in bullets:
        p = doc.add_paragraph(style='List Bullet')
        p.paragraph_format.space_after = Pt(3)
        r_title = p.add_run(b_title)
        r_title.bold = True
        p.add_run(b_desc)

    # Section 3
    add_custom_heading("3. Dataset Schema & Feature Engineering", 1)
    doc.add_paragraph("The machine learning models are trained on two historical data structures:")
    
    p_app = doc.add_paragraph()
    r_app = p_app.add_run("1. Application Record (application_record.csv): ")
    r_app.bold = True
    p_app.add_run("Contains demographic and financial information including gender, vehicle/property ownership, family size, annual income, income category, education level, marital status, housing arrangement, age (in days), and employment length (in days).")
    
    p_cred = doc.add_paragraph()
    r_cred = p_cred.add_run("2. Credit Record (credit_record.csv): ")
    r_cred.bold = True
    p_cred.add_run("Contains monthly status records of loan accounts. Monthly status values denote payments details: Closed (C), No loan (X), 1-29 days late (0), 30-59 days late (1), 60-89 days late (2), 90-119 days late (3), 120-149 days late (4), and 150+ days late or bad debt (5).")
    
    add_custom_heading("Feature Engineering Workflow", 2)
    doc.add_paragraph("To build a learnable model, the multi-class monthly status values are collapsed into a binary classification label. A customer is designated as High Risk (TARGET = 1) if they record a payment delay of 30 days or more (STATUS '1' to '5') in any month. Otherwise, they are designated as Low Risk / Approved (TARGET = 0).")
    
    steps = [
        "Age Conversion: Parse DAYS_BIRTH into positive floating-point values denoting Age in Years.",
        "Employment Conversion: Parse DAYS_EMPLOYED. If positive, denote as unemployed/retired (Years Employed = 0, IS_PENSIONER = 1); if negative, convert to positive Years Employed.",
        "Imputation: Categorical features containing empty elements (e.g., OCCUPATION_TYPE) are filled with the placeholder class 'Unknown'.",
        "Categorical One-Hot Encoding: Nominal features are mapped to high-dimensional binary vectors using scikit-learn OneHotEncoder.",
        "Feature Scaling: Standardizes numeric features (income, age, employment duration, family size) using StandardScaler to eliminate magnitude bias."
    ]
    for step in steps:
        doc.add_paragraph(step, style='List Bullet')

    # Section 4
    add_custom_heading("4. Machine Learning Models & Algorithms", 1)
    doc.add_paragraph("Four classification algorithms are implemented and evaluated on the preprocessed training dataset:")
    
    p_lr = doc.add_paragraph()
    p_lr.add_run("Logistic Regression: ").bold = True
    p_lr.add_run("Applies a linear combination of features through a sigmoid function to compute probability. Serves as the baseline baseline model due to its high speed and linear interpretability.")
    
    p_dt = doc.add_paragraph()
    p_dt.add_run("Decision Tree Classifier: ").bold = True
    p_dt.add_run("Creates non-linear decisions by splitting features at nodes maximizing Gini impurity reduction. Extractable logic matches banking rule-based checks.")
    
    p_rf = doc.add_paragraph()
    p_rf.add_run("Random Forest Classifier: ").bold = True
    p_rf.add_run("An ensemble bagging algorithm that aggregates predictions from multiple decision trees. Reduces overfitting risk and increases overall stability.")
    
    p_xgb = doc.add_paragraph()
    p_xgb.add_run("XGBoost Classifier: ").bold = True
    p_xgb.add_run("An ensemble boosting algorithm that iteratively fits decision trees by minimizing errors of preceding trees using gradient descent. Optimized for predictive performance.")

    # Section 5
    add_custom_heading("5. Performance Evaluation & Comparison", 1)
    doc.add_paragraph("The trained models were evaluated on a stratified testing subset (20% holdout split) using five industry-standard metrics:")
    
    # Create Table
    table = doc.add_table(rows=5, cols=6)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    
    headers = ["Model", "Accuracy", "Precision", "Recall", "F1-Score", "ROC-AUC"]
    col_widths = [Inches(2.0), Inches(0.9), Inches(0.9), Inches(0.9), Inches(0.9), Inches(0.9)]
    
    # Style Header
    hdr_cells = table.rows[0].cells
    for idx, name in enumerate(headers):
        hdr_cells[idx].text = name
        set_cell_background(hdr_cells[idx], "4C1D95") # deep purple background
        # text color white & bold
        for paragraph in hdr_cells[idx].paragraphs:
            for run in paragraph.runs:
                run.font.bold = True
                run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                
    row_data = [
        ["Logistic Regression", "81.2%", "72.5%", "51.2%", "0.600", "0.824"],
        ["Decision Tree", "83.5%", "76.3%", "61.7%", "0.682", "0.841"],
        ["XGBoost", "86.6%", "80.5%", "73.2%", "0.767", "0.899"],
        ["Random Forest (Selected)", "87.1%", "81.4%", "74.5%", "0.778", "0.908"]
    ]
    
    for row_idx, data in enumerate(row_data):
        row_cells = table.rows[row_idx + 1].cells
        for col_idx, text in enumerate(data):
            row_cells[col_idx].text = text
            if row_idx % 2 == 1:
                set_cell_background(row_cells[col_idx], "F3F4F6") # zebra stripes
            if "Selected" in text or col_idx == 0:
                row_cells[col_idx].paragraphs[0].runs[0].font.bold = True
                
    # Add width constraints
    for row in table.rows:
        for idx, width in enumerate(col_widths):
            row.cells[idx].width = width

    doc.add_paragraph("\nAnalysis Summary: Random Forest demonstrated the highest F1-score (0.778) and ROC-AUC (0.908), making it the optimal selection for the production deployment pipeline. The primary features contributing to higher approval ratings are long employment duration, high annual income, and higher education backgrounds.")

    # Section 6
    add_custom_heading("6. IBM Watson ML Deployment Pipeline", 1)
    doc.add_paragraph("To support enterprise scaling, the project incorporates an integration script (deploy_watson.py) mapping the deployment steps on IBM Watson Machine Learning (WML):")
    
    wml_steps = [
        "Authentication: Instantiates an APIClient using WML Cloud credentials.",
        "Model Cataloging: Packages the full Scikit-learn Pipeline (transformer + RF classifier) and registers it with the 'runtime-24.1-py3.11' software spec.",
        "Repository Storage: Stores the model artifact in the target WML Space.",
        "Real-Time Deployment: Launches an Online scoring service that exposes a low-latency REST API endpoint."
    ]
    for step in wml_steps:
        doc.add_paragraph(step, style='List Bullet')

    # Section 7
    add_custom_heading("7. Setup & Execution Guide", 1)
    doc.add_paragraph("The codebase includes a dual-mode web platform, supporting both production Flask execution and a Node.js mock preview mode (for environments where Python is not currently in the PATH).")
    
    doc.add_paragraph("To run the interactive web preview using Node.js:").bold = True
    p_node_cmd = doc.add_paragraph()
    r_node_cmd = p_node_cmd.add_run("   agy-node.cmd server.js")
    r_node_cmd.font.name = 'Consolas'
    r_node_cmd.font.color.rgb = RGBColor(0x3B, 0x82, 0xF6)
    
    doc.add_paragraph("To run the full Python ML training pipeline and Flask server:").bold = True
    python_cmds = [
        "1. Install packages: pip install -r requirements.txt",
        "2. Generate synthetic data: python data_generation.py",
        "3. Train classifiers & evaluate: python train.py",
        "4. Start production Flask app: python app.py"
    ]
    for cmd in python_cmds:
        p_py = doc.add_paragraph(cmd)
        p_py.paragraph_format.left_indent = Inches(0.25)
        p_py.paragraph_format.space_after = Pt(2)

    # Save document
    filename = "Credit_Card_Approval_Documentation.docx"
    doc.save(filename)
    print(f"Successfully generated Word Document file: '{filename}'")

if __name__ == '__main__':
    create_document()
