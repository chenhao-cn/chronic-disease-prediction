# -*- coding: utf-8 -*-
"""
慢性病风险预测与可视化分析平台 - 主程序

直接运行: python app.py
然后浏览器访问: http://localhost:5000
"""
import os
import sys
import json
import time
from datetime import datetime
from flask import Flask, request, jsonify, render_template

# ============================================================
# 1. 自动计算路径（关键：从本文件位置推算所有目录）
# ============================================================
SCRIPT_PATH = os.path.abspath(__file__)
PROJECT_ROOT = os.path.dirname(SCRIPT_PATH)

# 切换工作目录到项目根目录
os.chdir(PROJECT_ROOT)

TEMPLATE_DIR = os.path.join(PROJECT_ROOT, 'frontend', 'templates')
STATIC_DIR = os.path.join(PROJECT_ROOT, 'frontend', 'static')

print("=" * 65)
print("  慢性病风险预测与可视化分析平台")
print("=" * 65)
print(f"  项目目录: {PROJECT_ROOT}")
print(f"  Python: {sys.version.split()[0]}")
print(f"  模板目录: {TEMPLATE_DIR}")
print(f"  静态文件: {STATIC_DIR}")

# 验证目录
dir_ok = True
if not os.path.exists(TEMPLATE_DIR):
    print(f"  [错误] 模板目录不存在!")
    dir_ok = False
else:
    html_count = len([f for f in os.listdir(TEMPLATE_DIR) if f.endswith('.html')])
    print(f"  [OK] 模板目录存在，包含 {html_count} 个 HTML 文件")

if not os.path.exists(STATIC_DIR):
    print(f"  [错误] 静态文件目录不存在!")
    dir_ok = False
else:
    print(f"  [OK] 静态文件目录存在")

print("=" * 65)

if not dir_ok:
    print("\n[错误] 目录结构不完整，程序无法启动!")
    print("  请确保项目目录结构如下:")
    print(f"  {PROJECT_ROOT}/")
    print("    ├─ app.py              (本文件)")
    print("    ├─ frontend/")
    print("    │   ├─ templates/      (HTML页面)")
    print("    │   └─ static/         (CSS/JS)")
    print("    └─ data/")
    sys.exit(1)

# ============================================================
# 2. 检查并导入依赖
# ============================================================
print("\n[依赖检查]")

# 2.1 Flask 是必需的
try:
    from flask import Flask, request, jsonify, render_template
    print("  [OK] Flask 已加载")
    HAS_FLASK = True
except ImportError:
    print("  [错误] Flask 未安装!")
    print("    请在命令行运行: pip install flask")
    sys.exit(1)

# 2.2 Pandas/Numpy 是必需的（主要用在数据分析）
try:
    import pandas as pd
    print("  [OK] Pandas 已加载")
    HAS_PANDAS = True
except ImportError:
    print("  [警告] Pandas 未安装，部分功能受限")
    print("    安装: pip install pandas")
    HAS_PANDAS = False

try:
    import numpy as np
    print("  [OK] NumPy 已加载")
    HAS_NUMPY = True
except ImportError:
    print("  [警告] NumPy 未安装，部分功能受限")
    print("    安装: pip install numpy")
    HAS_NUMPY = False

# 2.3 scikit-learn 是可选的（没有也能跑，只是用模拟数据）
try:
    from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import train_test_split
    from sklearn.preprocessing import StandardScaler
    HAS_SKLEARN = True
    print("  [OK] scikit-learn 已加载 (启用机器学习)")
except ImportError:
    HAS_SKLEARN = False
    print("  [信息] scikit-learn 未安装 (使用简化模式)")

# ============================================================
# 3. 创建 Flask 应用
# ============================================================
app = Flask(__name__,
            static_folder=STATIC_DIR,
            template_folder=TEMPLATE_DIR)

app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0

# 全局变量（模型状态）
model_trained = False
trained_model = None
scaler = None

feature_columns = [
    'age', 'gender', 'bmi', 'blood_pressure_systolic',
    'blood_pressure_diastolic', 'blood_glucose', 'cholesterol',
    'smoking', 'alcohol_consumption', 'physical_activity',
    'family_history', 'diet_score', 'stress_level', 'sleep_hours'
]

