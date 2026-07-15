document.addEventListener('DOMContentLoaded', () => {
    // 1. Tab Management
    const navItems = document.querySelectorAll('.nav-item');
    const tabContents = document.querySelectorAll('.tab-content');
    const pageTitle = document.getElementById('page-title');
    const pageSubtitle = document.getElementById('page-subtitle');

    const tabMeta = {
        analyst: {
            title: "Automated Application Screening",
            subtitle: "Evaluate individual credit applications in real-time using ML classifiers."
        },
        compliance: {
            title: "Compliance & Risk Audit Panel",
            subtitle: "Monitor active portfolios, screen payment delinquencies, and trace regulatory compliance."
        },
        customer: {
            title: "Customer Eligibility Self-Check",
            subtitle: "Calculate credit card approval probability and receive optimization feedback."
        },
        dashboard: {
            title: "Model Performance Dashboard",
            subtitle: "Explore performance analytics, evaluation curves, and feature correlations."
        }
    };

    navItems.forEach(item => {
        item.addEventListener('click', () => {
            const tabId = item.getAttribute('data-tab');
            
            // Toggle nav active state
            navItems.forEach(nav => nav.classList.remove('active'));
            item.classList.add('active');

            // Toggle tab display
            tabContents.forEach(content => content.classList.remove('active'));
            document.getElementById(`tab-${tabId}`).classList.add('active');

            // Update Titles
            pageTitle.textContent = tabMeta[tabId].title;
            pageSubtitle.textContent = tabMeta[tabId].subtitle;

            // Trigger chart render if dashboard is loaded
            if (tabId === 'dashboard') {
                loadDashboardData();
            }
        });
    });

    // 2. Scenario 1: Analyst Form Submission
    const analystForm = document.getElementById('analyst-form');
    const analystResultCard = document.getElementById('analyst-result-card');
    const analystPlaceholder = document.getElementById('analyst-placeholder');
    const analystActualResult = document.getElementById('analyst-actual-result');

    analystForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        // Visual loading trigger
        analystResultCard.style.filter = 'blur(2px)';
        
        // Compile request payload
        const payload = {
            gender: document.getElementById('analyst-gender').value,
            income: parseFloat(document.getElementById('analyst-income').value),
            income_type: document.getElementById('analyst-income-type').value,
            education_type: document.getElementById('analyst-education').value,
            family_status: document.getElementById('analyst-family-status').value,
            housing_type: document.getElementById('analyst-housing').value,
            age: parseFloat(document.getElementById('analyst-age').value),
            employment_years: parseFloat(document.getElementById('analyst-employment').value),
            children: parseInt(document.getElementById('analyst-children').value),
            family_members: parseInt(document.getElementById('analyst-family-members').value),
            own_car: document.getElementById('analyst-own-car').checked ? 'Y' : 'N',
            own_realty: document.getElementById('analyst-own-realty').checked ? 'Y' : 'N',
            phone: document.getElementById('analyst-phone').checked ? 1 : 0,
            work_phone: document.getElementById('analyst-work-phone').checked ? 1 : 0,
            email: document.getElementById('analyst-email').checked ? 1 : 0,
            occupation_type: document.getElementById('analyst-occupation').value
        };

        try {
            const response = await fetch('/api/predict', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            const data = await response.json();

            // Display Results
            analystPlaceholder.classList.add('hidden');
            analystActualResult.classList.remove('hidden');

            const badge = document.getElementById('analyst-decision-badge');
            badge.textContent = data.status;
            badge.className = 'decision-badge'; // Reset class
            
            if (data.approved === 1) {
                badge.classList.add('approved');
            } else {
                badge.classList.add('rejected');
            }

            document.getElementById('analyst-probability').textContent = `${data.probability}%`;
            document.getElementById('analyst-risk-score').textContent = `${data.risk_score}%`;
            document.getElementById('analyst-engine').textContent = `${data.model_type}`;

            // Update gauge bar (Approval Probability)
            const gauge = document.getElementById('analyst-gauge-bar');
            gauge.style.width = `${data.probability}%`;

            // Render risk factors
            const factorsList = document.getElementById('analyst-risk-factors');
            factorsList.innerHTML = ''; // Clear

            if (data.risk_factors && data.risk_factors.length > 0) {
                data.risk_factors.forEach(factor => {
                    const li = document.createElement('li');
                    li.textContent = factor;
                    factorsList.appendChild(li);
                });
            } else {
                const li = document.createElement('li');
                li.className = 'clean';
                li.innerHTML = '<i class="fa-solid fa-circle-check"></i> Profile is fully compliant. No adverse markers detected.';
                factorsList.appendChild(li);
            }

        } catch (err) {
            console.error('Error fetching prediction:', err);
            alert('Failed to connect to backend api server.');
        } finally {
            analystResultCard.style.filter = 'none';
        }
    });

    // 3. Scenario 2: Compliance Screener
    const complianceForm = document.getElementById('compliance-form');
    const complianceTableBody = document.querySelector('#compliance-table tbody');
    const btnLoadBatch = document.getElementById('btn-load-batch');

    complianceForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        const name = document.getElementById('comp-name').value;
        const income = parseFloat(document.getElementById('comp-income').value);
        const employed = parseFloat(document.getElementById('comp-employed').value);
        const education = document.getElementById('comp-education').value;
        const hasPastDue = document.getElementById('comp-past-due').value;

        // Compile payload
        const payload = {
            income: income,
            employment_years: employed,
            education_type: education,
            has_past_due: hasPastDue,
            compliance_strict: true // strict validation rule active
        };

        try {
            const response = await fetch('/api/predict', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            const data = await response.json();

            // Create compliance log entry row
            const tr = document.createElement('tr');
            const appID = Math.floor(5000000 + Math.random() * 100000);
            
            const isDelinquent = hasPastDue === 'Y';
            
            tr.innerHTML = `
                <td>#${appID}</td>
                <td>${name}</td>
                <td>$${income.toLocaleString()}</td>
                <td>
                    <span class="status-pill ${isDelinquent ? 'status-red' : 'status-green'}">
                        ${isDelinquent ? '30+ Days Overdue' : 'Compliant History'}
                    </span>
                </td>
                <td>
                    <span class="badge ${data.approved === 1 ? 'badge-green' : 'badge-red'}">
                        ${data.approved === 1 ? 'Compliant' : 'Ineligible'}
                    </span>
                </td>
                <td>
                    <span class="decision-text ${data.approved === 1 ? 'approve-text' : 'reject-text'}">
                        ${data.status}
                    </span>
                </td>
            `;

            if (data.approved === 0) {
                tr.classList.add('high-risk-row');
            }

            // Prepend to audit log table
            complianceTableBody.insertBefore(tr, complianceTableBody.firstChild);
            complianceForm.reset();
            document.getElementById('comp-name').value = "Simulated Applicant";
        } catch (err) {
            console.error('Compliance screening failed:', err);
        }
    });

    // Load mock sample batch compliance entries
    const sampleComplianceList = [
        { id: 5013342, name: 'Albert Flores', income: 145000, history: 'Clean record', statusClass: 'status-green', badgeClass: 'badge-green', label: 'Compliant', decision: 'Approved', decClass: 'approve-text', highRisk: false },
        { id: 5029987, name: 'Kathryn Murphy', income: 62000, history: '150+ days overdue', statusClass: 'status-red', badgeClass: 'badge-red', label: 'Ineligible', decision: 'Rejected', decClass: 'reject-text', highRisk: true },
        { id: 5041124, name: 'Floyd Miles', income: 320000, history: 'Clean record', statusClass: 'status-green', badgeClass: 'badge-green', label: 'Compliant', decision: 'Approved', decClass: 'approve-text', highRisk: false },
        { id: 5064432, name: 'Marvin McKinney', income: 85000, history: '90-119d overdue', statusClass: 'status-red', badgeClass: 'badge-red', label: 'Ineligible', decision: 'Rejected', decClass: 'reject-text', highRisk: true }
    ];

    btnLoadBatch.addEventListener('click', () => {
        sampleComplianceList.forEach(item => {
            // Check if already in table
            if (document.getElementById(`comp-row-${item.id}`)) return;

            const tr = document.createElement('tr');
            tr.id = `comp-row-${item.id}`;
            if (item.highRisk) tr.className = 'high-risk-row';

            tr.innerHTML = `
                <td>#${item.id}</td>
                <td>${item.name}</td>
                <td>$${item.income.toLocaleString()}</td>
                <td><span class="status-pill ${item.statusClass}">${item.history}</span></td>
                <td><span class="badge ${item.badgeClass}">${item.label}</span></td>
                <td><span class="decision-text ${item.decClass}">${item.decision}</span></td>
            `;
            complianceTableBody.appendChild(tr);
        });
        btnLoadBatch.disabled = true;
        btnLoadBatch.textContent = "Batch Queue Preloaded";
    });

    // 4. Scenario 4: Customer Self-Check Form
    const customerForm = document.getElementById('customer-form');
    const customerResult = document.getElementById('customer-result');
    const custProbNumber = document.getElementById('cust-prob-number');
    const custDecisionHeading = document.getElementById('cust-decision-heading');
    const custDecisionMessage = document.getElementById('cust-decision-message');
    const custTips = document.getElementById('cust-tips');

    customerForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        const payload = {
            income: parseFloat(document.getElementById('cust-income').value),
            employment_years: parseFloat(document.getElementById('cust-employed').value),
            education_type: document.getElementById('cust-education').value,
            age: parseFloat(document.getElementById('cust-age').value),
            housing_type: document.getElementById('cust-housing').value,
            family_members: parseInt(document.getElementById('cust-family').value),
            own_car: document.getElementById('cust-own-car').checked ? 'Y' : 'N',
            own_realty: document.getElementById('cust-own-realty').checked ? 'Y' : 'N',
            children: 0 // Default to 0 for simplicity
        };

        try {
            const response = await fetch('/api/predict', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            const data = await response.json();

            // Reveal Result UI
            customerResult.classList.remove('hidden');

            const prob = data.probability;
            custProbNumber.textContent = `${prob}%`;

            // Draw circular progress circle conic-gradient dynamically
            const circle = document.querySelector('.score-circle');
            circle.style.background = `radial-gradient(rgba(20, 18, 43, 0.9) 62%, transparent 63%), conic-gradient(var(--primary-color) 0% ${prob}%, rgba(255,255,255,0.06) ${prob}% 100%)`;

            // Custom decision messages
            custTips.innerHTML = ''; // clear tips
            if (prob >= 80) {
                custDecisionHeading.textContent = "Excellent Match!";
                custDecisionHeading.style.color = 'var(--approve-color)';
                custDecisionMessage.textContent = "Your profile shows extremely strong indicators. The predictive models classify you as a low-risk client with very high probability of immediate card approval.";
                
                const tips = [
                    "Your profile is optimal. Apply directly using premium cards with rich reward packages.",
                    "Ensure you keep employment stability documentation handy to secure higher credit limits."
                ];
                tips.forEach(t => custTips.innerHTML += `<li>${t}</li>`);
            } else if (prob >= 50) {
                custDecisionHeading.textContent = "Good Approval Potential";
                custDecisionHeading.style.color = 'var(--warning-color)';
                custDecisionMessage.textContent = "You meet all general bank guidelines, though some parameters (like income ratio or employment length) show moderate variance. Approval probability is positive.";
                
                const tips = [
                    "Consider applying for standard cards with lower limits initially to guarantee approval.",
                    "If possible, listing co-borrower assets or showing longer current employment duration will secure approval."
                ];
                tips.forEach(t => custTips.innerHTML += `<li>${t}</li>`);
            } else {
                custDecisionHeading.textContent = "High Credit Risk Assessment";
                custDecisionHeading.style.color = 'var(--reject-color)';
                custDecisionMessage.textContent = "Our models predict a higher risk threshold for this specific configuration. Formal credit card applications under these details may be rejected.";
                
                const tips = [
                    "Improve eligibility by boosting your recorded annual income or reducing outstanding balances.",
                    "Avoid submitting multiple consecutive applications as excessive inquiry volume raises risk flags.",
                    "Wait until your continuous employment duration crosses the 1-year threshold before applying."
                ];
                tips.forEach(t => custTips.innerHTML += `<li>${t}</li>`);
            }

        } catch (err) {
            console.error('Customer self check failed:', err);
        }
    });

    // 5. Scenario 5: Model Dashboard Data Loading & Charts
    let comparisonChartInstance = null;
    let importanceChartInstance = null;

    async function loadDashboardData() {
        try {
            const response = await fetch('/api/metrics');
            const data = await response.json();

            // Set Header Stat Cards
            document.getElementById('dash-best-model').textContent = data.best_model || 'Random Forest';
            
            // Fetch stats from best model
            const bestName = data.best_model.includes('Demo') ? 'Random Forest' : data.best_model;
            const modelStats = data.metrics[bestName] || data.metrics['Random Forest'];
            
            document.getElementById('dash-accuracy').textContent = `${(modelStats.accuracy * 100).toFixed(1)}%`;
            document.getElementById('dash-auc').textContent = modelStats.auc.toFixed(3);
            document.getElementById('dash-f1').textContent = modelStats.f1.toFixed(3);

            // Update Confusion Matrix
            if (modelStats.cm) {
                document.getElementById('cm-tn').innerHTML = `${modelStats.cm[0][0]}<br><span class="cm-desc">True Negative (Approve)</span>`;
                document.getElementById('cm-fp').innerHTML = `${modelStats.cm[0][1]}<br><span class="cm-desc">False Positive (Risk)</span>`;
                document.getElementById('cm-fn').innerHTML = `${modelStats.cm[1][0]}<br><span class="cm-desc">False Negative (Leakage)</span>`;
                document.getElementById('cm-tp').innerHTML = `${modelStats.cm[1][1]}<br><span class="cm-desc">True Positive (Reject)</span>`;
            }

            // Render Chart 1: Model Comparison
            renderComparisonChart(data.metrics);

            // Render Chart 2: Feature Importance
            renderFeatureImportanceChart(data.feature_importances);

        } catch (err) {
            console.error('Error loading dashboard statistics:', err);
        }
    }

    function renderComparisonChart(metrics) {
        const ctx = document.getElementById('modelComparisonChart').getContext('2d');
        
        // Destory previous instance if exists to reload cleanly
        if (comparisonChartInstance) {
            comparisonChartInstance.destroy();
        }

        const models = Object.keys(metrics);
        const accuracyData = models.map(m => metrics[m].accuracy);
        const f1Data = models.map(m => metrics[m].f1);
        const aucData = models.map(m => metrics[m].auc);

        comparisonChartInstance = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: models,
                datasets: [
                    {
                        label: 'Accuracy',
                        data: accuracyData,
                        backgroundColor: 'rgba(99, 102, 241, 0.65)',
                        borderColor: '#6366f1',
                        borderWidth: 1,
                        borderRadius: 6
                    },
                    {
                        label: 'F1-Score',
                        data: f1Data,
                        backgroundColor: 'rgba(139, 92, 246, 0.65)',
                        borderColor: '#8b5cf6',
                        borderWidth: 1,
                        borderRadius: 6
                    },
                    {
                        label: 'ROC-AUC',
                        data: aucData,
                        backgroundColor: 'rgba(59, 130, 246, 0.65)',
                        borderColor: '#3b82f6',
                        borderWidth: 1,
                        borderRadius: 6
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        labels: { color: '#9ca3af', font: { family: 'Inter' } }
                    }
                },
                scales: {
                    y: {
                        grid: { color: 'rgba(255, 255, 255, 0.05)' },
                        ticks: { color: '#9ca3af' },
                        min: 0.4,
                        max: 1.0
                    },
                    x: {
                        grid: { display: false },
                        ticks: { color: '#9ca3af' }
                    }
                }
            }
        });
    }

    function renderFeatureImportanceChart(importances) {
        const ctx = document.getElementById('featureImportanceChart').getContext('2d');

        if (importanceChartInstance) {
            importanceChartInstance.destroy();
        }

        // Limit importances to top 7 for visual elegance in dashboard
        const topFeatures = importances.slice(0, 7);
        const labels = topFeatures.map(item => {
            // Clean up labels for presentation
            return item.feature
                .replace('NAME_EDUCATION_TYPE_', '')
                .replace('OCCUPATION_TYPE_', '')
                .replace('AMT_INCOME_TOTAL', 'Annual Income')
                .replace('YEARS_EMPLOYED', 'Employment Duration')
                .replace('AGE_YEARS', 'Applicant Age')
                .replace('CNT_FAM_MEMBERS', 'Family Size');
        });
        const weights = topFeatures.map(item => item.importance);

        importanceChartInstance = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Feature Weight',
                    data: weights,
                    backgroundColor: 'rgba(139, 92, 246, 0.7)',
                    hoverBackgroundColor: '#8b5cf6',
                    borderColor: '#8b5cf6',
                    borderWidth: 1,
                    borderRadius: 6,
                    barThickness: 16
                }]
            },
            options: {
                indexAxis: 'y', // horizontal bar chart
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    x: {
                        grid: { color: 'rgba(255, 255, 255, 0.05)' },
                        ticks: { color: '#9ca3af' }
                    },
                    y: {
                        grid: { display: false },
                        ticks: { color: '#9ca3af', font: { family: 'Inter', size: 10 } }
                    }
                }
            }
        });
    }

    // 6. Ping Backend to verify active status
    async function checkBackendConnection() {
        const statusText = document.getElementById('backend-status');
        try {
            const response = await fetch('/api/metrics');
            if (response.ok) {
                const data = await response.json();
                if (data.best_model.includes('Demo') || data.best_model.includes('Node.js')) {
                    statusText.textContent = "Simulation Mode Active";
                    statusText.style.color = '#f59e0b';
                } else {
                    statusText.textContent = `Active Engine: ${data.best_model}`;
                    statusText.style.color = '#10b981';
                }
            } else {
                statusText.textContent = "API Status Error";
                statusText.style.color = '#ef4444';
            }
        } catch (err) {
            statusText.textContent = "Offline/Mock Mode";
            statusText.style.color = '#9ca3af';
        }
    }

    // Init Pings
    checkBackendConnection();
});
