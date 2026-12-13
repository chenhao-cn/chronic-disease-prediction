const API_BASE = '/api';

function showMessage(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `message-toast ${type}`;
    toast.textContent = message;
    toast.style.cssText = 'position: fixed; top: 80px; right: 20px; padding: 15px 25px; border-radius: 10px; color: white; font-weight: bold; z-index: 2000; animation: slideIn 0.3s ease;';
    if (type === 'success') toast.style.background = 'linear-gradient(135deg, #28a745 0%, #20c997 100%)';
    else if (type === 'error') toast.style.background = 'linear-gradient(135deg, #dc3545 0%, #c82333 100%)';
    else toast.style.background = 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)';
    document.body.appendChild(toast);
    
    setTimeout(() => { toast.style.opacity = '0'; toast.style.transition = 'opacity 0.3s'; setTimeout(() => toast.remove(), 300); }, 3000);
}

async function predictRisk() {
    const features = {
        age: parseInt(document.getElementById('age').value),
        gender: parseInt(document.getElementById('gender').value),
        bmi: parseFloat(document.getElementById('bmi').value),
        blood_pressure_systolic: parseInt(document.getElementById('bp-systolic').value),
        blood_pressure_diastolic: parseInt(document.getElementById('bp-diastolic').value),
        blood_glucose: parseFloat(document.getElementById('glucose').value),
        cholesterol: parseFloat(document.getElementById('cholesterol').value),
        smoking: document.getElementById('smoking').checked ? 1 : 0,
        alcohol_consumption: document.getElementById('alcohol').checked ? 1 : 0,
        physical_activity: parseInt(document.getElementById('physical-activity').value),
        family_history: document.getElementById('family-history').checked ? 1 : 0,
        diet_score: parseFloat(document.getElementById('diet-score').value),
        stress_level: parseInt(document.getElementById('stress-level').value),
        sleep_hours: parseFloat(document.getElementById('sleep-hours').value)
    };
    
    if (Object.values(features).some(v => v === null || v === undefined || v === '')) {
        showMessage('请填写所有必填字段', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/model/predict`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ features })
        });
        
        const data = await response.json();
        
        if (data.error) {
            showMessage(data.error, 'error');
        } else {
            displayResults(data);
            showMessage('预测完成', 'success');
        }
    } catch (error) {
        showMessage('预测失败: ' + error.message, 'error');
    }
}

function displayResults(data) {
    const resultPanel = document.getElementById('result-panel');
    resultPanel.style.display = 'block';
    
    const riskCircle = document.getElementById('risk-circle');
    const riskScore = document.getElementById('risk-score');
    const riskLevel = document.getElementById('risk-level');
    
    riskScore.textContent = data.risk_score;
    riskLevel.textContent = data.risk_category;
    
    riskCircle.className = 'risk-score-circle';
    if (data.risk_score < 30) {
        riskCircle.classList.add('low');
    } else if (data.risk_score < 60) {
        riskCircle.classList.add('medium');
    } else {
        riskCircle.classList.add('high');
    }
    
    const riskDetails = document.getElementById('risk-details');
    let detailsHtml = `
        <div class="indicator-item">
            <span class="indicator-name">综合风险评分</span>
            <span class="indicator-value">${data.risk_score}/100</span>
        </div>
        <div class="indicator-item">
            <span class="indicator-name">风险等级</span>
            <span class="indicator-value">${data.risk_category}</span>
        </div>
    `;
    
    if (data.ml_prediction) {
        detailsHtml += `
            <div class="indicator-item" style="grid-column: 1 / -1; background: #e8f5e9; border-left: 4px solid #4CAF50;">
                <span class="indicator-name" style="font-weight: bold;">机器学习预测结果</span>
                <span class="indicator-value" style="color: #4CAF50;">${data.ml_prediction.risk_category}</span>
            </div>
            <div class="indicator-item">
                <span class="indicator-name">低风险概率</span>
                <span class="indicator-value">${(data.ml_prediction.probabilities['低风险'] * 100).toFixed(1)}%</span>
            </div>
            <div class="indicator-item">
                <span class="indicator-name">中风险概率</span>
                <span class="indicator-value">${(data.ml_prediction.probabilities['中风险'] * 100).toFixed(1)}%</span>
            </div>
            <div class="indicator-item">
                <span class="indicator-name">高风险概率</span>
                <span class="indicator-value">${(data.ml_prediction.probabilities['高风险'] * 100).toFixed(1)}%</span>
            </div>
        `;
    }
    
    riskDetails.innerHTML = detailsHtml;
    
    const recommendationList = document.getElementById('recommendation-list');
    recommendationList.innerHTML = '';
    
    data.recommendations.forEach(rec => {
        const li = document.createElement('li');
        li.textContent = rec;
        recommendationList.appendChild(li);
    });
    
    const indicatorsGrid = document.getElementById('indicators-grid');
    indicatorsGrid.innerHTML = '';
    
    const indicators = [
        { name: '年龄风险', value: getAgeRisk(data.input_features.age) },
        { name: 'BMI风险', value: getBMIRisk(data.input_features.bmi) },
        { name: '血压风险', value: getBPRisk(data.input_features.blood_pressure_systolic) },
        { name: '血糖风险', value: getGlucoseRisk(data.input_features.blood_glucose) },
        { name: '胆固醇风险', value: getCholesterolRisk(data.input_features.cholesterol) },
        { name: '生活方式风险', value: getLifestyleRisk(data.input_features) }
    ];
    
    indicators.forEach(ind => {
        const div = document.createElement('div');
        div.className = 'indicator-item';
        div.innerHTML = `
            <span class="indicator-name">${ind.name}</span>
            <span class="indicator-value" style="color: ${getRiskColor(ind.value)}">${ind.value}</span>
        `;
        indicatorsGrid.appendChild(div);
    });
}

function getAgeRisk(age) {
    if (age > 60) return '高';
    if (age > 45) return '中';
    return '低';
}

function getBMIRisk(bmi) {
    if (bmi > 30) return '高';
    if (bmi > 25) return '中';
    return '低';
}

function getBPRisk(bp) {
    if (bp > 140) return '高';
    if (bp > 130) return '中';
    return '低';
}

function getGlucoseRisk(glucose) {
    if (glucose > 126) return '高';
    if (glucose > 100) return '中';
    return '低';
}

function getCholesterolRisk(cholesterol) {
    if (cholesterol > 240) return '高';
    if (cholesterol > 200) return '中';
    return '低';
}

function getLifestyleRisk(features) {
    let riskCount = 0;
    if (features.smoking === 1) riskCount++;
    if (features.alcohol_consumption === 1) riskCount++;
    if (features.physical_activity < 3) riskCount++;
    
    if (riskCount >= 2) return '高';
    if (riskCount === 1) return '中';
    return '低';
}

function getRiskColor(risk) {
    if (risk === '高') return '#dc3545';
    if (risk === '中') return '#ffc107';
    return '#28a745';
}

document.addEventListener('DOMContentLoaded', function() {
    console.log('预测页面已加载');
});