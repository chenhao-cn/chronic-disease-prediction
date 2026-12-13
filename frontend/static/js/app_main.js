const API_BASE = '/api';

function showMessage(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `message-toast ${type}`;
    toast.textContent = message;
    toast.style.cssText = 'position: fixed; top: 20px; right: 20px; padding: 15px 25px; border-radius: 8px; color: white; font-weight: bold; z-index: 9999; opacity: 0; transition: opacity 0.3s;';
    if (type === 'success') toast.style.backgroundColor = '#28a745';
    else if (type === 'error') toast.style.backgroundColor = '#dc3545';
    else toast.style.backgroundColor = '#17a2b8';
    document.body.appendChild(toast);
    
    setTimeout(() => { toast.style.opacity = '1'; }, 10);
    setTimeout(() => { toast.style.opacity = '0'; setTimeout(() => toast.remove(), 300); }, 3000);
}

async function checkHealth() {
    try {
        const response = await fetch(`${API_BASE}/health`);
        const data = await response.json();
        
        const sparkStatus = document.getElementById('spark-status');
        if (sparkStatus) {
            sparkStatus.textContent = data.spark_status === 'initialized' ? '已初始化' : '未初始化';
            sparkStatus.style.color = data.spark_status === 'initialized' ? '#28a745' : '#dc3545';
        }
    } catch (error) {
        console.error('健康检查失败:', error);
    }
}

async function generateSampleData() {
    const count = document.getElementById('sample-count')?.value || 1000;
    const btn = event.target;
    btn.disabled = true;
    btn.innerHTML = '<span style="display:inline-block;width:16px;height:16px;border:2px solid #fff;border-radius:50%;border-top-color:transparent;animation:spin 0.8s linear infinite;"></span> 生成中...';
    
    try {
        const response = await fetch(`${API_BASE}/data/generate-sample`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ n_samples: parseInt(count) })
        });
        
        const data = await response.json();
        
        if (data.error) {
            showMessage(data.error, 'error');
        } else {
            showMessage(`成功生成 ${count} 条数据`, 'success');
            const dataStatus = document.getElementById('data-status');
            if (dataStatus) {
                dataStatus.textContent = '已生成';
                dataStatus.style.color = '#28a745';
            }
            
            if (data.statistics) {
                const totalPatients = document.getElementById('total-patients');
                const highRisk = document.getElementById('high-risk-count');
                const mediumRisk = document.getElementById('medium-risk-count');
                const lowRisk = document.getElementById('low-risk-count');
                
                if (totalPatients) totalPatients.textContent = data.statistics.total_records;
                if (highRisk) highRisk.textContent = data.statistics.risk_distribution.high;
                if (mediumRisk) mediumRisk.textContent = data.statistics.risk_distribution.medium;
                if (lowRisk) lowRisk.textContent = data.statistics.risk_distribution.low;
            }
            
            setTimeout(loadAllCharts, 500);
        }
    } catch (error) {
        showMessage('生成数据失败: ' + error.message, 'error');
    } finally {
        btn.disabled = false;
        btn.textContent = '生成数据';
    }
}

async function trainModel() {
    const modelType = document.getElementById('model-type')?.value || 'random_forest';
    const btn = event.target;
    btn.disabled = true;
    btn.innerHTML = '<span style="display:inline-block;width:16px;height:16px;border:2px solid #fff;border-radius:50%;border-top-color:transparent;animation:spin 0.8s linear infinite;"></span> 训练中...';
    
    try {
        const response = await fetch(`${API_BASE}/model/train`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ model_type: modelType, data_path: 'data/sample_data.csv' })
        });
        
        const data = await response.json();
        
        if (data.error) {
            showMessage(data.error, 'error');
        } else {
            showMessage('模型训练完成', 'success');
            const modelStatus = document.getElementById('model-status');
            if (modelStatus) {
                modelStatus.textContent = '已训练';
                modelStatus.style.color = '#28a745';
            }
            
            setTimeout(loadFeatureImportance, 500);
        }
    } catch (error) {
        showMessage('训练失败: ' + error.message, 'error');
    } finally {
        btn.disabled = false;
        btn.textContent = '开始训练';
    }
}

