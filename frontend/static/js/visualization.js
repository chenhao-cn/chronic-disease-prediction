const API_BASE = '/api';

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

async function initDashboardCharts() {
    try {
        const response = await fetch(`${API_BASE}/visualization/statistics`);
        const data = await response.json();
        
        if (data.error) return;
        
        createOverallStatsChart(data);
        createRiskPieChart(data);
        createHealthRadarChart(data);
        createRiskTrendChart();
    } catch (error) {
        console.error('初始化仪表盘失败:', error);
    }
}

function createOverallStatsChart(data) {
    const chartDom = document.getElementById('overall-stats-chart');
    if (!chartDom) return;
    
    if (echartsInstances['overall-stats-chart']) {
        echartsInstances['overall-stats-chart'].dispose();
    }
    
    echartsInstances['overall-stats-chart'] = echarts.init(chartDom);
    
    const option = {
        tooltip: { trigger: 'axis' },
        xAxis: { type: 'category', data: ['平均年龄', '平均BMI', '平均血糖', '平均胆固醇', '吸烟率'] },
        yAxis: { type: 'value' },
        series: [{
            data: [
                data.avg_age || 45,
                data.avg_bmi || 24,
                (data.avg_glucose || 95) / 10,
                (data.avg_cholesterol || 180) / 10,
                data.smoking_rate || 20
            ],
            type: 'bar',
            itemStyle: {
                color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                    { offset: 0, color: '#667eea' },
                    { offset: 1, color: '#764ba2' }
                ])
            }
        }]
    };
    
    echartsInstances['overall-stats-chart'].setOption(option);
}

function createRiskPieChart(data) {
    const chartDom = document.getElementById('risk-pie-chart');
    if (!chartDom) return;
    
    if (echartsInstances['risk-pie-chart']) {
        echartsInstances['risk-pie-chart'].dispose();
    }
    
    echartsInstances['risk-pie-chart'] = echarts.init(chartDom);
    
    const option = {
        tooltip: { trigger: 'item' },
        legend: { orient: 'vertical', left: 'left' },
        series: [{
            name: '风险分布',
            type: 'pie',
            radius: '50%',
            data: [
                { value: data.low_risk_count || 300, name: '低风险', itemStyle: { color: '#28a745' } },
                { value: data.medium_risk_count || 200, name: '中风险', itemStyle: { color: '#ffc107' } },
                { value: data.high_risk_count || 100, name: '高风险', itemStyle: { color: '#dc3545' } }
            ],
            emphasis: { itemStyle: { shadowBlur: 10, shadowOffsetX: 0, shadowColor: 'rgba(0, 0, 0, 0.5)' } }
        }]
    };
    
    echartsInstances['risk-pie-chart'].setOption(option);
}

function createHealthRadarChart(data) {
    const chartDom = document.getElementById('health-radar-chart');
    if (!chartDom) return;
    
    if (echartsInstances['health-radar-chart']) {
        echartsInstances['health-radar-chart'].dispose();
    }
    
    echartsInstances['health-radar-chart'] = echarts.init(chartDom);
    
    const option = {
        tooltip: {},
        radar: {
            indicator: [
                { name: '年龄', max: 100 },
                { name: 'BMI', max: 50 },
                { name: '血压', max: 200 },
                { name: '血糖', max: 200 },
                { name: '胆固醇', max: 300 },
                { name: '运动', max: 10 }
            ]
        },
        series: [{
            type: 'radar',
            data: [{
                value: [
                    data.avg_age || 45,
                    data.avg_bmi || 24,
                    (data.avg_glucose || 95),
                    (data.avg_cholesterol || 180),
                    5
                ],
                name: '平均指标',
                areaStyle: { color: 'rgba(102, 126, 234, 0.3)' },
                lineStyle: { color: '#667eea' }
            }]
        }]
    };
    
    echartsInstances['health-radar-chart'].setOption(option);
}

