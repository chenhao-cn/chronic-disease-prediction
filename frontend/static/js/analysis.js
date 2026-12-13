const API_BASE = '/api';

const charts = {};
const echartsInstances = {};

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

async function loadStatsTable() {
    try {
        const response = await fetch(`${API_BASE}/analysis/distribution`);
        const data = await response.json();
        
        const tbody = document.getElementById('stats-body');
        if (!tbody) return;
        
        if (data.error) {
            tbody.innerHTML = '<tr><td colspan="6" class="loading">请先生成数据</td></tr>';
            return;
        }
        
        tbody.innerHTML = '';
        
        const distributions = data.distributions || {};
        const featureNames = {
            'age': '年龄', 'bmi': 'BMI指数', 'blood_pressure_systolic': '收缩压',
            'blood_pressure_diastolic': '舒张压', 'blood_glucose': '血糖',
            'cholesterol': '胆固醇', 'sleep_hours': '睡眠时长'
        };
        
        for (const [feature, stats] of Object.entries(distributions)) {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${featureNames[feature] || feature}</td>
                <td>${stats.min?.toFixed(2) || '-'}</td>
                <td>${stats.max?.toFixed(2) || '-'}</td>
                <td>${stats.mean?.toFixed(2) || '-'}</td>
                <td>${stats.median?.toFixed(2) || '-'}</td>
                <td>${stats.std?.toFixed(2) || '-'}</td>
            `;
            tbody.appendChild(row);
        }
    } catch (error) {
        console.error('加载统计表格失败:', error);
    }
}

async function loadDistributionCharts() {
    try {
        const response = await fetch(`${API_BASE}/analysis/distribution`);
        const data = await response.json();
        
        if (data.error) return;
        
        createDistributionChart('age-distribution-chart', '年龄分布', {
            min: 18, max: 85, mean: data.distributions?.age?.mean || 45
        });
        
        createDistributionChart('bmi-distribution-chart', 'BMI分布', {
            min: 15, max: 40, mean: data.distributions?.bmi?.mean || 24
        });
        
        createDistributionChart('bp-distribution-chart', '血压分布', {
            min: 90, max: 180, mean: data.distributions?.blood_pressure_systolic?.mean || 120
        });
        
        createDistributionChart('glucose-distribution-chart', '血糖分布', {
            min: 70, max: 200, mean: data.distributions?.blood_glucose?.mean || 95
        });
    } catch (error) {
        console.error('加载分布图表失败:', error);
    }
}

function createDistributionChart(canvasId, title, stats) {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;
    
    const existingChart = Chart.getChart(canvas);
    if (existingChart) {
        try {
            existingChart.destroy();
        } catch (e) {
            console.warn('销毁图表失败:', e);
        }
    }
    
    if (charts[canvasId]) {
        charts[canvasId] = null;
    }
    
    const ctx = canvas.getContext('2d');
    const labels = [];
    const values = [];
    const step = (stats.max - stats.min) / 10;
    
    for (let i = stats.min; i <= stats.max; i += step) {
        labels.push(i.toFixed(1));
        const value = Math.exp(-0.5 * Math.pow((i - stats.mean) / 10, 2));
        values.push(value * 100);
    }
    
    charts[canvasId] = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: title,
                data: values,
                fill: true,
                backgroundColor: 'rgba(102, 126, 234, 0.2)',
                borderColor: '#667eea',
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: { y: { beginAtZero: true } }
        }
    });
}

async function loadCorrelationChart() {
    try {
        const response = await fetch(`${API_BASE}/analysis/correlation`);
        const data = await response.json();
        
        if (data.error) return;
        
        const chartDom = document.getElementById('correlation-chart');
        if (!chartDom) return;
        
        if (echartsInstances['correlation-chart']) {
            echartsInstances['correlation-chart'].dispose();
        }
        
        echartsInstances['correlation-chart'] = echarts.init(chartDom);
        
        const features = data.features || [];
        const matrix = data.correlation_matrix || {};
        const featureNames = {
            'age': '年龄', 'bmi': 'BMI', 'blood_pressure_systolic': '收缩压',
            'blood_pressure_diastolic': '舒张压', 'blood_glucose': '血糖',
            'cholesterol': '胆固醇', 'physical_activity': '运动', 
            'sleep_hours': '睡眠', 'chronic_disease_risk': '风险'
        };
        
        const heatmapData = [];
        features.forEach((f1, i) => {
            features.forEach((f2, j) => {
                const value = matrix[f1]?.[f2] || 0;
                heatmapData.push([i, j, value.toFixed(2)]);
            });
        });
        
        const option = {
            tooltip: {
                position: 'top',
                formatter: function(params) {
                    return `${featureNames[features[params.data[0]]] || features[params.data[0]]} vs ${featureNames[features[params.data[1]]] || features[params.data[1]]}<br/>相关性: ${params.data[2]}`;
                }
            },
            grid: { height: '80%', top: '10%' },
            xAxis: {
                type: 'category',
                data: features.map(f => featureNames[f] || f),
                splitArea: { show: true }
            },
            yAxis: {
                type: 'category',
                data: features.map(f => featureNames[f] || f),
                splitArea: { show: true }
            },
            visualMap: {
                min: -1, max: 1, calculable: true,
                orient: 'horizontal', left: 'center', bottom: '0%',
                inRange: { color: ['#dc3545', '#ffffff', '#28a745'] }
            },
            series: [{
                name: '相关性', type: 'heatmap', data: heatmapData,
                label: { show: true },
                emphasis: { itemStyle: { shadowBlur: 10, shadowColor: 'rgba(0, 0, 0, 0.5)' } }
            }]
        };
        
        echartsInstances['correlation-chart'].setOption(option);
    } catch (error) {
        console.error('加载相关性图表失败:', error);
    }
}

async function loadRiskFactorCharts() {
    try {
        const response = await fetch(`${API_BASE}/analysis/distribution`);
        const data = await response.json();
        
        if (data.error) return;
        
        createRiskFactorChart('smoking-risk-chart', '吸烟状态', ['不吸烟', '吸烟'], [30, 55]);
        createRiskFactorChart('activity-risk-chart', '运动频率', ['低', '中', '高'], [50, 35, 25]);
        createRiskFactorChart('family-risk-chart', '家族病史', ['无', '有'], [30, 55]);
        
        createAgeGroupRiskChart();
    } catch (error) {
        console.error('加载风险因素图表失败:', error);
    }
}

function createRiskFactorChart(canvasId, title, labels, values) {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;
    
    const existingChart = Chart.getChart(canvas);
    if (existingChart) {
        try {
            existingChart.destroy();
        } catch (e) {
            console.warn('销毁图表失败:', e);
        }
    }
    
    if (charts[canvasId]) {
        charts[canvasId] = null;
    }
    
    const ctx = canvas.getContext('2d');
    charts[canvasId] = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: '平均风险等级',
                data: values,
                backgroundColor: ['#28a745', '#ffc107', '#dc3545'].slice(0, values.length)
            }]
        },
        options: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: { y: { beginAtZero: true, max: 100 } }
        }
    });
}

function createAgeGroupRiskChart() {
    const canvas = document.getElementById('age-group-risk-chart');
    if (!canvas) return;
    
    const existingChart = Chart.getChart(canvas);
    if (existingChart) {
        try {
            existingChart.destroy();
        } catch (e) {
            console.warn('销毁图表失败:', e);
        }
    }
    
    const chartId = 'age-group-risk-chart';
    if (charts[chartId]) {
        charts[chartId] = null;
    }
    
    const ctx = canvas.getContext('2d');
    charts[chartId] = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['18-30岁', '31-45岁', '46-60岁', '60岁以上'],
            datasets: [{
                label: '低风险', data: [70, 50, 30, 20], backgroundColor: '#28a745'
            }, {
                label: '中风险', data: [20, 35, 40, 30], backgroundColor: '#ffc107'
            }, {
                label: '高风险', data: [10, 15, 30, 50], backgroundColor: '#dc3545'
            }]
        },
        options: {
            responsive: true,
            plugins: { legend: { position: 'top' } },
            scales: { x: { stacked: true }, y: { stacked: true, beginAtZero: true } }
        }
    });
}

async function loadAllCharts() {
    await loadStatsTable();
    await loadDistributionCharts();
    await loadCorrelationChart();
    await loadRiskFactorCharts();
}

document.addEventListener('DOMContentLoaded', function() {
    loadAllCharts();
});

document.addEventListener('beforeunload', function() {
    Object.values(charts).forEach(chart => chart.destroy());
    Object.values(echartsInstances).forEach(instance => instance.dispose());
});