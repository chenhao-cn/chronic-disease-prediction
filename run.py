# -*- coding: utf-8 -*-
"""
启动脚本 - 慢性病风险预测与可视化分析平台

使用方法:
    python run.py          # 启动 Web 服务
    python run.py desktop  # 启动桌面应用
"""

import os
import sys
import subprocess

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'web'
    
    if mode == 'desktop':
        run_desktop()
    elif mode == 'web':
        run_web()
    elif mode == 'generate':
        run_generate_data()
    elif mode == 'train':
        run_train_model()
    else:
        print("用法: python run.py [web|desktop|generate|train]")
        print("")
        print("选项:")
        print("  web       - 启动 Web 服务 (默认)")
        print("  desktop   - 启动桌面应用")
        print("  generate  - 生成模拟数据")
        print("  train     - 训练模型")

def run_web():
    """启动 Web 服务"""
    print("🚀 启动 Web 服务...")
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    try:
        from backend.app.api import app
        app.run(host='0.0.0.0', port=5000, debug=True)
    except ImportError:
        print("❌ 无法导入后端模块，请检查依赖安装")
        print("   运行: pip install -r backend/requirements.txt")

def run_desktop():
    """启动桌面应用"""
    print("🚀 启动桌面应用...")
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    try:
        subprocess.run([sys.executable, 'desktop.py'])
    except Exception as e:
        print(f"❌ 启动失败: {e}")

def run_generate_data():
    """生成模拟数据"""
    print("📊 生成模拟数据...")
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    try:
        subprocess.run([sys.executable, 'scripts/generate_data.py'])
    except Exception as e:
        print(f"❌ 生成失败: {e}")

def run_train_model():
    """训练模型"""
    print("🤖 训练模型...")
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    try:
        subprocess.run([sys.executable, 'scripts/train_model.py'])
    except Exception as e:
        print(f"❌ 训练失败: {e}")

if __name__ == '__main__':
    main()