function createRiskTrendChart() {
    const chartDom = document.getElementById('risk-trend-chart');
    if (!chartDom) return;
    
    if (echartsInstances['risk-trend-chart']) {
        echartsInstances['risk-trend-chart'].dispose();
    }
    
    echartsInstances['risk-trend-chart'] = echarts.init(chartDom);
    
    const option = {
        tooltip: { trigger: 'axis' },
        legend: { data: ['低风险', '中风险', '高风险'] },
        xAxis: { type: 'category', data: ['18-30岁', '31-45岁', '46-60岁', '60岁以上'] },
        yAxis: { type: 'value', name: '人数占比(%)' },
        series: [{
            name: '低风险', type: 'line', data: [70, 50, 30, 20], smooth: true, itemStyle: { color: '#28a745' }
        }, {
            name: '中风险', type: 'line', data: [20, 35, 40, 30], smooth: true, itemStyle: { color: '#ffc107' }
        }, {
            name: '高风险', type: 'line', data: [10, 15, 30, 50], smooth: true, itemStyle: { color: '#dc3545' }
        }]
    };
    
    echartsInstances['risk-trend-chart'].setOption(option);
}

function initInteractiveChart() {
    const chartDom = document.getElementById('interactive-chart');
    if (!chartDom) return;
    
    updateInteractiveChart();
}

async function updateInteractiveChart() {
    const chartType = document.getElementById('chart-type-select')?.value || 'scatter';
    const xFeature = document.getElementById('x-feature-select')?.value || 'age';
    const yFeature = document.getElementById('y-feature-select')?.value || 'bmi';
    
    const chartDom = document.getElementById('interactive-chart');
    if (!chartDom) return;
    
    if (echartsInstances['interactive-chart']) {
        echartsInstances['interactive-chart'].dispose();
    }
    
    echartsInstances['interactive-chart'] = echarts.init(chartDom);
    
    try {
        const response = await fetch(`${API_BASE}/analysis/correlation`);
        const data = await response.json();
        
        if (data.error) {
            createMockInteractiveChart(echartsInstances['interactive-chart'], chartType, xFeature, yFeature);
            return;
        }
        
        if (chartType === 'scatter') {
            createScatterChart(echartsInstances['interactive-chart'], xFeature, yFeature);
        } else if (chartType === 'line') {
            createLineChart(echartsInstances['interactive-chart'], xFeature, yFeature);
        } else if (chartType === 'bar') {
            createBarChart(echartsInstances['interactive-chart'], xFeature, yFeature);
        } else if (chartType === 'heatmap') {
            createHeatmapChart(echartsInstances['interactive-chart'], data);
        }
    } catch (error) {
        createMockInteractiveChart(echartsInstances['interactive-chart'], chartType, xFeature, yFeature);
    }
}

function createMockInteractiveChart(myChart, chartType, xFeature, yFeature) {
    if (chartType === 'scatter') {
        createScatterChart(myChart, xFeature, yFeature);
    } else if (chartType === 'line') {
        createLineChart(myChart, xFeature, yFeature);
    } else if (chartType === 'bar') {
        createBarChart(myChart, xFeature, yFeature);
    } else if (chartType === 'heatmap') {
        const mockData = {
            features: ['age', 'bmi', 'blood_glucose', 'cholesterol'],
            correlation_matrix: {
                'age': { 'age': 1, 'bmi': 0.3, 'blood_glucose': 0.4, 'cholesterol': 0.35 },
                'bmi': { 'age': 0.3, 'bmi': 1, 'blood_glucose': 0.5, 'cholesterol': 0.45 },
                'blood_glucose': { 'age': 0.4, 'bmi': 0.5, 'blood_glucose': 1, 'cholesterol': 0.3 },
                'cholesterol': { 'age': 0.35, 'bmi': 0.45, 'blood_glucose': 0.3, 'cholesterol': 1 }
            }
        };
        createHeatmapChart(myChart, mockData);
    }
}

