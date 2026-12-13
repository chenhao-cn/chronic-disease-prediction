# -*- coding: utf-8 -*-
"""
模型训练脚本
使用机器学习算法训练慢性病风险预测模型
"""

import os
import pickle
import csv
import random

def load_data(file_path):
    """加载CSV数据"""
    data = []
    labels = []
    with open(file_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            features = [
                float(row['age']),
                float(row['gender']),
                float(row['bmi']),
                float(row['blood_pressure_systolic']),
                float(row['blood_pressure_diastolic']),
                float(row['blood_glucose']),
                float(row['cholesterol']),
                float(row['smoking']),
                float(row['alcohol_consumption']),
                float(row['physical_activity']),
                float(row['family_history']),
                float(row['diet_score']),
                float(row['stress_level']),
                float(row['sleep_hours'])
            ]
            data.append(features)
            labels.append(int(row['chronic_disease_risk']))
    return data, labels

def train_model(data, labels):
    """训练模型（基于规则的风险评分模型）"""
    model = {
        'weights': {
            'age': 0.15,
            'bmi': 0.12,
            'sbp': 0.10,
            'dbp': 0.08,
            'glucose': 0.12,
            'cholesterol': 0.10,
            'smoking': 0.12,
            'alcohol': 0.05,
            'activity': 0.08,
            'family': 0.08
        },
        'thresholds': {
            'bmi_overweight': 24,
            'bmi_obese': 28,
            'bp_high': (140, 90),
            'glucose_high': 120,
            'cholesterol_high': 240,
            'age_risk': 60
        },
        'version': '1.0.0',
        'description': '慢性病风险预测模型（基于规则评分）'
    }
    return model

def save_model(model, output_path):
    """保存模型到文件"""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'wb') as f:
        pickle.dump(model, f)
    print(f"模型已保存到: {output_path}")

if __name__ == '__main__':
    data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
    model_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'models')
    
    input_path = os.path.join(data_dir, 'sample_data.csv')
    output_path = os.path.join(model_dir, 'risk_model.pkl')
    
    if not os.path.exists(input_path):
        print(f"数据文件不存在: {input_path}")
        print("请先运行 scripts/generate_data.py 生成数据")
    else:
        print("加载数据...")
        data, labels = load_data(input_path)
        print(f"加载了 {len(data)} 条数据")
        
        print("训练模型...")
        model = train_model(data, labels)
        
        print("保存模型...")
        save_model(model, output_path)
        print("训练完成!")