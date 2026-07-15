const http = require('http');
const fs = require('fs');
const path = require('path');

const PORT = 5000;
const STATIC_DIR = path.join(__dirname, 'static');
const METADATA_PATH = path.join(__dirname, 'models', 'metadata.json');

// Helper to send JSON responses
function sendJSON(res, data, status = 200) {
    res.writeHead(status, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify(data));
}

// Fallback metrics if metadata.json isn't generated yet
function getMockMetadata() {
    return {
        'best_model': 'Random Forest (Demo)',
        'metrics': {
            'Logistic Regression': { 'accuracy': 0.812, 'precision': 0.725, 'recall': 0.512, 'f1': 0.600, 'auc': 0.824, 'cm': [[152, 11], [23, 24]] },
            'Decision Tree': { 'accuracy': 0.835, 'precision': 0.763, 'recall': 0.617, 'f1': 0.682, 'auc': 0.841, 'cm': [[148, 15], [18, 29]] },
            'Random Forest': { 'accuracy': 0.871, 'precision': 0.814, 'recall': 0.745, 'f1': 0.778, 'auc': 0.908, 'cm': [[155, 8], [12, 35]] },
            'XGBoost': { 'accuracy': 0.866, 'precision': 0.805, 'recall': 0.732, 'f1': 0.767, 'auc': 0.899, 'cm': [[154, 9], [13, 34]] }
        },
        'feature_importances': [
            { 'feature': 'YEARS_EMPLOYED', 'importance': 0.285 },
            { 'feature': 'AMT_INCOME_TOTAL', 'importance': 0.214 },
            { 'feature': 'AGE_YEARS', 'importance': 0.162 },
            { 'feature': 'NAME_EDUCATION_TYPE_Higher education', 'importance': 0.095 },
            { 'feature': 'OCCUPATION_TYPE_Laborers', 'importance': 0.052 },
            { 'feature': 'CNT_FAM_MEMBERS', 'importance': 0.048 },
            { 'feature': 'CODE_GENDER_M', 'importance': 0.041 },
            { 'feature': 'FLAG_OWN_CAR_Y', 'importance': 0.038 },
            { 'feature': 'FLAG_OWN_REALTY_Y', 'importance': 0.035 },
            { 'feature': 'CNT_CHILDREN', 'importance': 0.030 }
        ],
        'roc_curves': {}
    };
}

// Prediction simulation engine (rule-based)
function simulatePrediction(data) {
    const income = parseFloat(data.income || 150000);
    const yearsEmployed = parseFloat(data.employment_years || 2.5);
    const age = parseFloat(data.age || 35);
    const education = data.education_type || 'Secondary / secondary special';
    const hasPastDue = data.has_past_due === 'Y';
    const isPensioner = data.income_type === 'Pensioner';
    const complianceStrict = data.compliance_strict === true || data.compliance_strict === 'true';

    let score = 40.0; // Base score out of 100 (higher is better/approved)

    // Income factor
    if (income > 250000) score += 25;
    else if (income > 150000) score += 15;
    else if (income > 80000) score += 8;

    // Employment factor
    if (isPensioner) {
        score += 8;
    } else {
        if (yearsEmployed > 5) score += 20;
        else if (yearsEmployed > 2) score += 12;
        else if (yearsEmployed > 0.5) score += 5;
    }

    // Age factor
    if (age > 25) score += 10;
    
    // Education factor
    if (education.includes('Higher education') || education.includes('Academic degree')) {
        score += 15;
    }

    // Calculate probability of being "bad" (delinquent)
    let probBad = Math.max(0.02, Math.min(0.98, 1.0 - (score / 100.0)));
    let pred = probBad > 0.4 ? 1 : 0;

    let approvalStatus = pred === 0 ? "Approved" : "Rejected";
    let approvalProbability = (1.0 - probBad) * 100;

    // Analyze Risk Factors
    const riskFactors = [];
    if (yearsEmployed < 1.0 && !isPensioner) {
        riskFactors.push("Short employment duration (less than 1 year)");
    }
    if (income < 90000) {
        riskFactors.push("Low overall annual income bracket");
    }
    if (age < 26) {
        riskFactors.push("Young applicant profile (under 26 years)");
    }

    if (hasPastDue) {
        riskFactors.push("History of past-due credit accounts");
        if (complianceStrict) {
            approvalStatus = "Rejected";
            approvalProbability = Math.random() * 8 + 2; // 2% to 10% probability of approval
            pred = 1;
            probBad = 1.0 - (approvalProbability / 100);
            riskFactors.push("Compliance flag: Active past-due loan records detected");
        }
    }

    return {
        status: approvalStatus,
        approved: pred === 0 ? 1 : 0,
        probability: Math.round(approvalProbability * 10) / 10,
        risk_score: Math.round(probBad * 100 * 10) / 10,
        model_type: "Heuristic Mock Engine (Node.js)",
        risk_factors: riskFactors
    };
}

// Request handler
const server = http.createServer((req, res) => {
    console.log(`${req.method} ${req.url}`);

    // Parse API Routes
    if (req.url === '/api/metrics' && req.method === 'GET') {
        if (fs.existsSync(METADATA_PATH)) {
            fs.readFile(METADATA_PATH, 'utf8', (err, data) => {
                if (err) {
                    sendJSON(res, getMockMetadata());
                } else {
                    try {
                        sendJSON(res, JSON.parse(data));
                    } catch (e) {
                        sendJSON(res, getMockMetadata());
                    }
                }
            });
        } else {
            sendJSON(res, getMockMetadata());
        }
        return;
    }

    if (req.url === '/api/predict' && req.method === 'POST') {
        let body = '';
        req.on('data', chunk => {
            body += chunk.toString();
        });
        req.on('end', () => {
            try {
                const data = JSON.parse(body);
                const result = simulatePrediction(data);
                sendJSON(res, result);
            } catch (err) {
                sendJSON(res, { error: 'Invalid JSON payload' }, 400);
            }
        });
        return;
    }

    // Serve Static Files
    let filePath = req.url === '/' ? '/index.html' : req.url;
    // Strip query parameters
    filePath = filePath.split('?')[0];
    
    const absolutePath = path.join(STATIC_DIR, filePath);
    
    // Safety check to prevent Directory Traversal
    if (!absolutePath.startsWith(STATIC_DIR)) {
        res.writeHead(403, { 'Content-Type': 'text/plain' });
        res.end('Access Denied');
        return;
    }

    // Content-Type mapping
    const ext = path.extname(absolutePath).toLowerCase();
    const mimeTypes = {
        '.html': 'text/html',
        '.css': 'text/css',
        '.js': 'application/javascript',
        '.json': 'application/json',
        '.png': 'image/png',
        '.jpg': 'image/jpeg',
        '.svg': 'image/svg+xml',
        '.ico': 'image/x-icon'
    };
    
    const contentType = mimeTypes[ext] || 'application/octet-stream';

    fs.exists(absolutePath, (exists) => {
        if (!exists) {
            res.writeHead(404, { 'Content-Type': 'text/plain' });
            res.end('404 Not Found');
            return;
        }

        fs.readFile(absolutePath, (err, content) => {
            if (err) {
                res.writeHead(500, { 'Content-Type': 'text/plain' });
                res.end('Internal Server Error');
            } else {
                res.writeHead(200, { 'Content-Type': contentType });
                res.end(content);
            }
        });
    });
});

// Start Server
server.listen(PORT, () => {
    console.log(`=======================================================`);
    console.log(`Mock Web Server running at http://localhost:${PORT}`);
    console.log(`Press Ctrl+C to terminate`);
    console.log(`=======================================================`);
});
