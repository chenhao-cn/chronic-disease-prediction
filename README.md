# 慢性病风险预测与可视化分析平台

基于 Python 的慢性病风险预测系统，包含 Web 服务和桌面应用两种部署方式。

## 📁 项目结构

```
毕业设计/
├── backend/                  # 后端代码
│   ├── app/
│   │   ├── __init__.py       # Flask 应用初始化
│   │   ├── api.py            # Flask API 服务
│   │   ├── api_simple.py     # 简化版 API（无 Spark 依赖）
│   │   ├── spark_config.py   # Spark 配置
│   │   ├── data_processor.py # 数据处理模块
│   │   └── models/
│   │       ├── __init__.py
│   │       └── predictor.py  # 机器学习模型
│   └── requirements.txt      # Python 依赖
├── frontend/                 # 前端代码
│   ├── templates/            # HTML 模板
│   │   ├── index.html        # 主页
│   │   ├── prediction.html   # 预测页面
│   │   ├── analysis.html     # 数据分析页面
│   │   └── visualization.html # 可视化页面
│   └── static/              # 静态资源
│       ├── css/
│       │   └── style.css     # 样式文件
│       └── js/
│           ├── app_main.js   # 主页脚本
│           ├── prediction.js # 预测脚本
│           ├── analysis.js   # 分析脚本
│           └── visualization.js # 可视化脚本
├── scripts/                 # 工具脚本
│   ├── generate_data.py     # 数据生成脚本
│   └── train_model.py       # 模型训练脚本
├── data/                    # 数据目录
│   ├── sample_data.csv      # 示例数据
│   └── uploads/             # 上传目录
├── models/                  # 模型存储目录
├── desktop.py               # 桌面端主程序（Tkinter）
├── chronic_disease.db       # SQLite 数据库
├── run.py                   # 启动脚本
└── README.md                # 项目说明
```

## 🛠️ 技术栈

- **后端**: Flask + Python 3.8+
- **前端**: HTML5 + CSS3 + JavaScript + Chart.js
- **数据库**: SQLite / MySQL
- **桌面应用**: Tkinter（Python 标准库）
- **数据处理**: Pandas / PySpark（可选）

## 🚀 快速开始

### 环境要求

- Python 3.8+
- pip 包管理器

### 安装依赖

```bash
pip install -r backend/requirements.txt
```

### 启动服务

#### 方式一：Web 服务

```bash
python run.py
# 或
python run.py web
```

访问: http://localhost:5000

#### 方式二：桌面应用

```bash
python run.py desktop
```

### 数据生成与模型训练

```bash
# 生成模拟数据
python run.py generate

# 训练模型
python run.py train
```

## 📡 API 接口

| 接口 | 方法 | 描述 |
|------|------|------|
| `/api/predict` | POST | 风险预测 |
| `/api/analysis` | GET | 数据分析 |
| `/api/visualization` | GET | 可视化数据 |
| `/api/history` | GET | 查询历史记录 |

## 📊 功能特性

- ✅ 慢性病风险预测
- ✅ 多维度健康指标评估
- ✅ 可视化图表展示
- ✅ 历史记录管理
- ✅ 个人信息管理
- ✅ 数据导出（CSV）
- ✅ 健康报告生成

## 📝 许可证

MIT License