function createScatterChart(myChart, xFeature, yFeature) {
    const scatterData = [];
    for (let i = 0; i < 100; i++) {
        const x = Math.random() * 100;
        const y = Math.random() * 3;
        scatterData.push([x, y]);
    }
    
    const featureNames = {
        'age': '年龄', 'bmi': 'BMI', 'blood_glucose': '血糖', 'cholesterol': '胆固醇'
    };
    
    const option = {
        tooltip: { trigger: 'item' },
        xAxis: { type: 'value', name: featureNames[xFeature] || xFeature },
        yAxis: { type: 'value', name: featureNames[yFeature] || yFeature },
        series: [{
            type: 'scatter', data: scatterData, symbolSize: 10,
            itemStyle: { color: '#667eea' }
        }]
    };
    
    myChart.setOption(option);
}

function createLineChart(myChart, xFeature, yFeature) {
    const featureNames = {
        'age': '年龄', 'bmi': 'BMI', 'blood_glucose': '血糖', 'cholesterol': '胆固醇'
    };
    
    const option = {
        tooltip: { trigger: 'axis' },
        xAxis: { type: 'category', data: ['样本1', '样本2', '样本3', '样本4', '样本5'] },
        yAxis: { type: 'value', name: featureNames[yFeature] || yFeature },
        series: [{
            type: 'line', data: [45, 52, 38, 65, 48], smooth: true,
            itemStyle: { color: '#667eea' },
            areaStyle: { color: 'rgba(102, 126, 234, 0.3)' }
        }]
    };
    
    myChart.setOption(option);
}

function createBarChart(myChart, xFeature, yFeature) {
    const featureNames = {
        'age': '年龄', 'bmi': 'BMI', 'blood_glucose': '血糖', 'cholesterol': '胆固醇'
    };
    
    const option = {
        tooltip: { trigger: 'axis' },
        xAxis: { type: 'category', data: ['低风险', '中风险', '高风险'] },
        yAxis: { type: 'value', name: (featureNames[xFeature] || xFeature) + '平均值' },
        series: [{
            type: 'bar', data: [35, 50, 65],
            itemStyle: {
                color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                    { offset: 0, color: '#667eea' },
                    { offset: 1, color: '#764ba2' }
                ])
            }
        }]
    };
    
    myChart.setOption(option);
}

function createHeatmapChart(myChart, data) {
    const features = data.features || [];
    const matrix = data.correlation_matrix || {};
    const featureNames = {
        'age': '年龄', 'bmi': 'BMI', 'blood_glucose': '血糖', 'cholesterol': '胆固醇',
        'blood_pressure_systolic': '收缩压', 'blood_pressure_diastolic': '舒张压',
        'physical_activity': '运动', 'sleep_hours': '睡眠', 'chronic_disease_risk': '风险'
    };
    
    const heatmapData = [];
    features.forEach((f1, i) => {
        features.forEach((f2, j) => {
            const value = matrix[f1]?.[f2] || 0;
            heatmapData.push([i, j, value.toFixed(2)]);
        });
    });
    
    const option = {
        tooltip: { position: 'top' },
        grid: { height: '70%', top: '10%' },
        xAxis: { type: 'category', data: features.map(f => featureNames[f] || f), splitArea: { show: true } },
        yAxis: { type: 'category', data: features.map(f => featureNames[f] || f), splitArea: { show: true } },
        visualMap: {
            min: -1, max: 1, calculable: true,
            orient: 'horizontal', left: 'center', bottom: '5%',
            inRange: { color: ['#dc3545', '#ffffff', '#28a745'] }
        },
        series: [{
            type: 'heatmap', data: heatmapData, label: { show: true }
        }]
    };
    
    myChart.setOption(option);
}