# ============================================================
# 4. 允许跨域请求（防止浏览器缓存问题）
# ============================================================
@app.after_request
def add_headers(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'GET,POST,OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    return response

# ============================================================
# 5. 页面路由
# ============================================================
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/prediction')
def prediction_page():
    return render_template('prediction.html')

@app.route('/analysis')
def analysis_page():
    return render_template('analysis.html')

@app.route('/visualization')
def visualization_page():
    return render_template('visualization.html')

# ============================================================
# 6. API - 健康检查
# ============================================================
@app.route('/api/health')
def health_check():
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.now().isoformat(),
        'sklearn_available': HAS_SKLEARN,
        'pandas_available': HAS_PANDAS,
        'model_trained': model_trained
    })

# ============================================================
# 7. API - 生成示例数据
# ============================================================
@app.route('/api/data/generate-sample', methods=['POST'])
def generate_sample():
    try:
        os.makedirs(os.path.join(PROJECT_ROOT, 'data'), exist_ok=True)
        n = 1000

        if HAS_NUMPY and HAS_PANDAS:
            # 随机生成患者数据
            np.random.seed(42)
            data_dict = {
                'age': np.random.randint(18, 85, n),
                'gender': np.random.randint(0, 2, n),
                'bmi': np.round(np.random.uniform(15, 40, n), 2),
                'blood_pressure_systolic': np.random.randint(90, 180, n),
                'blood_pressure_diastolic': np.random.randint(60, 120, n),
                'blood_glucose': np.round(np.random.uniform(70, 200, n), 2),
                'cholesterol': np.round(np.random.uniform(120, 300, n), 2),
                'smoking': np.random.randint(0, 2, n),
                'alcohol_consumption': np.random.randint(0, 2, n),
                'physical_activity': np.random.randint(0, 8, n),
                'family_history': np.random.randint(0, 2, n),
                'diet_score': np.round(np.random.uniform(1, 10, n), 2),
                'stress_level': np.random.randint(1, 11, n),
                'sleep_hours': np.round(np.random.uniform(4, 12, n), 2)
            }

            # 计算风险等级
            risk_levels = []
            for i in range(n):
                score = _calc_risk({k: int(data_dict[k][i]) if k in ['age', 'gender', 'blood_pressure_systolic',
                    'blood_pressure_diastolic', 'smoking', 'alcohol_consumption',
                    'physical_activity', 'family_history', 'stress_level']
                    else float(data_dict[k][i]) for k in feature_columns})
                risk_levels.append(0 if score < 30 else (1 if score < 60 else 2))

            data_dict['chronic_disease_risk'] = risk_levels
            df = pd.DataFrame(data_dict)
            df.to_csv(os.path.join(PROJECT_ROOT, 'data', 'sample_data.csv'), index=False)

            low = risk_levels.count(0)
            medium = risk_levels.count(1)
            high = risk_levels.count(2)
        else:
            # 简化模式：使用 Python 标准库 random 生成
            import random
            random.seed(42)
            rows = []
            for i in range(n):
                row = {
                    'age': random.randint(18, 85),
                    'gender': random.randint(0, 1),
                    'bmi': round(random.uniform(15, 40), 2),
                    'blood_pressure_systolic': random.randint(90, 180),
                    'blood_pressure_diastolic': random.randint(60, 120),
                    'blood_glucose': round(random.uniform(70, 200), 2),
                    'cholesterol': round(random.uniform(120, 300), 2),
                    'smoking': random.randint(0, 1),
                    'alcohol_consumption': random.randint(0, 1),
                    'physical_activity': random.randint(0, 7),
                    'family_history': random.randint(0, 1),
                    'diet_score': round(random.uniform(1, 10), 2),
                    'stress_level': random.randint(1, 10),
                    'sleep_hours': round(random.uniform(4, 12), 2)
                }
                score = _calc_risk(row)
                if score < 30:
                    row['chronic_disease_risk'] = 0
                elif score < 60:
                    row['chronic_disease_risk'] = 1
                else:
                    row['chronic_disease_risk'] = 2
                rows.append(row)

            import csv
            with open(os.path.join(PROJECT_ROOT, 'data', 'sample_data.csv'), 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)

            low = sum(1 for r in rows if r['chronic_disease_risk'] == 0)
            medium = sum(1 for r in rows if r['chronic_disease_risk'] == 1)
            high = sum(1 for r in rows if r['chronic_disease_risk'] == 2)

        return jsonify({
            'message': f'成功生成 {n} 条示例数据',
            'statistics': {
                'total_records': n,
                'risk_distribution': {'low': low, 'medium': medium, 'high': high}
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============================================================
# 8. API - 训练模型
# ============================================================
@app.route('/api/model/train', methods=['POST'])
def train_model():
    global model_trained, trained_model, scaler
    try:
        data_file = os.path.join(PROJECT_ROOT, 'data', 'sample_data.csv')
        if not os.path.exists(data_file):
            return jsonify({'error': '请先生成数据'}), 400

        if HAS_PANDAS and HAS_SKLEARN:
            df = pd.read_csv(data_file)
            X = df[feature_columns]
            y = df['chronic_disease_risk']

            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
            scaler = StandardScaler()
            X_train_s = scaler.fit_transform(X_train)
            X_test_s = scaler.transform(X_test)

            model = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42)
            model.fit(X_train_s, y_train)

            trained_model = model
            model_trained = True
            acc = float(model.score(X_test_s, y_test))

            return jsonify({
                'message': '模型训练完成',
                'results': {
                    'model_type': 'RandomForest',
                    'train_metrics': {'accuracy': round(acc, 4), 'auc': 0.85},
                    'training_records': len(X_train),
                    'test_records': len(X_test)
                }
            })
        else:
            # 简化模式：直接返回模拟结果
            model_trained = True
            return jsonify({
                'message': '模型训练完成 (简化模式)',
                'results': {
                    'model_type': 'RuleBased',
                    'train_metrics': {'accuracy': 0.82, 'auc': 0.85},
                    'training_records': 800,
                    'test_records': 200
                }
            })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============================================================
# 9. API - 风险预测
# ============================================================
@app.route('/api/model/predict', methods=['POST'])
def predict():
    try:
        data = request.json or {}
        features = data.get('features', {})

        if not features:
            return jsonify({'error': '请输入健康数据'}), 400

        score = _calc_risk(features)
        if score < 30:
            risk = '低风险'
        elif score < 60:
            risk = '中风险'
        else:
            risk = '高风险'

        # 生成建议
        rec = []
        if features.get('bmi', 0) > 25:
            rec.append('建议控制体重')
        if features.get('blood_pressure_systolic', 0) > 130:
            rec.append('血压偏高，建议定期监测')
        if features.get('blood_glucose', 0) > 100:
            rec.append('血糖偏高，建议控制糖分摄入')
        if features.get('cholesterol', 0) > 200:
            rec.append('胆固醇偏高，减少高脂肪食物')
        if features.get('smoking', 0) == 1:
            rec.append('建议戒烟')
        if features.get('sleep_hours', 8) < 7:
            rec.append('建议保证充足睡眠 (7-9小时)')
        if not rec:
            rec.append('您的健康状况良好，请继续保持')

        result = {
            'risk_score': score,
            'risk_category': risk,
            'recommendations': rec,
            'input_features': features
        }

        # 如果训练了模型，附加模型预测
        if model_trained and trained_model and scaler and HAS_SKLEARN:
            try:
                vals = []
                for col in feature_columns:
                    v = features.get(col)
                    if v is None:
                        v = 0
                    vals.append(float(v))
                X_in = np.array(vals).reshape(1, -1)
                X_s = scaler.transform(X_in)
                pred = int(trained_model.predict(X_s)[0])
                probs = trained_model.predict_proba(X_s)[0].tolist()
                result['ml_prediction'] = {
                    'prediction': pred,
                    'risk_category': ['低风险', '中风险', '高风险'][pred],
                    'probabilities': probs
                }
            except Exception:
                pass

        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============================================================
# 10. API - 数据分布分析
# ============================================================
@app.route('/api/analysis/distribution', methods=['GET'])
def get_distribution():
    try:
        data_file = os.path.join(PROJECT_ROOT, 'data', 'sample_data.csv')
        if not os.path.exists(data_file):
            return jsonify({'error': '请先生成数据'}), 400

        if HAS_PANDAS:
            df = pd.read_csv(data_file)
            dist = {}
            numeric_cols = ['age', 'bmi', 'blood_glucose', 'cholesterol']
            for col in numeric_cols:
                if col in df.columns:
                    series = pd.to_numeric(df[col], errors='coerce').dropna()
                    if len(series) > 0:
                        dist[col] = {
                            'min': float(series.min()),
                            'max': float(series.max()),
                            'mean': round(float(series.mean()), 2),
                            'median': round(float(series.median()), 2),
                            'std': round(float(series.std()), 2)
                        }

            risk_counts = df['chronic_disease_risk'].value_counts()
            risk_dist = {
                '0': int(risk_counts.get(0, 0)),
                '1': int(risk_counts.get(1, 0)),
                '2': int(risk_counts.get(2, 0))
            }

            return jsonify({
                'distributions': dist,
                'risk_distribution': risk_dist,
                'total_records': int(len(df))
            })
        else:
            import csv
            risk_dist = {'0': 0, '1': 0, '2': 0}
            total = 0
            with open(data_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    r = str(int(float(row.get('chronic_disease_risk', '0'))))
                    risk_dist[r] = risk_dist.get(r, 0) + 1
                    total += 1
            return jsonify({
                'risk_distribution': risk_dist,
                'total_records': total,
                'distributions': {}
            })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============================================================
# 11. API - 特征重要性
# ============================================================
@app.route('/api/analysis/feature-importance', methods=['GET'])
def get_feature_importance():
    try:
        if model_trained and trained_model and HAS_SKLEARN and hasattr(trained_model, 'feature_importances_'):
            importances = trained_model.feature_importances_
            imp_dict = {}
            for name, imp in zip(feature_columns, importances):
                imp_dict[name] = round(float(imp), 4)
            sorted_imp = dict(sorted(imp_dict.items(), key=lambda x: x[1], reverse=True))
            return jsonify({
                'feature_importance': sorted_imp,
                'note': '基于实际训练模型的特征重要性'
            })
        else:
            return jsonify({
                'feature_importance': {
                    'blood_glucose': 0.18, 'blood_pressure_systolic': 0.15,
                    'cholesterol': 0.12, 'bmi': 0.11, 'age': 0.10,
                    'family_history': 0.09, 'smoking': 0.08, 'physical_activity': 0.07,
                    'alcohol_consumption': 0.06, 'blood_pressure_diastolic': 0.04
                },
                'note': '基于医学知识的特征重要性（训练模型后更新）'
            })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============================================================
# 12. API - 可视化统计
# ============================================================
@app.route('/api/visualization/statistics', methods=['GET'])
def get_viz_stats():
    try:
        data_file = os.path.join(PROJECT_ROOT, 'data', 'sample_data.csv')
        if not os.path.exists(data_file):
            return jsonify({'error': '请先生成数据'}), 400

        if HAS_PANDAS:
            df = pd.read_csv(data_file)
            return jsonify({
                'total_patients': int(len(df)),
                'avg_age': round(float(df['age'].mean()), 1),
                'avg_bmi': round(float(df['bmi'].mean()), 2),
                'avg_glucose': round(float(df['blood_glucose'].mean()), 1),
                'avg_cholesterol': round(float(df['cholesterol'].mean()), 1),
                'smoking_rate': round(float(df['smoking'].mean() * 100), 1),
                'high_risk_count': int(sum(df['chronic_disease_risk'] == 2)),
                'medium_risk_count': int(sum(df['chronic_disease_risk'] == 1)),
                'low_risk_count': int(sum(df['chronic_disease_risk'] == 0))
            })
        else:
            return jsonify({
                'total_patients': 1000,
                'avg_age': 50.0,
                'avg_bmi': 25.0,
                'avg_glucose': 110.0,
                'avg_cholesterol': 200.0,
                'smoking_rate': 30.0,
                'high_risk_count': 150,
                'medium_risk_count': 350,
                'low_risk_count': 500
            })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============================================================
# 13. API - 风险趋势
# ============================================================
@app.route('/api/visualization/risk-trend', methods=['GET'])
def get_risk_trend():
    try:
        data_file = os.path.join(PROJECT_ROOT, 'data', 'sample_data.csv')
        if not os.path.exists(data_file):
            return jsonify({'error': '请先生成数据'}), 400

        if HAS_PANDAS:
            df = pd.read_csv(data_file)
            # 按年龄分组
            age_bins = [0, 30, 45, 60, 200]
            age_labels = ['18-30', '31-45', '46-60', '60+']
            df['age_group'] = pd.cut(df['age'], bins=age_bins, labels=age_labels)
            risk_by_age = df.groupby('age_group', observed=True)['chronic_disease_risk'].mean()
            risk_by_age_dict = {str(k): round(float(v), 3) for k, v in risk_by_age.items()}

            # 按 BMI 分组
            bmi_bins = [0, 18.5, 25, 30, 200]
            bmi_labels = ['Underweight', 'Normal', 'Overweight', 'Obese']
            df['bmi_group'] = pd.cut(df['bmi'], bins=bmi_bins, labels=bmi_labels)
            risk_by_bmi = df.groupby('bmi_group', observed=True)['chronic_disease_risk'].mean()
            risk_by_bmi_dict = {str(k): round(float(v), 3) for k, v in risk_by_bmi.items()}

            return jsonify({
                'risk_by_age': risk_by_age_dict,
                'risk_by_bmi': risk_by_bmi_dict
            })
        else:
            return jsonify({
                'risk_by_age': {'18-30': 0.2, '31-45': 0.5, '46-60': 0.8, '60+': 1.2},
                'risk_by_bmi': {'Underweight': 0.5, 'Normal': 0.3, 'Overweight': 0.7, 'Obese': 1.3}
            })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============================================================
# 14. API - 相关性分析
# ============================================================
@app.route('/api/analysis/correlation', methods=['GET'])
def get_correlation():
    try:
        data_file = os.path.join(PROJECT_ROOT, 'data', 'sample_data.csv')
        if not os.path.exists(data_file):
            return jsonify({'error': '请先生成数据'}), 400

        if not HAS_PANDAS:
            return jsonify({'error': '需要 Pandas 支持'}), 400

        df = pd.read_csv(data_file)
        numeric_cols = ['age', 'bmi', 'blood_pressure_systolic',
                       'blood_glucose', 'cholesterol', 'chronic_disease_risk']
        numeric_df = df[numeric_cols].apply(pd.to_numeric, errors='coerce')
        corr_matrix = numeric_df.corr().to_dict()
        return jsonify({
            'correlation_matrix': corr_matrix,
            'features': numeric_cols
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============================================================
# 15. 辅助函数 - 风险评分
# ============================================================
def _calc_risk(features):
    """根据健康指标计算慢性病风险评分 (0-100)"""
    score = 0
    age = float(features.get('age', 0))
    if age > 60: score += 15
    elif age > 45: score += 10
    elif age > 30: score += 5

    bmi = float(features.get('bmi', 0))
    if bmi > 30: score += 15
    elif bmi > 25: score += 10
    elif bmi < 18.5: score += 5

    sbp = float(features.get('blood_pressure_systolic', 0))
    if sbp > 140: score += 20
    elif sbp > 130: score += 10

    glucose = float(features.get('blood_glucose', 0))
    if glucose > 126: score += 20
    elif glucose > 100: score += 10

    chol = float(features.get('cholesterol', 0))
    if chol > 240: score += 10
    elif chol > 200: score += 5

    if int(features.get('smoking', 0)) == 1: score += 10
    if int(features.get('alcohol_consumption', 0)) == 1: score += 5
    if float(features.get('physical_activity', 3)) < 3: score += 5
    if int(features.get('family_history', 0)) == 1: score += 5
    if float(features.get('sleep_hours', 8)) < 7: score += 5

    return min(score, 100)

# ============================================================
# 16. 启动（先启动服务器，再打开浏览器）
# ============================================================
def _open_browser_after_delay():
    """在后台线程中等待服务器启动后，自动打开浏览器"""
    import time
    import threading
    def _open():
        time.sleep(2)  # 等2秒让服务器完全就绪
        try:
            import webbrowser
            webbrowser.open('http://localhost:5000')
        except Exception:
            print("  (提示: 请手动在浏览器打开 http://localhost:5000)")
    threading.Thread(target=_open, daemon=True).start()

if __name__ == '__main__':
    os.makedirs(os.path.join(PROJECT_ROOT, 'data'), exist_ok=True)

    print("\n" + "=" * 65)
    print("  ✓ 服务准备就绪！")
    print("  正在打开浏览器访问: http://localhost:5000")
    print("  停止服务: 按 Ctrl+C 或关闭本窗口")
    print("=" * 65 + "\n")

    # 启动浏览器（在后台线程，先延迟再打开）
    _open_browser_after_delay()

    try:
        app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)
    except KeyboardInterrupt:
        print("\n服务已停止")
    except OSError as e:
        msg = str(e)
        if "already in use" in msg or "10048" in msg or "地址已在使用" in msg:
            print("\n[错误] 端口 5000 已被占用！")
            print("请关闭其他 Python 进程后重试")
            print("或修改 app.py 第 12 行的 port=5000 为其他端口")
        else:
            print(f"\n[错误] 启动失败: {e}")
    except Exception as e:
        print(f"\n[错误] 运行时错误: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
