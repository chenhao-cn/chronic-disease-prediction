# -*- coding: utf-8 -*-
"""
数据生成脚本
用于生成慢性病风险预测的模拟数据
"""

import random
import csv
import os

def generate_sample_data(num_samples=1000):
    """生成模拟数据"""
    data = []
    headers = [
        'age', 'gender', 'bmi', 'blood_pressure_systolic', 'blood_pressure_diastolic',
        'blood_glucose', 'cholesterol', 'smoking', 'alcohol_consumption',
        'physical_activity', 'family_history', 'diet_score', 'stress_level',
        'sleep_hours', 'chronic_disease_risk'
    ]
    
    for _ in range(num_samples):
        age = random.randint(18, 85)
        gender = random.randint(0, 1)
        
        bmi = random.uniform(15, 45)
        
        sbp_mean = 120 + age * 0.3
        sbp = int(random.normalvariate(sbp_mean, 20))
        
        dbp_mean = 70 + age * 0.2
        dbp = int(random.normalvariate(dbp_mean, 15))
        
        glucose_mean = 80 + age * 0.3 + (10 if gender == 1 else 0)
        glucose = random.normalvariate(glucose_mean, 25)
        
        cholesterol_mean = 180 + age * 0.5
        cholesterol = random.normalvariate(cholesterol_mean, 40)
        
        smoking = random.randint(0, 1)
        alcohol = random.randint(0, 1)
        physical_activity = random.randint(0, 7)
        family_history = random.randint(0, 1)
        diet_score = random.uniform(0, 10)
        stress_level = random.randint(1, 10)
        sleep_hours = random.uniform(4, 12)
        
        risk = 0
        if bmi > 28:
            risk += 1
        if sbp >= 140 or dbp >= 90:
            risk += 1
        if glucose >= 120:
            risk += 1
        if cholesterol >= 240:
            risk += 1
        if smoking == 1:
            risk += 1
        if age >= 60:
            risk += 1
        if family_history == 1:
            risk += 1
        
        risk = min(max(risk, 0), 3)
        
        row = [
            age, gender, bmi, sbp, dbp,
            glucose, cholesterol, smoking, alcohol,
            physical_activity, family_history, diet_score,
            stress_level, sleep_hours, risk
        ]
        data.append(row)
    
    return headers, data

def save_data(headers, data, output_path):
    """保存数据到CSV文件"""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(data)
    print(f"数据已保存到: {output_path}")
    print(f"共生成 {len(data)} 条记录")

if __name__ == '__main__':
    output_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
    output_path = os.path.join(output_dir, 'sample_data.csv')
    
    headers, data = generate_sample_data(1000)
    save_data(headers, data, output_path)