async function loadVisualizationStats() {
    try {
        const response = await fetch(`${API_BASE}/visualization/statistics`);
        const data = await response.json();
        
        if (!data.error) {
            const totalPatients = document.getElementById('total-patients');
            const highRisk = document.getElementById('high-risk-count');
            const mediumRisk = document.getElementById('medium-risk-count');
            const lowRisk = document.getElementById('low-risk-count');
            
            if (totalPatients) totalPatients.textContent = data.total_patients || '-';
            if (highRisk) highRisk.textContent = data.high_risk_count || '-';
            if (mediumRisk) mediumRisk.textContent = data.medium_risk_count || '-';
            if (lowRisk) lowRisk.textContent = data.low_risk_count || '-';
        }
    } catch (error) {
        console.error('加载统计数据失败:', error);
    }
}

async function loadRiskDistributionChart() {
    try {
        const response = await fetch(`${API_BASE}/analysis/distribution`);
        const data = await response.json();
        
        if (data.error) return;
        
        const canvas = document.getElementById('risk-distribution-chart');
        if (!canvas) return;
        
        try {
            const existing = Chart.getChart(canvas);
            if (existing) existing.destroy();
        } catch (e) {}
        
        const ctx = canvas.getContext('2d');
        new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: ['低风险', '中风险', '高风险'],
                datasets: [{
                    data: [
                        data.risk_distribution?.['0'] || 0,
                        data.risk_distribution?.['1'] || 0,
                        data.risk_distribution?.['2'] || 0
                    ],
                    backgroundColor: ['#28a745', '#ffc107', '#dc3545'],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                plugins: { legend: { position: 'bottom' } }
            }
        });
    } catch (error) {
        console.error('加载风险分布图表失败:', error);
    }
}

async function loadAgeRiskChart() {
    try {
        const response = await fetch(`${API_BASE}/visualization/risk-trend`);
        const data = await response.json();
        
        if (data.error) return;
        
        const chartDom = document.getElementById('age-risk-chart');
        if (!chartDom) return;
        
        try {
            const chart = echarts.getInstanceByDom(chartDom);
            if (chart) chart.dispose();
        } catch (e) {}
        
        const myChart = echarts.init(chartDom);
        const option = {
            tooltip: { trigger: 'axis' },
            xAxis: { type: 'category', data: Object.keys(data.risk_by_age || {}) },
            yAxis: { type: 'value', name: '平均风险等级' },
            series: [{
                data: Object.values(data.risk_by_age || {}),
                type: 'bar',
                itemStyle: {
                    color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                        { offset: 0, color: '#667eea' },
                        { offset: 1, color: '#764ba2' }
                    ])
                }
            }]
        };
        myChart.setOption(option);
    } catch (error) {
        console.error('加载年龄风险图表失败:', error);
    }
}

async function loadFeatureImportance() {
    try {
        const response = await fetch(`${API_BASE}/analysis/feature-importance`);
        const data = await response.json();
        
        if (data.error) return;
        
        const chartDom = document.getElementById('feature-importance-chart');
        if (!chartDom) return;
        
        try {
            const chart = echarts.getInstanceByDom(chartDom);
            if (chart) chart.dispose();
        } catch (e) {}
        
        const myChart = echarts.init(chartDom);
        const importance = data.feature_importance || {};
        const sortedData = Object.entries(importance).sort((a, b) => b[1] - a[1]);
        
        const featureNames = {
            'age': '年龄', 'bmi': 'BMI', 'blood_pressure_systolic': '收缩压',
            'blood_pressure_diastolic': '舒张压', 'blood_glucose': '血糖',
            'cholesterol': '胆固醇', 'smoking': '吸烟', 'alcohol_consumption': '饮酒',
            'physical_activity': '运动', 'family_history': '家族病史',
            'diet_score': '饮食', 'stress_level': '压力', 'sleep_hours': '睡眠'
        };
        
        const option = {
            tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
            grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
            xAxis: { type: 'value', name: '重要性' },
            yAxis: { type: 'category', data: sortedData.map(d => featureNames[d[0]] || d[0]) },
            series: [{
                type: 'bar',
                data: sortedData.map(d => d[1]),
                itemStyle: {
                    color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
                        { offset: 0, color: '#667eea' },
                        { offset: 1, color: '#764ba2' }
                    ])
                },
                label: { show: true, position: 'right', formatter: '{c}' }
            }]
        };
        
        myChart.setOption(option);
    } catch (error) {
        console.error('加载特征重要性图表失败:', error);
    }
}

async function loadAllCharts() {
    await loadVisualizationStats();
    await loadRiskDistributionChart();
    await loadAgeRiskChart();
    await loadFeatureImportance();
}

document.addEventListener('DOMContentLoaded', function() {
    checkHealth();
    setTimeout(loadAllCharts, 200);
    setInterval(checkHealth, 30000);
});