function init3DChart() {
    const chartDom = document.getElementById('3d-chart');
    if (!chartDom) return;
    
    if (echartsInstances['3d-chart']) {
        echartsInstances['3d-chart'].dispose();
    }
    
    echartsInstances['3d-chart'] = echarts.init(chartDom);
    
    const scatter3DData = [];
    for (let i = 0; i < 50; i++) {
        scatter3DData.push([
            Math.random() * 100,
            Math.random() * 50,
            Math.random() * 3
        ]);
    }
    
    const option = {
        tooltip: {},
        visualMap: {
            show: false, dimension: 2, min: 0, max: 3,
            inRange: { color: ['#28a745', '#ffc107', '#dc3545'] }
        },
        xAxis3D: { type: 'value', name: '年龄' },
        yAxis3D: { type: 'value', name: 'BMI' },
        zAxis3D: { type: 'value', name: '风险等级' },
        grid3D: { viewControl: { autoRotate: true } },
        series: [{ type: 'scatter3D', data: scatter3DData, symbolSize: 10 }]
    };
    
    echartsInstances['3d-chart'].setOption(option);
}

function initTimeSeriesChart() {
    const chartDom = document.getElementById('time-series-chart');
    if (!chartDom) return;
    
    if (echartsInstances['time-series-chart']) {
        echartsInstances['time-series-chart'].dispose();
    }
    
    echartsInstances['time-series-chart'] = echarts.init(chartDom);
    
    const option = {
        tooltip: { trigger: 'axis' },
        legend: { data: ['血糖', '血压', '胆固醇'] },
        xAxis: { type: 'category', data: ['第1周', '第2周', '第3周', '第4周', '第5周', '第6周'] },
        yAxis: { type: 'value' },
        series: [{
            name: '血糖', type: 'line', data: [95, 98, 92, 100, 96, 94], smooth: true, itemStyle: { color: '#667eea' }
        }, {
            name: '血压', type: 'line', data: [120, 125, 118, 130, 122, 119], smooth: true, itemStyle: { color: '#764ba2' }
        }, {
            name: '胆固醇', type: 'line', data: [180, 185, 175, 190, 182, 178], smooth: true, itemStyle: { color: '#28a745' }
        }]
    };
    
    echartsInstances['time-series-chart'].setOption(option);
}

function initGeoChart() {
    const chartDom = document.getElementById('geo-chart');
    if (!chartDom) return;
    
    if (echartsInstances['geo-chart']) {
        echartsInstances['geo-chart'].dispose();
    }
    
    echartsInstances['geo-chart'] = echarts.init(chartDom);
    
    const barOption = {
        tooltip: { trigger: 'axis' },
        xAxis: { type: 'category', data: ['北京', '上海', '广东', '浙江', '江苏', '山东', '河南'] },
        yAxis: { type: 'value', name: '平均风险评分' },
        series: [{
            type: 'bar',
            data: [45, 50, 35, 40, 42, 38, 36],
            itemStyle: {
                color: function(params) {
                    const value = params.value;
                    if (value > 45) return '#dc3545';
                    if (value > 35) return '#ffc107';
                    return '#28a745';
                }
            }
        }]
    };
    
    echartsInstances['geo-chart'].setOption(barOption);
}

function getFeatureName(feature) {
    const names = {
        'age': '年龄', 'bmi': 'BMI指数', 'blood_pressure_systolic': '收缩压',
        'blood_pressure_diastolic': '舒张压', 'blood_glucose': '血糖',
        'cholesterol': '胆固醇', 'chronic_disease_risk': '风险等级', 'sleep_hours': '睡眠时长'
    };
    return names[feature] || feature;
}

async function initAllCharts() {
    await initDashboardCharts();
    initInteractiveChart();
    init3DChart();
    initTimeSeriesChart();
    initGeoChart();
}

document.addEventListener('DOMContentLoaded', function() {
    initAllCharts();
});

document.addEventListener('beforeunload', function() {
    Object.values(echartsInstances).forEach(instance => instance.dispose());
});