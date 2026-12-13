# -*- coding: utf-8 -*-
"""
慢性病风险预测与可视化分析平台 - 桌面版
基于 Python 标准库（tkinter, math, random, csv）
设计风格：医疗蓝 + 卡片式白色背景
"""

import sys
import math
import random
import csv
import json
import os
import datetime
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

# ============ 配色 ============
C_PRIMARY = "#2563eb"
C_ACCENT = "#06b6d4"
C_SUCCESS = "#10b981"
C_SUCCESS_LIGHT = "#d1fae5"
C_WARNING = "#f59e0b"
C_WARNING_LIGHT = "#fef3c7"
C_DANGER = "#ef4444"
C_DANGER_LIGHT = "#fee2e2"
C_BG = "#f1f5f9"
C_BORDER = "#e2e8f0"
C_TEXT_PRIMARY = "#1e293b"
C_TEXT_SECOND = "#475569"
C_TEXT_MUTED = "#94a3b8"
C_SHADOW = "#cbd5e1"

# ============ 字号与尺寸常量（方便统一调整，已放大版）============
FS_MINI = 11        # 极小：说明文字
FS_SMALL = 12       # 小： 次要标签
FS_BASE = 13        # 基准：正文、输入框内文字
FS_MEDIUM = 14      # 中： 小标题
FS_BIG = 15         # 大： 主标题、结果标题
FS_TITLE = 18       # 超大：应用标题
FS_GIANT = 36       # 特大：仪表盘数字

PAD_IN = 10         # 输入框内边距
PAD_BTN = 12        # 按钮内边距


def hex_to_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def rgb_to_hex(rgb):
    return '#%02x%02x%02x' % tuple(int(max(0, min(255, v))) for v in rgb)


def mix_color(c1, c2, ratio=0.5):
    r1, g1, b1 = hex_to_rgb(c1)
    r2, g2, b2 = hex_to_rgb(c2)
    return rgb_to_hex((r1 + (r2 - r1) * ratio, g1 + (g2 - g1) * ratio, b1 + (b2 - b1) * ratio))


# ============ 核心算法 ============
def calc_risk(age, bmi, sbp, dbp, glucose, chol, smoking, alcohol, activity, family, stress, sleep):
    score = 0
    if age > 60: score += 15
    elif age > 45: score += 10
    elif age > 30: score += 5
    if bmi >= 30: score += 15
    elif bmi >= 25: score += 10
    elif bmi < 18.5: score += 5
    if sbp >= 140: score += 20
    elif sbp >= 130: score += 10
    if glucose >= 126: score += 20
    elif glucose >= 100: score += 10
    if chol >= 240: score += 10
    elif chol >= 200: score += 5
    if smoking == 1: score += 10
    if alcohol == 1: score += 5
    if activity < 3: score += 5
    if family == 1: score += 5
    if sleep < 7: score += 5
    if stress >= 7: score += 5
    return min(score, 100)


def risk_info(score):
    if score < 30: return ("低风险", C_SUCCESS, "健康状况良好！请继续保持健康的生活方式。", C_SUCCESS_LIGHT)
    elif score < 60: return ("中等风险", C_WARNING, "存在一定健康风险。建议关注血压、血糖和体重，增加运动。", C_WARNING_LIGHT)
    else: return ("高风险", C_DANGER, "多项健康指标异常！强烈建议及时就医，进行全面体检。", C_DANGER_LIGHT)


def generate_samples(n=500):
    random.seed(42)
    data = []
    for _ in range(n):
        p = {
            "age": random.randint(18, 80),
            "bmi": round(random.uniform(18, 35), 1),
            "sbp": random.randint(90, 180),
            "dbp": random.randint(60, 110),
            "glucose": round(random.uniform(70, 200), 1),
            "cholesterol": round(random.uniform(150, 280), 1),
            "smoking": random.randint(0, 1),
            "alcohol": random.randint(0, 1),
            "activity": random.randint(0, 7),
            "family": random.randint(0, 1),
            "stress": random.randint(1, 10),
            "sleep": round(random.uniform(4, 10), 1),
        }
        p["score"] = calc_risk(p["age"], p["bmi"], p["sbp"], p["dbp"], p["glucose"],
                               p["cholesterol"], p["smoking"], p["alcohol"], p["activity"],
                               p["family"], p["stress"], p["sleep"])
        if p["score"] < 30: p["risk"] = "低"
        elif p["score"] < 60: p["risk"] = "中"
        else: p["risk"] = "高"
        data.append(p)
    return data


def analyze(data):
    if not data: return None
    n = len(data)
    low = sum(1 for d in data if d["risk"] == "低")
    medium = sum(1 for d in data if d["risk"] == "中")
    high = sum(1 for d in data if d["risk"] == "高")
    stats = {
        "total": n, "low": low, "medium": medium, "high": high,
        "avg_age": round(sum(d["age"] for d in data)/n, 1),
        "avg_bmi": round(sum(d["bmi"] for d in data)/n, 1),
        "avg_glucose": round(sum(d["glucose"] for d in data)/n, 1),
        "avg_chol": round(sum(d["cholesterol"] for d in data)/n, 1),
        "smoking_rate": round(sum(d["smoking"] for d in data)/n*100, 1),
        "avg_score": round(sum(d["score"] for d in data)/n, 1),
    }
    # 年龄分组
    age_groups = {"18-30": [], "31-45": [], "46-60": [], "60+": []}
    for d in data:
        if d["age"] <= 30: age_groups["18-30"].append(d["score"])
        elif d["age"] <= 45: age_groups["31-45"].append(d["score"])
        elif d["age"] <= 60: age_groups["46-60"].append(d["score"])
        else: age_groups["60+"].append(d["score"])
    stats["age_groups"] = {k: round(sum(v)/len(v), 1) if v else 0 for k, v in age_groups.items()}
    # BMI 分组
    bmi_groups = {"<18.5": [], "18.5-25": [], "25-30": [], "30+": []}
    for d in data:
        if d["bmi"] < 18.5: bmi_groups["<18.5"].append(d["score"])
        elif d["bmi"] < 25: bmi_groups["18.5-25"].append(d["score"])
        elif d["bmi"] < 30: bmi_groups["25-30"].append(d["score"])
        else: bmi_groups["30+"].append(d["score"])
    stats["bmi_groups"] = {k: round(sum(v)/len(v), 1) if v else 0 for k, v in bmi_groups.items()}
    return stats


# ============ 主应用 ============
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        # --- Windows 高 DPI 修复：防止模糊 ---
        if sys.platform == "win32":
            try:
                import ctypes
                try:
                    # Windows 10/11: Per-Monitor V2
                    ctypes.windll.shcore.SetProcessDpiAwareness(2)
                except Exception:
                    try:
                        # 老系统: System DPI
                        ctypes.windll.shcore.SetProcessDpiAwareness(1)
                    except Exception:
                        try:
                            ctypes.windll.user32.SetProcessDPIAware()
                        except Exception:
                            pass
            except Exception:
                pass

        self.title("慢性病风险预测与可视化分析平台")
        self.geometry("1600x950")
        self.minsize(1300, 850)
        self.configure(bg=C_BG)
        self.sample_data = []
        self.stats = None
        self._last_predict = None
        self._history_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "history.json")
        self._history = self._load_history()
        
        self._db_conn = None
        self._init_database()
        
        self._build_ui()

    # ------ 数据库初始化 ------
    def _init_database(self):
        try:
            db_dir = os.path.dirname(os.path.abspath(__file__))
            if not os.path.exists(db_dir):
                os.makedirs(db_dir)
            db_path = os.path.join(db_dir, "chronic_disease.db")
            self._db_conn = sqlite3.connect(db_path)
            self._db_conn.row_factory = sqlite3.Row
            self._db_conn.execute("PRAGMA foreign_keys = ON")
            self._db_conn.execute("PRAGMA journal_mode = WAL")
            self._create_tables()
            self._db_status = "✅ 数据库已连接"
        except Exception as e:
            self._db_status = "⚠️ 数据库未连接"
            messagebox.showwarning("数据库连接", "SQLite 数据库初始化失败：\n" + str(e) + "\n\n程序将使用本地文件存储。")
            self._db_conn = None
    
    def _create_tables(self):
        if not self._db_conn:
            return
        try:
            cursor = self._db_conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS patients (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    id_card TEXT UNIQUE NOT NULL,
                    gender TEXT,
                    phone TEXT,
                    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS risk_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id INTEGER NOT NULL,
                    age REAL,
                    height REAL,
                    weight REAL,
                    bmi REAL,
                    sbp REAL,
                    dbp REAL,
                    glucose REAL,
                    cholesterol REAL,
                    sleep REAL,
                    activity INTEGER,
                    stress INTEGER,
                    smoking INTEGER,
                    alcohol INTEGER,
                    family INTEGER,
                    score INTEGER,
                    level TEXT,
                    desc_text TEXT,
                    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE
                );
            """)
            self._db_conn.commit()
            cursor.close()
        except Exception as e:
            try:
                self._db_conn.rollback()
            except Exception:
                pass
            raise e
    
    def _get_db_connection(self):
        if not self._db_conn:
            return None
        try:
            self._db_conn.execute("SELECT 1")
            return self._db_conn
        except Exception:
            return None
    
    def _get_all_patients(self):
        conn = self._get_db_connection()
        if not conn:
            return []
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT p.*, COUNT(r.id) as record_count 
                FROM patients p 
                LEFT JOIN risk_records r ON p.id = r.patient_id 
                GROUP BY p.id 
                ORDER BY p.update_time DESC
            """)
            results = cursor.fetchall()
            cursor.close()
            return [dict(row) for row in results]
        except Exception:
            return []
    
    def _get_patient_records(self, patient_id):
        conn = self._get_db_connection()
        if not conn:
            return []
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM risk_records 
                WHERE patient_id = ? 
                ORDER BY create_time DESC
            """, (patient_id,))
            results = cursor.fetchall()
            cursor.close()
            return [dict(row) for row in results]
        except Exception:
            return []
    
    # ------ 顶部栏与 Notebook ------
    def _build_ui(self):
        # 顶部栏
        header = tk.Frame(self, bg=C_PRIMARY, height=100)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)
        header_inner = tk.Frame(header, bg=C_PRIMARY)
        header_inner.pack(fill="x", padx=36, pady=22)
        logo_c = tk.Canvas(header_inner, width=72, height=72, bg=C_PRIMARY, highlightthickness=0)
        logo_c.pack(side="left", padx=(0, 20))
        logo_c.create_oval(4, 4, 68, 68, fill="white", outline="")
        logo_c.create_rectangle(28, 12, 44, 60, fill=C_PRIMARY, outline="")
        logo_c.create_rectangle(12, 28, 60, 44, fill=C_PRIMARY, outline="")
        tk.Label(header_inner, text="慢性病风险预测与可视化分析平台",
                 font=("微软雅黑", 18, "bold"), bg=C_PRIMARY, fg="white").pack(anchor="w")
        tk.Label(header_inner, text="Chronic Disease Risk Prediction & Visualization Platform",
                 font=("微软雅黑", 11), bg=C_PRIMARY, fg="#bfdbfe").pack(anchor="w")

        # Notebook
        body = tk.Frame(self, bg=C_BG)
        body.pack(fill="both", expand=True, padx=16, pady=(14, 12))
        self.nb = ttk.Notebook(body)
        self.nb.pack(fill="both", expand=True)
        # 配置 ttk 样式
        try:
            style = ttk.Style()
            style.theme_use("clam")
            style.configure("TNotebook.Tab", background="white", foreground=C_TEXT_SECOND,
                           padding=(32, 16), font=("微软雅黑", 12, "bold"), borderwidth=0)
            style.map("TNotebook.Tab",
                     background=[("selected", C_PRIMARY), ("active", "#dbeafe")],
                     foreground=[("selected", "white"), ("active", C_PRIMARY)])
            style.configure("TNotebook", background=C_BG, borderwidth=0)
        except Exception:
            pass

        t1 = tk.Frame(self.nb, bg=C_BG)
        t2 = tk.Frame(self.nb, bg=C_BG)
        t3 = tk.Frame(self.nb, bg=C_BG)
        t4 = tk.Frame(self.nb, bg=C_BG)
        t5 = tk.Frame(self.nb, bg=C_BG)
        self.nb.add(t1, text="  📊 风险预测  ")
        self.nb.add(t2, text="  📈 数据分析  ")
        self.nb.add(t3, text="  🎨 数据可视化  ")
        self.nb.add(t4, text="  ℹ️  关于说明  ")
        self.nb.add(t5, text="  📚 健康知识  ")

        self._tab_predict = t1
        self._tab_analysis = t2
        self._tab_viz = t3
        self._tab_about = t4
        self._tab_edu = t5

        self._build_predict()
        self._build_analysis()
        self._build_viz()
        self._build_about()
        self._build_education()

    # ------ 卡片容器辅助 ------
    def _card(self, parent, pad=20):
        shadow = tk.Frame(parent, bg=C_SHADOW)
        border = tk.Frame(shadow, bg=C_BORDER)
        card = tk.Frame(border, bg="white", padx=pad, pady=pad)
        border.pack(fill="both", expand=True, padx=(0, 2), pady=(0, 2))
        card.pack(fill="both", expand=True, padx=1, pady=1)
        return shadow, card

    def _make_button(self, parent, text, command, bg=C_PRIMARY, fg="white", big=False):
        if big:
            font = ("微软雅黑", 14, "bold")
            btn = tk.Button(parent, text=text, command=command, bg=bg, fg=fg,
                           activebackground=mix_color(bg, "#000000", 0.15),
                           activeforeground=fg, font=font,
                           relief="flat", bd=0, padx=32, pady=14, cursor="hand2")
        else:
            btn = tk.Button(parent, text=text, command=command, bg=bg, fg=fg,
                           activebackground=mix_color(bg, "#000000", 0.15),
                           activeforeground=fg, font=("微软雅黑", 12, "bold"),
                           relief="flat", bd=0, padx=20, pady=10, cursor="hand2")
        btn.bind("<Enter>", lambda e: btn.config(bg=mix_color(bg, "#ffffff", 0.15)))
        btn.bind("<Leave>", lambda e: btn.config(bg=bg))
        return btn

    # ============ 标签页 1: 风险预测 ============
    def _build_predict(self):
        container = tk.Frame(self._tab_predict, bg=C_BG)
        container.pack(fill="both", expand=True, padx=6, pady=8)

        # 左：表单（可滚动）
        left_shadow = tk.Frame(container, bg=C_SHADOW)
        left_shadow.pack(side="left", fill="both", expand=True, padx=(2, 6), pady=2)
        left_border = tk.Frame(left_shadow, bg=C_BORDER)
        left_border.pack(fill="both", expand=True, padx=(0, 2), pady=(0, 2))
        left_outer = tk.Frame(left_border, bg="white")
        left_outer.pack(fill="both", expand=True, padx=1, pady=1)

        # 固定标题
        title_h = tk.Frame(left_outer, bg="white")
        title_h.pack(fill="x", padx=28, pady=(18, 12))
        tk.Label(title_h, text="健康数据录入", font=("微软雅黑", 16, "bold"),
                 bg="white", fg=C_TEXT_PRIMARY).pack(side="left")
        tk.Label(title_h, text=" · 填写以下指标，系统将进行综合评估",
                 font=("微软雅黑", 11), bg="white", fg=C_TEXT_MUTED).pack(side="left", padx=12)
        tk.Frame(left_outer, bg=C_BORDER, height=1).pack(fill="x", padx=28)

        # 滚动容器
        scroll_row = tk.Frame(left_outer, bg="white")
        scroll_row.pack(fill="both", expand=True)
        sb = tk.Scrollbar(scroll_row, orient="vertical", bg="white",
                         activebackground="#cbd5e1", troughcolor="white", width=12)
        sb.pack(side="right", fill="y")
        self._form_canvas = tk.Canvas(scroll_row, bg="white", highlightthickness=0, yscrollcommand=sb.set)
        self._form_canvas.pack(side="left", fill="both", expand=True)
        sb.config(command=self._form_canvas.yview)

        form_inner = tk.Frame(self._form_canvas, bg="white")
        form_inner_id = self._form_canvas.create_window((0, 0), window=form_inner, anchor="nw")

        def _on_form_config(_=None):
            self._form_canvas.configure(scrollregion=self._form_canvas.bbox("all"))
        def _on_canvas_config(e):
            self._form_canvas.itemconfigure(form_inner_id, width=e.width)
        form_inner.bind("<Configure>", _on_form_config)
        self._form_canvas.bind("<Configure>", _on_canvas_config)

        # 局部滚轮事件：只有鼠标在本区域内时才响应
        def _on_wheel(e):
            self._form_canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")
        def _bind_wheel(widget):
            widget.bind("<MouseWheel>", _on_wheel)
            for child in widget.winfo_children():
                _bind_wheel(child)
        _bind_wheel(self._form_canvas)
        _bind_wheel(form_inner)

        # --- 表单内容 ---
        self.entries = {}

        # 个人信息区域（新增）
        self._group_title(form_inner, "个人信息", "👤")
        info_grid = tk.Frame(form_inner, bg="white")
        info_grid.pack(fill="x", padx=20, pady=4)
        
        # 姓名
        name_box = tk.Frame(info_grid, bg="white")
        name_box.pack(side="left", fill="x", expand=True, padx=(0, 8))
        name_top = tk.Frame(name_box, bg="white")
        name_top.pack(fill="x", pady=(8, 6))
        tk.Label(name_top, text="姓名", font=("微软雅黑", 11, "bold"),
                 bg="white", fg=C_TEXT_PRIMARY, anchor="w").pack(side="left")
        name_entry_bg = tk.Frame(name_box, bg="white", highlightthickness=2,
                                 highlightbackground="#e2e8f0", highlightcolor=C_PRIMARY)
        name_entry_bg.pack(fill="x")
        self.name_entry = tk.Entry(name_entry_bg, font=("微软雅黑", 14, "bold"), bg="white", fg=C_TEXT_PRIMARY,
                                   relief="flat", bd=8, insertbackground=C_PRIMARY, insertwidth=3)
        self.name_entry.insert(0, "")
        self.name_entry.pack(fill="x", padx=4, pady=4)
        
        # 身份证号
        id_box = tk.Frame(info_grid, bg="white")
        id_box.pack(side="left", fill="x", expand=True, padx=(8, 8))
        id_top = tk.Frame(id_box, bg="white")
        id_top.pack(fill="x", pady=(8, 6))
        tk.Label(id_top, text="身份证号", font=("微软雅黑", 11, "bold"),
                 bg="white", fg=C_TEXT_PRIMARY, anchor="w").pack(side="left")
        id_entry_bg = tk.Frame(id_box, bg="white", highlightthickness=2,
                               highlightbackground="#e2e8f0", highlightcolor=C_PRIMARY)
        id_entry_bg.pack(fill="x")
        self.id_card_entry = tk.Entry(id_entry_bg, font=("微软雅黑", 14, "bold"), bg="white", fg=C_TEXT_PRIMARY,
                                      relief="flat", bd=8, insertbackground=C_PRIMARY, insertwidth=3)
        self.id_card_entry.insert(0, "")
        self.id_card_entry.pack(fill="x", padx=4, pady=4)
        
        # 性别
        gender_box = tk.Frame(info_grid, bg="white")
        gender_box.pack(side="left", fill="x", expand=True, padx=(8, 0))
        gender_top = tk.Frame(gender_box, bg="white")
        gender_top.pack(fill="x", pady=(8, 6))
        tk.Label(gender_top, text="性别", font=("微软雅黑", 11, "bold"),
                 bg="white", fg=C_TEXT_PRIMARY, anchor="w").pack(side="left")
        self.gender_var = tk.IntVar(value=0)
        gender_btn_row = tk.Frame(gender_box, bg="white")
        gender_btn_row.pack(fill="x")
        male_btn = tk.Radiobutton(gender_btn_row, text="男", variable=self.gender_var, value=1,
                                  font=("微软雅黑", 10), bg="#f1f5f9", fg=C_TEXT_SECOND,
                                  selectcolor="white", activebackground="#dbeafe",
                                  activeforeground=C_PRIMARY, indicatoron=False,
                                  relief="flat", bd=0, cursor="hand2")
        male_btn.pack(side="left", expand=True, fill="x", padx=(0, 4))
        female_btn = tk.Radiobutton(gender_btn_row, text="女", variable=self.gender_var, value=2,
                                    font=("微软雅黑", 10), bg="#f1f5f9", fg=C_TEXT_SECOND,
                                    selectcolor="white", activebackground="#dbeafe",
                                    activeforeground=C_PRIMARY, indicatoron=False,
                                    relief="flat", bd=0, cursor="hand2")
        female_btn.pack(side="left", expand=True, fill="x")
        
        def _update_gender(*args):
            for b in (male_btn, female_btn):
                if b.cget("value") == self.gender_var.get():
                    b.configure(bg=C_PRIMARY, fg="white", font=("微软雅黑", 10, "bold"))
                else:
                    b.configure(bg="#f1f5f9", fg=C_TEXT_SECOND, font=("微软雅黑", 10))
        self.gender_var.trace_add("write", _update_gender)
        _update_gender()
        
        # 个人信息操作按钮（合并为下拉菜单）
        search_btn_row = tk.Frame(form_inner, bg="white")
        search_btn_row.pack(fill="x", padx=20, pady=(8, 4))
        
        self.patient_menu_btn = tk.Button(search_btn_row, text="👤 个人信息管理 ▼", 
                                          font=("微软雅黑", 12, "bold"), bg=C_PRIMARY, fg="white",
                                          activebackground=mix_color(C_PRIMARY, "#000000", 0.15),
                                          activeforeground="white",
                                          relief="flat", bd=0, padx=24, pady=12, cursor="hand2")
        self.patient_menu_btn.pack(side="left")
        
        self.patient_menu = tk.Menu(self, tearoff=0)
        self.patient_menu.add_command(label="🔍 按身份证号/姓名查找", command=self._search_patient)
        self.patient_menu.add_command(label="💾 保存个人信息", command=self._save_patient_info)
        self.patient_menu.add_separator()
        self.patient_menu.add_command(label="📋 查看所有患者", command=self._show_all_patients)
        self.patient_menu.add_command(label="📜 查看历史记录", command=self._show_patient_history)
        self.patient_menu.add_separator()
        self.patient_menu.add_command(label="🗑️ 删除当前患者", command=self._delete_patient)
        
        def _show_menu(e):
            self.patient_menu_btn.config(bg=mix_color(C_PRIMARY, "#ffffff", 0.15))
            self.patient_menu.tk_popup(e.x_root, e.y_root)
        
        def _hide_menu(e):
            self.patient_menu_btn.config(bg=C_PRIMARY)
        
        self.patient_menu_btn.bind("<Button-1>", _show_menu)
        self.patient_menu_btn.bind("<Enter>", lambda e: self.patient_menu_btn.config(bg=mix_color(C_PRIMARY, "#ffffff", 0.15)))
        self.patient_menu_btn.bind("<Leave>", lambda e: self.patient_menu_btn.config(bg=C_PRIMARY))

        self._group_title(form_inner, "基础信息", "📋")
        pairs_1 = [("年龄", "age", "45", "岁", (18, 85)),
                   ("身高", "height", "170", "cm", (140, 210)),
                   ("体重", "weight", "70", "kg", (35, 150)),
                   ("舒张压", "dbp", "80", "mmHg", (50, 130)),
                   ("收缩压", "sbp", "125", "mmHg", (80, 200)),
                   ("空腹血糖", "glucose", "100", "mg/dL", (70, 250)),
                   ("胆固醇", "cholesterol", "200", "mg/dL", (120, 320)),
                   ("睡眠时长", "sleep", "7", "小时/晚", (4, 12))]
        grid_1 = tk.Frame(form_inner, bg="white")
        grid_1.pack(fill="x", padx=20, pady=4)
        for i in range(0, len(pairs_1), 2):
            row = tk.Frame(grid_1, bg="white")
            row.pack(fill="x", pady=4)
            self._field_cell(row, *pairs_1[i]).pack(side="left", fill="x", expand=True, padx=(0, 8))
            if i + 1 < len(pairs_1):
                self._field_cell(row, *pairs_1[i + 1]).pack(side="left", fill="x", expand=True, padx=(8, 0))

        # 新增：BMI 自动计算显示区
        bmi_box = tk.Frame(form_inner, bg=mix_color(C_PRIMARY, "#ffffff", 0.88))
        bmi_box.pack(fill="x", padx=24, pady=(10, 8))
        bmi_title = tk.Frame(bmi_box, bg=mix_color(C_PRIMARY, "#ffffff", 0.88))
        bmi_title.pack(fill="x", padx=18, pady=(12, 4))
        tk.Label(bmi_title, text="⚖️  BMI 指数（自动计算）", font=("微软雅黑", 12, "bold"),
                 bg=mix_color(C_PRIMARY, "#ffffff", 0.88), fg=C_PRIMARY).pack(side="left")
        self.bmi_value_label = tk.Label(bmi_title, text="--", font=("微软雅黑", 22, "bold"),
                                        bg=mix_color(C_PRIMARY, "#ffffff", 0.88), fg=C_PRIMARY)
        self.bmi_value_label.pack(side="right")
        self.bmi_status_label = tk.Label(bmi_box, text="请输入身高体重", font=("微软雅黑", 11),
                                         bg=mix_color(C_PRIMARY, "#ffffff", 0.88), fg=C_TEXT_SECOND)
        self.bmi_status_label.pack(fill="x", padx=18, pady=(0, 14))

        # 绑定身高、体重的变化事件以自动计算 BMI
        def _calc_bmi(*args):
            try:
                h = float(self.entries["height"].get())
                w = float(self.entries["weight"].get())
                if h <= 0 or w <= 0:
                    raise ValueError
                bmi = w / ((h / 100.0) ** 2)
                self.bmi_value_label.config(text="{:.1f}".format(bmi))
                if bmi < 18.5:
                    status, color = "偏瘦", C_PRIMARY
                elif bmi < 24:
                    status, color = "正常", C_SUCCESS
                elif bmi < 28:
                    status, color = "超重", C_WARNING
                else:
                    status, color = "肥胖", C_DANGER
                self.bmi_status_label.config(text="您的 BMI 等级: " + status, fg=color)
                self.bmi_value_label.config(fg=color)
            except (ValueError, ZeroDivisionError):
                self.bmi_value_label.config(text="--", fg=C_PRIMARY)
                self.bmi_status_label.config(text="请输入有效的身高体重", fg=C_TEXT_SECOND)

        if "height" in self.entries and "weight" in self.entries:
            # 绑定 KeyRelease 事件，输入变化时自动计算 BMI
            self.entries["height"].bind("<KeyRelease>", _calc_bmi)
            self.entries["weight"].bind("<KeyRelease>", _calc_bmi)
            _calc_bmi()  # 初始计算一次

        self._group_title(form_inner, "生活习惯", "🚬")
        self.smoke_var = tk.IntVar(value=0)
        self.alcohol_var = tk.IntVar(value=0)
        self.family_var = tk.IntVar(value=0)
        habit_grid = tk.Frame(form_inner, bg="white")
        habit_grid.pack(fill="x", padx=20, pady=4)
        self._toggle_cell(habit_grid, "吸烟", self.smoke_var).pack(side="left", fill="x", expand=True, padx=(0, 8))
        self._toggle_cell(habit_grid, "饮酒", self.alcohol_var).pack(side="left", fill="x", expand=True, padx=(8, 8))
        self._toggle_cell(habit_grid, "家族病史", self.family_var).pack(side="left", fill="x", expand=True, padx=(8, 0))

        self._group_title(form_inner, "运动与压力", "🏃")
        sport_grid = tk.Frame(form_inner, bg="white")
        sport_grid.pack(fill="x", padx=20, pady=(4, 8))
        self._field_cell(sport_grid, "每周运动次数", "activity", "3", "次", (0, 14)).pack(side="left", fill="x", expand=True, padx=(0, 8))
        self._field_cell(sport_grid, "压力水平", "stress", "5", "级(1-10)", (1, 10)).pack(side="left", fill="x", expand=True, padx=(8, 0))

        # 按钮区（滚动区域底部）
        btn_sep = tk.Frame(form_inner, bg="white")
        btn_sep.pack(fill="x", padx=20, pady=(10, 0))
        tk.Frame(btn_sep, bg=C_BORDER, height=1).pack(fill="x")
        btn_bar = tk.Frame(form_inner, bg="white")
        btn_bar.pack(fill="x", padx=20, pady=12)
        self._make_button(btn_bar, "✨ 开始计算风险分数", self._do_predict, bg=C_PRIMARY, big=True).pack(side="left", padx=(0, 12))
        self._make_button(btn_bar, "↺ 重置表单", self._reset_predict, bg="#94a3b8", big=True).pack(side="left")

        # 右：结果展示（固定）
        # 右侧结果区（可滚动，容纳更多内容）
        right_shadow = tk.Frame(container, bg=C_SHADOW)
        right_shadow.pack(side="right", fill="both", expand=True, padx=(6, 2), pady=2)
        right_border = tk.Frame(right_shadow, bg=C_BORDER)
        right_border.pack(fill="both", expand=True, padx=(0, 2), pady=(0, 2))
        right_outer = tk.Frame(right_border, bg="white")
        right_outer.pack(fill="both", expand=True, padx=1, pady=1)

        # 固定标题
        title_r = tk.Frame(right_outer, bg="white")
        title_r.pack(fill="x", padx=28, pady=(18, 12))
        tk.Label(title_r, text="风险评估结果", font=("微软雅黑", 16, "bold"),
                 bg="white", fg=C_TEXT_PRIMARY).pack(side="left")
        tk.Label(title_r, text=" · 基于 12 项健康指标综合分析", font=("微软雅黑", 11),
                 bg="white", fg=C_TEXT_MUTED).pack(side="left", padx=12)
        tk.Frame(right_outer, bg=C_BORDER, height=1).pack(fill="x", padx=28)

        # 右侧滚动区域
        right_scroll_row = tk.Frame(right_outer, bg="white")
        right_scroll_row.pack(fill="both", expand=True)
        sb_r = tk.Scrollbar(right_scroll_row, orient="vertical", bg="white",
                           activebackground="#cbd5e1", troughcolor="white", width=16)
        sb_r.pack(side="right", fill="y")
        self._right_canvas = tk.Canvas(right_scroll_row, bg="white", highlightthickness=0,
                                       yscrollcommand=sb_r.set)
        self._right_canvas.pack(side="left", fill="both", expand=True)
        sb_r.config(command=self._right_canvas.yview)

        right = tk.Frame(self._right_canvas, bg="white")
        right_inner_id = self._right_canvas.create_window((0, 0), window=right, anchor="nw")

        def _on_right_config(_=None):
            self._right_canvas.configure(scrollregion=self._right_canvas.bbox("all"))
        def _on_right_canvas_config(e):
            self._right_canvas.itemconfigure(right_inner_id, width=e.width)
        right.bind("<Configure>", _on_right_config)
        self._right_canvas.bind("<Configure>", _on_right_canvas_config)

        # 局部滚轮事件：只有鼠标在本区域内时才响应
        def _on_right_wheel(e):
            self._right_canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")
        def _bind_right_wheel(widget):
            widget.bind("<MouseWheel>", _on_right_wheel)
            for child in widget.winfo_children():
                _bind_right_wheel(child)
        _bind_right_wheel(self._right_canvas)
        _bind_right_wheel(right)

        self.result_title = tk.Label(right, text="等待数据计算...",
                                     font=("微软雅黑", 15, "bold"), bg="white", fg=C_TEXT_MUTED)
        self.result_title.pack(pady=(16, 6))

        self.score_canvas = tk.Canvas(right, width=460, height=260, bg="white", highlightthickness=0)
        self.score_canvas.pack(pady=6)
        self._draw_score(0, C_TEXT_MUTED)

        big_action = tk.Frame(right, bg="white")
        big_action.pack(fill="x", padx=28, pady=10)
        self._make_button(big_action, "🚀 立即计算风险分数", self._do_predict, bg=C_PRIMARY, big=True).pack()

        self.result_desc = tk.Label(right, text="请在左侧输入您的健康数据，然后点击蓝色按钮获取评估结果和健康建议",
                                    font=("微软雅黑", 11), bg="white", fg=C_TEXT_SECOND,
                                    wraplength=460, justify="center")
        self.result_desc.pack(fill="x", padx=28, pady=(8, 12))

        # --- 新增：雷达图区域
        radar_sep = tk.Frame(right, bg="white")
        radar_sep.pack(fill="x", padx=28, pady=(6, 6))
        tk.Frame(radar_sep, bg=C_BORDER, height=1).pack(fill="x", pady=(0, 8))
        tk.Label(radar_sep, text="🎯 各维度风险雷达图", font=("微软雅黑", 12, "bold"),
                 bg="white", fg=C_TEXT_PRIMARY, anchor="w").pack(fill="x", anchor="w")
        self.radar_canvas = tk.Canvas(right, width=480, height=380, bg="white", highlightthickness=0)
        self.radar_canvas.pack(pady=8)
        self._draw_radar(None)  # 初始空雷达图

        # 保存报告按钮
        save_row = tk.Frame(right, bg="white")
        save_row.pack(fill="x", padx=28, pady=(6, 6))
        self._make_button(save_row, "💾 保存到数据库", self._save_to_db_and_report, bg=C_ACCENT).pack(fill="x")

        # 导出 CSV 按钮
        csv_row = tk.Frame(right, bg="white")
        csv_row.pack(fill="x", padx=20, pady=(2, 6))
        self._make_button(csv_row, "📊 导出 CSV 数据", self._export_csv, bg=C_PRIMARY).pack(fill="x")

        recs_head = tk.Frame(right, bg="white")
        recs_head.pack(fill="x", padx=20, pady=(4, 2))
        tk.Frame(recs_head, bg=C_BORDER, height=1).pack(fill="x", pady=(0, 4))
        tk.Label(recs_head, text="💡 健康建议", font=("微软雅黑", 10, "bold"),
                 bg="white", fg=C_TEXT_PRIMARY, anchor="w").pack(fill="x", anchor="w")

        self.recs_container = tk.Frame(right, bg="white")
        self.recs_container.pack(fill="x", padx=20, pady=(2, 12))
        self._render_empty_recs()

    def _render_empty_recs(self):
        for w in self.recs_container.winfo_children(): w.destroy()
        no_rec = tk.Frame(self.recs_container, bg="#f8fafc")
        no_rec.pack(fill="x")
        tk.Label(no_rec, text=" 暂无建议，请先进行风险评估", font=("微软雅黑", 9),
                 bg="#f8fafc", fg=C_TEXT_MUTED).pack(anchor="w", padx=10, pady=10)

    def _group_title(self, parent, title, icon=""):
        h = tk.Frame(parent, bg="white")
        h.pack(fill="x", padx=20, pady=(10, 4))
        bar = tk.Frame(h, bg=C_PRIMARY, width=3, height=14)
        bar.pack(side="left", padx=(0, 8))
        tk.Label(h, text=icon + " " + title, font=("微软雅黑", 10, "bold"),
                 bg="white", fg=C_PRIMARY).pack(side="left")

    def _field_cell(self, parent, label, key, default, unit, valid_range=None):
        """
        带输入验证的表单字段。valid_range 格式: (min, max) 或 None
        """
        box = tk.Frame(parent, bg="white")
        top = tk.Frame(box, bg="white")
        top.pack(fill="x", pady=(8, 6))
        tk.Label(top, text=label, font=("微软雅黑", 11, "bold"),
                 bg="white", fg=C_TEXT_PRIMARY, anchor="w").pack(side="left")
        # 在括号里显示合理范围
        if valid_range:
            range_text = "({0}，合理范围 {1}-{2})".format(unit, valid_range[0], valid_range[1])
        else:
            range_text = "(" + unit + ")"
        tk.Label(top, text=range_text, font=("微软雅黑", 10),
                 bg="white", fg=C_TEXT_MUTED).pack(side="left", padx=8)
        entry_bg = tk.Frame(box, bg="white", highlightthickness=2,
                            highlightbackground="#e2e8f0", highlightcolor=C_PRIMARY)
        entry_bg.pack(fill="x")
        e = tk.Entry(entry_bg, font=("微软雅黑", 14, "bold"), bg="white", fg=C_TEXT_PRIMARY,
                     relief="flat", bd=8, insertbackground=C_PRIMARY, insertwidth=3)
        e.insert(0, default)
        e.pack(fill="x", padx=4, pady=4)
        self.entries[key] = e

        # 输入验证：输入时根据值改变边框颜色
        if valid_range:
            def _on_validate(*args, val=e, rng=valid_range):
                try:
                    v = float(val.get())
                    mn, mx = rng
                    if mn <= v <= mx:
                        entry_bg.config(highlightbackground=C_SUCCESS, highlightcolor=C_SUCCESS)
                    else:
                        entry_bg.config(highlightbackground=C_DANGER, highlightcolor=C_DANGER)
                except ValueError:
                    if val.get().strip() == "":
                        entry_bg.config(highlightbackground=C_BORDER, highlightcolor=C_PRIMARY)
                    else:
                        entry_bg.config(highlightbackground=C_DANGER, highlightcolor=C_DANGER)
            var = tk.StringVar(value=default)
            e.config(textvariable=var)
            var.trace_add("write", _on_validate)
            # 替换 entries 中保存的 entry，保持 textvariable 可用
            self.entries[key] = e
        return box

    def _toggle_cell(self, parent, name, var):
        box = tk.Frame(parent, bg="white")
        tk.Label(box, text=name, font=("微软雅黑", 11, "bold"),
                 bg="white", fg=C_TEXT_PRIMARY, anchor="w").pack(fill="x", pady=(8, 6))
        btn_row = tk.Frame(box, bg="white")
        btn_row.pack(fill="x")
        no_btn = tk.Radiobutton(btn_row, text="否", variable=var, value=0,
                               font=("微软雅黑", 10), bg="#f1f5f9", fg=C_TEXT_SECOND,
                               selectcolor="white", activebackground="#dbeafe",
                               activeforeground=C_PRIMARY, indicatoron=False,
                               relief="flat", bd=0, cursor="hand2")
        no_btn.pack(side="left", expand=True, fill="x", padx=(0, 4))
        yes_btn = tk.Radiobutton(btn_row, text="是", variable=var, value=1,
                                font=("微软雅黑", 10), bg="#f1f5f9", fg=C_TEXT_SECOND,
                                selectcolor="white", activebackground="#dbeafe",
                                activeforeground=C_PRIMARY, indicatoron=False,
                                relief="flat", bd=0, cursor="hand2")
        yes_btn.pack(side="left", expand=True, fill="x")

        def _update(*args):
            for b in (no_btn, yes_btn):
                if b.cget("value") == var.get():
                    b.configure(bg=C_PRIMARY, fg="white", font=("微软雅黑", 10, "bold"))
                else:
                    b.configure(bg="#f1f5f9", fg=C_TEXT_SECOND, font=("微软雅黑", 10))
        var.trace_add("write", _update)
        _update()
        return box

    # ------ 仪表盘 ------
    def _draw_score(self, score, color):
        self.score_canvas.delete("all")
        c = self.score_canvas
        w = 460
        cx, cy = w // 2, 118
        r = 86

        # 进度环（从-90度起始）
        total = 240  # 240度开口
        start = -210  # 左下角
        # 背景灰色弧（加粗）
        c.create_arc(cx-r-10, cy-r-10, cx+r+10, cy+r+10,
                     start=start, extent=total, style="arc",
                     outline=C_BORDER, width=14)
        # 进度弧（彩色）
        extent_progress = int(total * score / 100)
        if extent_progress > 0:
            # 分段绘制渐变色
            segs = 20
            seg_size = extent_progress / segs
            for i in range(segs):
                ratio = (i + 1) / segs
                seg_color = mix_color(color, "#000000", 0.2 * ratio)
                c.create_arc(cx-r-10, cy-r-10, cx+r+10, cy+r+10,
                            start=start + i * seg_size, extent=seg_size + 0.5,
                            style="arc", outline=seg_color, width=14)

        # 中心数字（更大更粗）
        c.create_text(cx, cy - 8, text=str(score),
                     font=("微软雅黑", 34, "bold"), fill=color)
        c.create_text(cx, cy + 26, text="风险分数 / 100",
                     font=("微软雅黑", 11), fill=C_TEXT_MUTED)

        # 底部刻度
        c.create_text(cx - r + 6, cy + r + 26, text="0",
                     font=("微软雅黑", 10, "bold"), fill=C_TEXT_MUTED, anchor="w")
        c.create_text(cx + r - 6, cy + r + 26, text="100",
                     font=("微软雅黑", 10, "bold"), fill=C_TEXT_MUTED, anchor="e")

    # ------ 查找患者 ------
    def _search_patient(self, patient_data=None):
        if patient_data is None:
            id_card = self.id_card_entry.get().strip()
            name = self.name_entry.get().strip()
            
            if not id_card and not name:
                messagebox.showwarning("提示", "请输入身份证号或姓名进行查找")
                return
            
            conn = self._get_db_connection()
            if not conn:
                messagebox.showwarning("提示", "数据库未连接")
                return
            
            try:
                cursor = conn.cursor()
                if id_card:
                    cursor.execute("SELECT * FROM patients WHERE id_card = ?", (id_card,))
                elif name:
                    cursor.execute("SELECT * FROM patients WHERE name LIKE ?", ('%' + name + '%',))
                
                patient = cursor.fetchone()
                
                if not patient and name:
                    cursor.execute("SELECT * FROM patients WHERE name = ?", (name,))
                    patient = cursor.fetchone()
                
                cursor.close()
                
                if patient:
                    self._load_patient_data(dict(patient))
                else:
                    messagebox.showinfo("提示", "未找到该患者信息")
                    
            except Exception as e:
                messagebox.showerror("查找失败", str(e))
        else:
            self._load_patient_data(patient_data)
    
    def _load_patient_data(self, patient_dict):
        self.id_card_entry.delete(0, tk.END)
        self.id_card_entry.insert(0, patient_dict.get("id_card", ""))
        self.name_entry.delete(0, tk.END)
        self.name_entry.insert(0, patient_dict.get("name", ""))
        
        gender = patient_dict.get("gender", "")
        if gender == "男":
            self.gender_var.set(1)
        elif gender == "女":
            self.gender_var.set(2)
        else:
            self.gender_var.set(0)
        
        conn = self._get_db_connection()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM risk_records WHERE patient_id = ? ORDER BY create_time DESC LIMIT 1", 
                              (patient_dict["id"],))
                record = cursor.fetchone()
                
                if record:
                    record_dict = dict(record)
                    defaults = {"age": str(record_dict.get("age", 45)),
                                "height": str(record_dict.get("height", 170)),
                                "weight": str(record_dict.get("weight", 70)),
                                "sbp": str(record_dict.get("sbp", 125)),
                                "dbp": str(record_dict.get("dbp", 80)),
                                "glucose": str(record_dict.get("glucose", 100)),
                                "cholesterol": str(record_dict.get("cholesterol", 200)),
                                "sleep": str(record_dict.get("sleep", 7)),
                                "activity": str(record_dict.get("activity", 3)),
                                "stress": str(record_dict.get("stress", 5))}
                    for k, v in defaults.items():
                        if k in self.entries:
                            self.entries[k].delete(0, tk.END)
                            self.entries[k].insert(0, v)
                    self.smoke_var.set(record_dict.get("smoking", 0))
                    self.alcohol_var.set(record_dict.get("alcohol", 0))
                    self.family_var.set(record_dict.get("family", 0))
                    messagebox.showinfo("成功", "已加载患者：" + patient_dict["name"] + "\n并填充最近一次的健康数据")
                else:
                    messagebox.showinfo("成功", "已找到患者：" + patient_dict["name"] + "\n但暂无健康记录")
                
                cursor.close()
            except Exception as e:
                messagebox.showerror("加载健康数据失败", str(e))
    
    # ------ 查看所有患者 ------
    def _show_all_patients(self):
        patients = self._get_all_patients()
        if not patients:
            messagebox.showinfo("提示", "暂无患者记录")
            return
        
        dialog = tk.Toplevel(self)
        dialog.title("所有患者列表")
        dialog.geometry("700x500")
        dialog.configure(bg="white")
        dialog.transient(self)
        dialog.grab_set()
        
        tk.Label(dialog, text="📋 患者列表（共 {} 人）".format(len(patients)), 
                font=("微软雅黑", 12, "bold"), bg="white", fg=C_TEXT_PRIMARY).pack(pady=10)
        
        scroll = tk.Scrollbar(dialog)
        scroll.pack(side="right", fill="y", padx=(0, 10), pady=10)
        
        listbox = tk.Listbox(dialog, font=("微软雅黑", 11), bg="white", fg=C_TEXT_PRIMARY,
                            selectbackground=mix_color(C_PRIMARY, "#ffffff", 0.9),
                            selectforeground=C_PRIMARY, activestyle="none",
                            yscrollcommand=scroll.set, width=80, height=20)
        listbox.pack(side="left", fill="both", pady=10, padx=(10, 0))
        scroll.config(command=listbox.yview)
        
        for p in patients:
            create_time = p.get("create_time", "")
            if create_time:
                create_time = str(create_time)[:10]
            info = "【{}】{} - {} - 记录{}条".format(
                p.get("id_card", ""),
                p.get("name", ""),
                p.get("gender", "未填写") or "未填写",
                p.get("record_count", 0)
            )
            listbox.insert("end", info)
        
        def _on_select(e):
            selection = listbox.curselection()
            if selection:
                idx = selection[0]
                patient = patients[idx]
                dialog.destroy()
                self._search_patient(patient_data=patient)
        
        listbox.bind("<Double-Button-1>", _on_select)
        
        tk.Button(dialog, text="关闭", font=("微软雅黑", 10), bg="#f1f5f9", fg=C_TEXT_SECOND,
                 relief="flat", bd=0, padx=20, pady=6, command=dialog.destroy).pack(pady=10)
    
    # ------ 查看历史记录 ------
    def _show_patient_history(self):
        id_card = self.id_card_entry.get().strip()
        if not id_card:
            messagebox.showwarning("提示", "请先输入身份证号查看该患者的历史记录")
            return
        
        conn = self._get_db_connection()
        if not conn:
            messagebox.showwarning("提示", "数据库未连接")
            return
        
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM patients WHERE id_card = ?", (id_card,))
            patient = cursor.fetchone()
            if not patient:
                messagebox.showinfo("提示", "未找到该患者")
                cursor.close()
                return
            
            records = self._get_patient_records(patient[0])
            cursor.close()
            
            if not records:
                messagebox.showinfo("提示", "该患者暂无历史记录")
                return
            
            dialog = tk.Toplevel(self)
            dialog.title("历史记录")
            dialog.geometry("800x500")
            dialog.configure(bg="white")
            dialog.transient(self)
            dialog.grab_set()
            
            tk.Label(dialog, text="📜 健康评估历史记录（共 {} 条）".format(len(records)), 
                    font=("微软雅黑", 12, "bold"), bg="white", fg=C_TEXT_PRIMARY).pack(pady=10)
            
            scroll = tk.Scrollbar(dialog)
            scroll.pack(side="right", fill="y", padx=(0, 10), pady=10)
            
            frame = tk.Frame(dialog, bg="white")
            frame.pack(fill="both", padx=10, pady=10)
            
            headers = ["日期", "年龄", "BMI", "血压", "血糖", "胆固醇", "风险分数", "风险等级"]
            widths = [140, 50, 60, 90, 70, 70, 80, 80]
            
            header_frame = tk.Frame(frame, bg=C_PRIMARY)
            header_frame.pack(fill="x")
            for i, (h, w) in enumerate(zip(headers, widths)):
                tk.Label(header_frame, text=h, font=("微软雅黑", 10, "bold"), 
                        bg=C_PRIMARY, fg="white", width=w, anchor="w").pack(side="left", padx=1, pady=1)
            
            for idx, r in enumerate(records):
                bg_color = "white" if idx % 2 == 0 else "#f8fafc"
                row_frame = tk.Frame(frame, bg=bg_color)
                row_frame.pack(fill="x")
                
                create_time = str(r.get("create_time", ""))[:19] if r.get("create_time") else ""
                sbp = r.get("sbp", 0)
                dbp = r.get("dbp", 0)
                bp = "{}/{}".format(int(sbp), int(dbp)) if sbp and dbp else "-"
                score = r.get("score", 0)
                level = r.get("level", "-")
                
                values = [
                    create_time,
                    str(int(r.get("age", 0))) if r.get("age") else "-",
                    "{:.1f}".format(r.get("bmi", 0)) if r.get("bmi") else "-",
                    bp,
                    str(int(r.get("glucose", 0))) if r.get("glucose") else "-",
                    str(int(r.get("cholesterol", 0))) if r.get("cholesterol") else "-",
                    str(score),
                    level
                ]
                
                for i, (v, w) in enumerate(zip(values, widths)):
                    fg = C_TEXT_PRIMARY
                    if i == 6 and score:
                        if score < 30:
                            fg = C_SUCCESS
                        elif score < 60:
                            fg = C_WARNING
                        else:
                            fg = C_DANGER
                    tk.Label(row_frame, text=v, font=("微软雅黑", 9), 
                            bg=bg_color, fg=fg, width=w, anchor="w").pack(side="left", padx=1, pady=1)
            
            tk.Button(dialog, text="关闭", font=("微软雅黑", 10), bg="#f1f5f9", fg=C_TEXT_SECOND,
                     relief="flat", bd=0, padx=20, pady=6, command=dialog.destroy).pack(pady=10)
            
        except Exception as e:
            messagebox.showerror("查询失败", str(e))
    
    # ------ 删除患者 ------
    def _delete_patient(self):
        id_card = self.id_card_entry.get().strip()
        if not id_card:
            messagebox.showwarning("提示", "请输入要删除的患者身份证号")
            return
        
        confirm = messagebox.askyesno("确认删除", "确定要删除该患者的所有信息吗？\n（包括所有健康记录）\n此操作不可恢复！")
        if not confirm:
            return
        
        conn = self._get_db_connection()
        if not conn:
            messagebox.showwarning("提示", "数据库未连接")
            return
        
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM patients WHERE id_card = ?", (id_card,))
            if cursor.rowcount > 0:
                conn.commit()
                self.id_card_entry.delete(0, tk.END)
                self.name_entry.delete(0, tk.END)
                self.gender_var.set(0)
                messagebox.showinfo("成功", "患者信息已删除")
            else:
                messagebox.showinfo("提示", "未找到该患者")
            cursor.close()
        except Exception as e:
            try:
                conn.rollback()
            except Exception:
                pass
            messagebox.showerror("删除失败", str(e))
    
    # ------ 保存个人信息 ------
    def _save_patient_info(self):
        name = self.name_entry.get().strip()
        id_card = self.id_card_entry.get().strip()
        
        if not name:
            messagebox.showwarning("提示", "请输入姓名")
            return
        if not id_card:
            messagebox.showwarning("提示", "请输入身份证号")
            return
        
        gender = ""
        g_val = self.gender_var.get()
        if g_val == 1:
            gender = "男"
        elif g_val == 2:
            gender = "女"
        
        conn = self._get_db_connection()
        if not conn:
            messagebox.showwarning("提示", "数据库未连接")
            return
        
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM patients WHERE id_card = ?", (id_card,))
            existing = cursor.fetchone()
            if existing:
                cursor.execute("""
                    UPDATE patients SET name = ?, gender = ?, update_time = CURRENT_TIMESTAMP WHERE id_card = ?
                """, (name, gender, id_card))
            else:
                cursor.execute("""
                    INSERT INTO patients (name, id_card, gender) VALUES (?, ?, ?)
                """, (name, id_card, gender))
            conn.commit()
            cursor.close()
            messagebox.showinfo("成功", "个人信息已保存到数据库")
        except Exception as e:
            try:
                conn.rollback()
            except Exception:
                pass
            messagebox.showerror("保存失败", str(e))
    
    # ------ 预测逻辑 ------
    def _do_predict(self):
        try:
            age = float(self.entries["age"].get())
            h = float(self.entries["height"].get())
            w = float(self.entries["weight"].get())
            sbp = float(self.entries["sbp"].get())
            dbp = float(self.entries["dbp"].get())
            glucose = float(self.entries["glucose"].get())
            chol = float(self.entries["cholesterol"].get())
            sleep = float(self.entries["sleep"].get())
            activity = int(float(self.entries["activity"].get()))
            stress = int(float(self.entries["stress"].get()))
            smoking = self.smoke_var.get()
            alcohol = self.alcohol_var.get()
            family = self.family_var.get()

            if h <= 0 or w <= 0: raise ValueError("身高和体重必须大于 0")
            if age < 0 or age > 150: raise ValueError("请输入有效的年龄 (0-150)")

            bmi = w / ((h/100)**2)
            score = calc_risk(age, bmi, sbp, dbp, glucose, chol, smoking, alcohol,
                             activity, family, stress, sleep)
            level, color, desc, light_bg = risk_info(score)

            # 保存本次预测数据，供后续保存报告和历史趋势使用
            time_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self._last_predict = {
                "age": age, "bmi": round(bmi, 1), "sbp": sbp, "dbp": dbp,
                "glucose": glucose, "chol": chol, "smoking": smoking,
                "alcohol": alcohol, "activity": activity, "family": family,
                "stress": stress, "sleep": sleep, "score": score,
                "level": level, "desc": desc, "time": time_str
            }

            # 新增：保存到历史记录（最多保留最近 50 条）
            self._history.append(self._last_predict)
            if len(self._history) > 50:
                self._history = self._history[-50:]
            self._save_history()
            
            # 保存到 MySQL 数据库
            self._save_to_database(age, h, w, bmi, sbp, dbp, glucose, chol, 
                                   sleep, activity, stress, smoking, alcohol, 
                                   family, score, level, desc)

            # 更新标题和仪表盘
            self.result_title.config(text=level, fg=color)
            self._animate_score(score, color)

            # 描述
            desc_text = desc + "\n\n体重指数(BMI): %.1f  |  血压: %d/%d mmHg  |  血糖: %.0f mg/dL  |  胆固醇: %.0f mg/dL" % \
                        (bmi, int(sbp), int(dbp), glucose, chol)
            self.result_desc.config(text=desc_text, fg=C_TEXT_PRIMARY)

            # --- 新增：计算并绘制雷达图（6 个维度，得分 0-100）
            radar_data = [
                ("年龄", min(int((age - 18) / (85 - 18) * 100), 100) if age > 45 else int((age - 18) / (85 - 18) * 50)),
                ("体重", int(min(100, max(0, (bmi - 18.5) / (35 - 18.5) * 100)))),
                ("血压", int(min(100, max(0, (sbp - 80) / (200 - 80) * 100)))),
                ("血糖", int(min(100, max(0, (glucose - 70) / (250 - 70) * 100)))),
                ("胆固醇", int(min(100, max(0, (chol - 120) / (320 - 120) * 100)))),
                ("生活习惯", int(min(100, (smoking * 40 + alcohol * 20 + (7 - activity) * 8 + stress * 3 + max(0, 7 - sleep) * 8)))),
            ]
            self._draw_radar(radar_data)

            # 建议
            recs = []
            if bmi >= 25: recs.append(("体重超标", "建议控制饮食并加强运动", C_WARNING))
            if bmi < 18.5: recs.append(("体重偏低", "建议加强营养摄入", C_PRIMARY))
            if sbp >= 130: recs.append(("血压偏高", "建议减少盐分摄入，减轻压力", C_WARNING))
            if glucose >= 100: recs.append(("血糖偏高", "建议减少糖分摄入，定期监测", C_WARNING))
            if chol >= 200: recs.append(("胆固醇偏高", "建议减少高脂肪食物摄入", C_WARNING))
            if smoking == 1: recs.append(("吸烟", "强烈建议戒烟——主要风险因素", C_DANGER))
            if sleep < 7: recs.append(("睡眠不足", "建议每晚保证 7-8 小时睡眠", C_PRIMARY))
            if activity < 3: recs.append(("运动不足", "建议每周运动至少 3 次", C_PRIMARY))
            if age > 45: recs.append(("年龄因素", "建议每年进行健康体检", C_PRIMARY))
            if not recs: recs.append(("状态良好", "各项指标均在健康范围内！请继续保持良好的生活习惯。", C_SUCCESS))

            for widget in self.recs_container.winfo_children():
                widget.destroy()
            for title, text, col in recs:
                row = tk.Frame(self.recs_container, bg="white")
                row.pack(fill="x", pady=8)

                # 美化的图标容器：带阴影的彩色圆形徽章（加大）
                icon_c = tk.Canvas(row, width=44, height=44, bg="white", highlightthickness=0)
                icon_c.pack(side="left", padx=(0, 16), pady=2)

                # 外圈浅色背景（柔和光环效果）
                icon_c.create_oval(1, 1, 43, 43,
                                   fill=mix_color(col, "#ffffff", 0.75), outline="")
                # 主彩色圆（略小）
                icon_c.create_oval(5, 5, 39, 39, fill=col, outline="")
                # 内高光效果：左上角小白色弧
                icon_c.create_arc(9, 9, 35, 35, start=45, extent=90,
                                 style="arc", outline=mix_color(col, "#ffffff", 0.6), width=3)
                # 中心图标 - 根据颜色选择不同符号
                # 绿色(低风险/success)：对勾；橙色(警告)：感叹号；红色(危险)：叉号；蓝色(primary)：i 信息
                if col == C_SUCCESS:
                    icon_c.create_line(13, 22, 19, 28, 31, 14,
                                      width=3, fill="white", smooth=False)
                elif col == C_DANGER:
                    icon_c.create_line(14, 14, 30, 30, width=3, fill="white")
                    icon_c.create_line(30, 14, 14, 30, width=3, fill="white")
                elif col == C_WARNING:
                    icon_c.create_rectangle(20, 8, 24, 24, fill="white", outline="")
                    icon_c.create_rectangle(20, 26, 24, 32, fill="white", outline="")
                else:  # C_PRIMARY
                    icon_c.create_rectangle(20, 8, 24, 16, fill="white", outline="")
                    icon_c.create_rectangle(20, 17, 24, 32, fill="white", outline="")

                text_frame = tk.Frame(row, bg="white")
                text_frame.pack(side="left", fill="x", expand=True)
                tk.Label(text_frame, text=title, font=("微软雅黑", 12, "bold"),
                        bg="white", fg=C_TEXT_PRIMARY, anchor="w").pack(anchor="w")
                tk.Label(text_frame, text=text, font=("微软雅黑", 11),
                        bg="white", fg=C_TEXT_SECOND, anchor="w", wraplength=460, justify="left").pack(anchor="w")
        except ValueError as e:
            messagebox.showerror("输入错误", "请检查输入的数字：\n" + str(e))
    
    # ------ 保存到数据库 ------
    def _save_to_database(self, age, height, weight, bmi, sbp, dbp, glucose, chol,
                          sleep, activity, stress, smoking, alcohol, family,
                          score, level, desc):
        conn = self._get_db_connection()
        if not conn:
            return
        
        id_card = self.id_card_entry.get().strip()
        name = self.name_entry.get().strip()
        
        if not id_card or not name:
            return
        
        gender = ""
        g_val = self.gender_var.get()
        if g_val == 1:
            gender = "男"
        elif g_val == 2:
            gender = "女"
        
        try:
            cursor = conn.cursor()
            
            cursor.execute("SELECT id FROM patients WHERE id_card = ?", (id_card,))
            existing = cursor.fetchone()
            if existing:
                cursor.execute("""
                    UPDATE patients SET name = ?, gender = ?, update_time = CURRENT_TIMESTAMP WHERE id_card = ?
                """, (name, gender, id_card))
                patient_id = existing[0]
            else:
                cursor.execute("""
                    INSERT INTO patients (name, id_card, gender) VALUES (?, ?, ?)
                """, (name, id_card, gender))
                patient_id = cursor.lastrowid
            
            cursor.execute("""
                INSERT INTO risk_records (patient_id, age, height, weight, bmi, sbp, dbp, 
                                        glucose, cholesterol, sleep, activity, stress, 
                                        smoking, alcohol, family, score, level, desc_text)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (patient_id, age, height, weight, bmi, sbp, dbp, glucose, chol, 
                  sleep, activity, stress, smoking, alcohol, family, score, level, desc))
            
            conn.commit()
            cursor.close()
        except Exception:
            try:
                conn.rollback()
            except Exception:
                pass

    # ------ 数字滚动动画 ------
    def _animate_score(self, target_score, color):
        steps = 30
        total_ms = 900
        delay = total_ms // steps

        def _step(step, current_score):
            if step > steps:
                self._draw_score(target_score, color)
                return

            # 使用 easeOutQuad 缓动，让动画更自然（开始快，结束慢）
            t = step / steps
            eased = 1 - (1 - t) ** 2
            display_score = int(round(target_score * eased))

            # 根据当前分数决定颜色
            cur_level, cur_color, _desc, _light = risk_info(display_score)
            self._draw_score(display_score, cur_color)

            self.after(delay, lambda: _step(step + 1, display_score))

        _step(1, 0)

    # ------ 雷达图绘制 ------
    def _draw_radar(self, data):
        """
        绘制 6 维健康指标雷达图
        data: [(label, score), ...]，score 范围 0-100。为 None 时绘制空状态
        """
        c = self.radar_canvas
        c.delete("all")
        w = 480
        h = 380
        cx, cy = w // 2, h // 2
        r = 135

        if not data:
            # 空状态
            c.create_text(cx, cy - 10, text="暂无数据",
                         font=("微软雅黑", 16), fill=C_TEXT_MUTED)
            c.create_text(cx, cy + 22, text="请先完成风险评估",
                         font=("微软雅黑", 12), fill=C_TEXT_MUTED)
            return

        n = len(data)
        # 绘制背景网格（3 圈）
        for grid_level in [0.33, 0.66, 1.0]:
            pts = []
            for i in range(n):
                angle = math.radians(-90 + 360 * i / n)
                x = cx + r * grid_level * math.cos(angle)
                y = cy + r * grid_level * math.sin(angle)
                pts.extend([x, y])
            # 闭合多边形
            pts.extend(pts[:2])
            c.create_line(*pts, fill=mix_color(C_PRIMARY, "#ffffff", 0.82),
                         width=2, dash=(3, 4))

        # 绘制中心线（从中心到每个顶点）
        for i in range(n):
            angle = math.radians(-90 + 360 * i / n)
            x = cx + r * math.cos(angle)
            y = cy + r * math.sin(angle)
            c.create_line(cx, cy, x, y,
                         fill=mix_color(C_PRIMARY, "#ffffff", 0.82), width=2, dash=(3, 4))

        # 绘制数据多边形
        poly_pts = []
        for i, (label, score) in enumerate(data):
            angle = math.radians(-90 + 360 * i / n)
            ratio = min(max(score / 100, 0), 1)
            x = cx + r * ratio * math.cos(angle)
            y = cy + r * ratio * math.sin(angle)
            poly_pts.extend([x, y])
        poly_pts.extend(poly_pts[:2])

        # 填充区域（半透明颜色）
        if hasattr(self, "_last_predict"):
            cur_score = self._last_predict["score"]
            if cur_score < 30:
                fill_color = mix_color(C_SUCCESS, "#ffffff", 0.5)
                outline_color = C_SUCCESS
            elif cur_score < 60:
                fill_color = mix_color(C_WARNING, "#ffffff", 0.5)
                outline_color = C_WARNING
            else:
                fill_color = mix_color(C_DANGER, "#ffffff", 0.5)
                outline_color = C_DANGER
        else:
            fill_color = mix_color(C_PRIMARY, "#ffffff", 0.5)
            outline_color = C_PRIMARY

        c.create_polygon(*poly_pts, fill=fill_color, outline=outline_color, width=3)

        # 绘制每个数据点（小圆）
        for i in range(0, len(poly_pts) - 2, 2):
            x, y = poly_pts[i], poly_pts[i + 1]
            c.create_oval(x - 7, y - 7, x + 7, y + 7,
                         fill=outline_color, outline="white", width=3)

        # 绘制每个维度的标签和数值
        for i, (label, score) in enumerate(data):
            angle = math.radians(-90 + 360 * i / n)
            lx = cx + (r + 32) * math.cos(angle)
            ly = cy + (r + 32) * math.sin(angle)
            c.create_text(lx, ly - 10, text=label,
                         font=("微软雅黑", 12, "bold"), fill=C_TEXT_PRIMARY)
            c.create_text(lx, ly + 14, text=str(score),
                         font=("微软雅黑", 11), fill=C_TEXT_SECOND)

    # ------ 保存到数据库（同时生成报告）------
    def _save_to_db_and_report(self):
        if not hasattr(self, "_last_predict") or not self._last_predict:
            messagebox.showinfo("提示", "请先完成一次风险评估，然后再保存")
            return
        
        id_card = self.id_card_entry.get().strip()
        name = self.name_entry.get().strip()
        
        if not id_card or not name:
            messagebox.showwarning("提示", "请先填写个人信息（姓名和身份证号）")
            return
        
        data = self._last_predict
        conn = self._get_db_connection()
        if conn:
            try:
                cursor = conn.cursor()
                
                cursor.execute("SELECT id FROM patients WHERE id_card = ?", (id_card,))
                existing = cursor.fetchone()
                if existing:
                    gender = ""
                    g_val = self.gender_var.get()
                    if g_val == 1:
                        gender = "男"
                    elif g_val == 2:
                        gender = "女"
                    cursor.execute("""
                        UPDATE patients SET name = ?, gender = ?, update_time = CURRENT_TIMESTAMP WHERE id_card = ?
                    """, (name, gender, id_card))
                    patient_id = existing[0]
                else:
                    gender = ""
                    g_val = self.gender_var.get()
                    if g_val == 1:
                        gender = "男"
                    elif g_val == 2:
                        gender = "女"
                    cursor.execute("""
                        INSERT INTO patients (name, id_card, gender) VALUES (?, ?, ?)
                    """, (name, id_card, gender))
                    patient_id = cursor.lastrowid
                
                cursor.execute("""
                    INSERT INTO risk_records (patient_id, age, bmi, sbp, dbp, glucose, cholesterol, 
                                            sleep, activity, stress, smoking, alcohol, family, 
                                            score, level, desc_text)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (patient_id, data["age"], data["bmi"], data["sbp"], data["dbp"], 
                      data["glucose"], data["chol"], data["sleep"], data["activity"], 
                      data["stress"], data["smoking"], data["alcohol"], data["family"], 
                      data["score"], data["level"], data["desc"]))
                
                conn.commit()
                cursor.close()
                messagebox.showinfo("成功", "数据已保存到数据库！")
            except Exception as e:
                try:
                    conn.rollback()
                except Exception:
                    pass
                messagebox.showerror("保存失败", str(e))
                return
        
        self._save_report()
    
    # ------ 保存健康报告 ------
    def _save_report(self):
        if not hasattr(self, "_last_predict") or not self._last_predict:
            messagebox.showinfo("提示", "请先完成一次风险评估，然后再保存报告")
            return

        data = self._last_predict
        try:
            path = filedialog.asksaveasfilename(
                defaultextension=".txt",
                initialfile="健康风险评估报告_" + data["time"].replace(":", "").replace(" ", "_").replace("-", "") + ".txt",
                filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")]
            )
            if not path:
                return

            # 生成报告内容
            report_lines = []
            report_lines.append("=" * 60)
            report_lines.append("慢性病风险预测与可视化分析平台 - 个人健康评估报告")
            report_lines.append("=" * 60)
            report_lines.append("")
            report_lines.append("生成时间: " + data["time"].strftime("%Y-%m-%d %H:%M:%S"))
            report_lines.append("")
            report_lines.append("-" * 60)
            report_lines.append("一、基本信息")
            report_lines.append("-" * 60)
            report_lines.append("  年龄:          %.0f 岁" % data["age"])
            report_lines.append("  体重指数(BMI): %.1f" % data["bmi"])
            report_lines.append("  血压:          %.0f / %.0f mmHg" % (data["sbp"], data["dbp"]))
            report_lines.append("  空腹血糖:      %.0f mg/dL" % data["glucose"])
            report_lines.append("  总胆固醇:      %.0f mg/dL" % data["chol"])
            report_lines.append("  每周运动次数:  %d 次" % data["activity"])
            report_lines.append("  压力水平:      %d / 10" % data["stress"])
            report_lines.append("  平均睡眠:      %.1f 小时/晚" % data["sleep"])
            report_lines.append("  吸烟:          %s" % ("是" if data["smoking"] else "否"))
            report_lines.append("  饮酒:          %s" % ("是" if data["alcohol"] else "否"))
            report_lines.append("  家族病史:      %s" % ("有" if data["family"] else "无"))
            report_lines.append("")
            report_lines.append("-" * 60)
            report_lines.append("二、风险评估结果")
            report_lines.append("-" * 60)
            report_lines.append("  综合风险分数: %d / 100" % data["score"])
            report_lines.append("  风险等级:     " + data["level"])
            report_lines.append("  评估说明:     " + data["desc"])
            report_lines.append("")
            report_lines.append("-" * 60)
            report_lines.append("三、健康建议")
            report_lines.append("-" * 60)

            bmi = data["bmi"]
            if bmi >= 25:
                report_lines.append("  [体重超标] 建议控制饮食并加强运动，保持健康体重。")
            if bmi < 18.5:
                report_lines.append("  [体重偏低] 建议加强营养摄入，合理搭配饮食。")
            if data["sbp"] >= 130:
                report_lines.append("  [血压偏高] 建议减少盐分摄入，减轻压力，保持规律作息。")
            if data["glucose"] >= 100:
                report_lines.append("  [血糖偏高] 建议减少糖分摄入，控制碳水化合物摄入量，并定期监测。")
            if data["chol"] >= 200:
                report_lines.append("  [胆固醇偏高] 建议减少高脂肪食物摄入，增加膳食纤维。")
            if data["smoking"] == 1:
                report_lines.append("  [吸烟] 强烈建议戒烟，吸烟是多种慢性病主要风险因素。")
            if data["sleep"] < 7:
                report_lines.append("  [睡眠不足] 建议每晚保证 7-8 小时高质量睡眠。")
            if data["activity"] < 3:
                report_lines.append("  [运动不足] 建议每周至少进行 3 次有氧运动，每次 30 分钟以上。")
            if data["age"] > 45:
                report_lines.append("  [年龄因素] 中年后建议每年进行一次全面健康体检。")

            # 如果没有异常项
            if bmi < 25 and bmi >= 18.5 and data["sbp"] < 130 and data["glucose"] < 100 and \
               data["chol"] < 200 and data["smoking"] == 0 and data["sleep"] >= 7 and \
               data["activity"] >= 3:
                report_lines.append("  [状态良好] 各项指标均在健康范围内，请继续保持良好的生活习惯！")

            report_lines.append("")
            report_lines.append("=" * 60)
            report_lines.append("本报告由慢性病风险预测与可视化分析平台自动生成")
            report_lines.append("仅供参考，具体健康问题请咨询专业医生")
            report_lines.append("=" * 60)

            with open(path, "w", encoding="utf-8") as f:
                f.write("\n".join(report_lines))

            messagebox.showinfo("成功", "报告已保存到:\n" + path)
        except Exception as e:
            messagebox.showerror("保存失败", str(e))

    # ------ 历史记录（JSON 持久化） ------
    def _load_history(self):
        try:
            if os.path.exists(self._history_file):
                with open(self._history_file, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass
        return []

    def _save_history(self):
        try:
            with open(self._history_file, "w", encoding="utf-8") as f:
                json.dump(self._history, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    # ------ CSV 导出 ------
    def _export_csv(self):
        if not self._history:
            messagebox.showinfo("提示", "暂无历史数据，无法导出 CSV。\n请先完成至少一次风险预测。")
            return

        try:
            path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                initialfile="健康风险数据_" + datetime.datetime.now().strftime("%Y%m%d_%H%M%S") + ".csv",
                filetypes=[("CSV 文件", "*.csv"), ("所有文件", "*.*")]
            )
            if not path:
                return

            headers = ["时间", "年龄", "BMI", "收缩压", "舒张压", "血糖(mg/dL)",
                       "胆固醇(mg/dL)", "吸烟", "饮酒", "运动(次/周)", "家族病史",
                       "压力(0-10)", "睡眠(小时)", "风险分数", "风险等级", "描述"]

            with open(path, "w", encoding="utf-8-sig", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(headers)
                for rec in self._history:
                    row = [
                        rec.get("time", ""),
                        rec.get("age", ""),
                        rec.get("bmi", ""),
                        rec.get("sbp", ""),
                        rec.get("dbp", ""),
                        rec.get("glucose", ""),
                        rec.get("chol", ""),
                        "是" if rec.get("smoking") == 1 else "否",
                        "是" if rec.get("alcohol") == 1 else "否",
                        rec.get("activity", ""),
                        "有" if rec.get("family") == 1 else "无",
                        rec.get("stress", ""),
                        rec.get("sleep", ""),
                        rec.get("score", ""),
                        rec.get("level", ""),
                        rec.get("desc", "")
                    ]
                    writer.writerow(row)

            messagebox.showinfo("成功", "已导出 " + str(len(self._history)) + " 条记录到 CSV 文件:\n" + path)
        except Exception as e:
            messagebox.showerror("导出失败", str(e))

    def _reset_predict(self):
        defaults = {"age": "45", "height": "170", "weight": "70", "sbp": "125",
                    "dbp": "80", "glucose": "100", "cholesterol": "200",
                    "sleep": "7", "activity": "3", "stress": "5"}
        for k, v in defaults.items():
            self.entries[k].delete(0, tk.END)
            self.entries[k].insert(0, v)
        self.smoke_var.set(0)
        self.alcohol_var.set(0)
        self.family_var.set(0)
        self.result_title.config(text="等待数据计算...", fg=C_TEXT_MUTED)
        self._draw_score(0, C_TEXT_MUTED)
        self.result_desc.config(text="请在左侧输入您的健康数据，然后点击蓝色按钮获取评估结果和健康建议",
                               fg=C_TEXT_SECOND)
        self._render_empty_recs()
        self._draw_radar(None)  # 清空雷达图
        self._last_predict = None

    # ============ 标签页 2: 数据分析 ============
    def _build_analysis(self):
        t = self._tab_analysis

        # 工具栏
        ctrl_shadow = tk.Frame(t, bg=C_SHADOW)
        ctrl_shadow.pack(fill="x", padx=6, pady=(8, 8))
        ctrl_border = tk.Frame(ctrl_shadow, bg=C_BORDER)
        ctrl_border.pack(fill="x", padx=(0, 2), pady=(0, 2))
        ctrl = tk.Frame(ctrl_border, bg="white", padx=20, pady=14)
        ctrl.pack(fill="x", padx=1, pady=1)

        tk.Label(ctrl, text="🎯 样本数量:", font=("微软雅黑", 10, "bold"),
                 bg="white", fg=C_TEXT_PRIMARY).pack(side="left", padx=(0, 8))
        self.data_n = tk.StringVar(value="500")
        combo = ttk.Combobox(ctrl, textvariable=self.data_n,
                               values=["100", "200", "500", "1000", "2000", "5000"],
                               state="readonly", width=10)
        combo.pack(side="left", padx=(0, 16))

        self._make_button(ctrl, "📊 生成样本数据", self._do_analysis, bg=C_PRIMARY).pack(side="left", padx=6)
        self._make_button(ctrl, "📤 导出数据", self._export_csv, bg=C_SUCCESS).pack(side="left", padx=6)
        self._make_button(ctrl, "📥 导入数据", self._import_csv, bg=C_ACCENT).pack(side="left", padx=6)
        self._make_button(ctrl, "📈 查看健康趋势", self._show_trend, bg=C_WARNING).pack(side="left", padx=6)
        self._make_button(ctrl, "🗑️ 清除历史", self._clear_history, bg=C_DANGER).pack(side="left", padx=6)

        # 主体
        self.analysis_body = tk.Frame(t, bg=C_BG)
        self.analysis_body.pack(fill="both", expand=True, padx=4, pady=4)
        self._render_analysis_hint()

    def _render_analysis_hint(self):
        for w in self.analysis_body.winfo_children(): w.destroy()
        hint_shadow = tk.Frame(self.analysis_body, bg=C_SHADOW)
        hint_shadow.pack(fill="x", pady=40)
        hint_border = tk.Frame(hint_shadow, bg=C_BORDER)
        hint_border.pack(fill="x", padx=(0, 2), pady=(0, 2))
        ph = tk.Frame(hint_border, bg="white", padx=40, pady=40)
        ph.pack(fill="x", padx=1, pady=1)

        icon = tk.Canvas(ph, width=80, height=80, bg="white", highlightthickness=0)
        icon.pack(pady=(10, 16))
        icon.create_oval(4, 4, 76, 76, fill=C_SUCCESS_LIGHT, outline="")
        icon.create_rectangle(22, 28, 34, 58, fill=C_SUCCESS, outline="")
        icon.create_rectangle(36, 38, 48, 58, fill=C_SUCCESS, outline="")
        icon.create_rectangle(50, 22, 62, 58, fill=C_SUCCESS, outline="")
        tk.Label(ph, text="暂无数据", font=("微软雅黑", 18, "bold"),
                 bg="white", fg=C_TEXT_PRIMARY).pack(pady=(0, 4))
        tk.Label(ph, text="点击上方『生成样本数据』开始分析，或导入您自己的 CSV 数据文件",
                 font=("微软雅黑", 10), bg="white", fg=C_TEXT_MUTED).pack()

    def _do_analysis(self):
        try:
            n = int(self.data_n.get())
            self.sample_data = generate_samples(n)
            self.stats = analyze(self.sample_data)
            self._render_analysis()
        except Exception as e:
            messagebox.showerror("错误", str(e))

    def _render_analysis(self):
        for w in self.analysis_body.winfo_children(): w.destroy()
        s = self.stats

        # KPI 行
        kpi_row = tk.Frame(self.analysis_body, bg=C_BG)
        kpi_row.pack(fill="x", pady=(4, 6))
        kpis = [
            ("总样本数", str(s["total"]) + " 条", C_PRIMARY),
            ("低风险", str(s["low"]) + " 人", C_SUCCESS),
            ("中等风险", str(s["medium"]) + " 人", C_WARNING),
            ("高风险", str(s["high"]) + " 人", C_DANGER),
            ("平均分数", str(s["avg_score"]) + " 分", C_ACCENT),
        ]
        for title, value, color in kpis:
            outer = tk.Frame(kpi_row, bg=C_SHADOW)
            outer.pack(side="left", fill="x", expand=True, padx=4, pady=4)
            border = tk.Frame(outer, bg=C_BORDER)
            border.pack(fill="x", expand=True, padx=(0, 2), pady=(0, 2))
            card = tk.Frame(border, bg="white", padx=14, pady=14)
            card.pack(fill="x", expand=True, padx=1, pady=1)
            top = tk.Frame(card, bg="white")
            top.pack(fill="x")

            # 美化的小图标：圆形徽章
            dot = tk.Canvas(top, width=22, height=22, bg="white", highlightthickness=0)
            dot.pack(side="left", padx=(0, 8))
            dot.create_oval(0, 0, 22, 22,
                           fill=mix_color(color, "#ffffff", 0.7), outline="")
            dot.create_oval(3, 3, 19, 19, fill=color, outline="")

            tk.Label(top, text=title, font=("微软雅黑", 9), bg="white", fg=C_TEXT_MUTED).pack(side="left")
            tk.Label(card, text=value, font=("微软雅黑", 18, "bold"),
                    bg="white", fg=color).pack(anchor="w", pady=(6, 0))

        # 第一行：饼图 + 指标
        row1 = tk.Frame(self.analysis_body, bg=C_BG)
        row1.pack(fill="both", expand=True, pady=4)

        pie_shadow = tk.Frame(row1, bg=C_SHADOW)
        pie_shadow.pack(side="left", fill="both", expand=True, padx=4)
        pie_border = tk.Frame(pie_shadow, bg=C_BORDER)
        pie_border.pack(fill="both", expand=True, padx=(0, 2), pady=(0, 2))
        pie_card = tk.Frame(pie_border, bg="white", padx=20, pady=18)
        pie_card.pack(fill="both", expand=True, padx=1, pady=1)
        self._card_title(pie_card, "🎯 风险分布", "按风险等级统计的人数分布")
        pie_canvas = tk.Canvas(pie_card, height=240, bg="white", highlightthickness=0)
        pie_canvas.pack(fill="x", pady=10)
        self._draw_analysis_pie(pie_canvas, s)

        stat_shadow = tk.Frame(row1, bg=C_SHADOW)
        stat_shadow.pack(side="left", fill="both", expand=True, padx=4)
        stat_border = tk.Frame(stat_shadow, bg=C_BORDER)
        stat_border.pack(fill="both", expand=True, padx=(0, 2), pady=(0, 2))
        stat_card = tk.Frame(stat_border, bg="white", padx=20, pady=18)
        stat_card.pack(fill="both", expand=True, padx=1, pady=1)
        self._card_title(stat_card, "📋 统计指标", "数据集中的关键健康指标平均值")
        stats_data = [
            ("平均年龄", str(s["avg_age"]) + " 岁", C_PRIMARY),
            ("平均体重指数", str(s["avg_bmi"]), C_ACCENT),
            ("平均血糖", str(s["avg_glucose"]) + " mg/dL", C_WARNING),
            ("平均胆固醇", str(s["avg_chol"]) + " mg/dL", C_DANGER),
            ("吸烟率", str(s["smoking_rate"]) + " %", "#8b5cf6"),
            ("平均风险分数", str(s["avg_score"]) + " / 100", C_PRIMARY),
        ]
        for name, value, color in stats_data:
            row = tk.Frame(stat_card, bg="white")
            row.pack(fill="x", pady=4)
            # 美化的圆形小图标
            dot = tk.Canvas(row, width=20, height=20, bg="white", highlightthickness=0)
            dot.pack(side="left", padx=(2, 10), pady=4)
            dot.create_oval(0, 0, 20, 20,
                           fill=mix_color(color, "#ffffff", 0.7), outline="")
            dot.create_oval(3, 3, 17, 17, fill=color, outline="")
            tk.Label(row, text=name, font=("微软雅黑", 10), bg="white", fg=C_TEXT_SECOND).pack(side="left")
            tk.Label(row, text=value, font=("微软雅黑", 11, "bold"),
                    bg="white", fg=C_TEXT_PRIMARY).pack(side="right")

        # 第二行：两个柱状图
        row2 = tk.Frame(self.analysis_body, bg=C_BG)
        row2.pack(fill="both", expand=True, pady=4)
        self._bar_chart(row2, "📊 不同年龄组的平均风险分数", self.stats["age_groups"], C_PRIMARY)
        self._bar_chart(row2, "⚖️  不同体重指数组的平均风险分数", self.stats["bmi_groups"], "#8b5cf6")

        # 第三行：相关性
        corr_shadow = tk.Frame(self.analysis_body, bg=C_SHADOW)
        corr_shadow.pack(fill="x", pady=4)
        corr_border = tk.Frame(corr_shadow, bg=C_BORDER)
        corr_border.pack(fill="x", padx=(0, 2), pady=(0, 2))
        corr_card = tk.Frame(corr_border, bg="white", padx=24, pady=18)
        corr_card.pack(fill="x", padx=1, pady=1)
        self._card_title(corr_card, "🔗 各指标与风险分数的相关性", "数值越高表示该指标与风险分数的相关性越强")

        corr_data = {
            "年龄": round(sum(d["age"]*d["score"] for d in self.sample_data)/len(self.sample_data) -
                         (sum(d["age"] for d in self.sample_data)/len(self.sample_data)) *
                         (sum(d["score"] for d in self.sample_data)/len(self.sample_data)), 2),
            "体重指数": round(sum(d["bmi"]*d["score"] for d in self.sample_data)/len(self.sample_data) -
                            (sum(d["bmi"] for d in self.sample_data)/len(self.sample_data)) *
                            (sum(d["score"] for d in self.sample_data)/len(self.sample_data)), 2),
            "血糖": round(sum(d["glucose"]*d["score"] for d in self.sample_data)/len(self.sample_data) -
                          (sum(d["glucose"] for d in self.sample_data)/len(self.sample_data)) *
                          (sum(d["score"] for d in self.sample_data)/len(self.sample_data)), 2),
            "血压": round(sum(d["sbp"]*d["score"] for d in self.sample_data)/len(self.sample_data) -
                         (sum(d["sbp"] for d in self.sample_data)/len(self.sample_data)) *
                         (sum(d["score"] for d in self.sample_data)/len(self.sample_data)), 2),
            "胆固醇": round(sum(d["cholesterol"]*d["score"] for d in self.sample_data)/len(self.sample_data) -
                           (sum(d["cholesterol"] for d in self.sample_data)/len(self.sample_data)) *
                           (sum(d["score"] for d in self.sample_data)/len(self.sample_data)), 2),
        }
        cf = tk.Frame(corr_card, bg="white")
        cf.pack(fill="x", pady=10)
        max_val = max(abs(v) for v in corr_data.values()) if corr_data else 1
        icons = {"年龄": "👤", "体重指数": "⚖️", "血糖": "🩸", "血压": "💓", "胆固醇": "🧪"}
        for idx, (label, val) in enumerate(corr_data.items()):
            cell = tk.Frame(cf, bg="#f8fafc", highlightthickness=1, highlightbackground="#e2e8f0")
            cell.grid(row=0, column=idx, sticky="nsew", padx=5, pady=4, ipady=10)
            cf.grid_columnconfigure(idx, weight=1)
            tk.Label(cell, text=icons.get(label, "📊"), font=("微软雅黑", 18),
                    bg="#f8fafc").pack(pady=(8, 2))
            tk.Label(cell, text=label, font=("微软雅黑", 10, "bold"),
                    bg="#f8fafc", fg=C_TEXT_PRIMARY).pack()
            tk.Label(cell, text=("%+.2f" % val), font=("微软雅黑", 18, "bold"),
                    bg="#f8fafc", fg=(C_DANGER if val > 0 else C_SUCCESS)).pack(pady=4)
            # 进度条
            bar_w = 140
            bar_canvas = tk.Canvas(cell, width=bar_w, height=8, bg="#f8fafc", highlightthickness=0)
            bar_canvas.pack(pady=(4, 8))
            fill_w = int((abs(val) / max_val) * (bar_w - 20)) if max_val > 0 else 0
            bar_canvas.create_rectangle(10, 1, bar_w - 10, 7, fill=mix_color("#e2e8f0", "#cbd5e1", 0.5), outline="")
            bar_color = C_DANGER if val > 0 else C_SUCCESS
            bar_canvas.create_rectangle(10, 1, 10 + fill_w, 7, fill=bar_color, outline="")

    def _card_title(self, parent, title, subtitle=""):
        head = tk.Frame(parent, bg="white")
        head.pack(fill="x", pady=(0, 10))
        tk.Label(head, text=title, font=("微软雅黑", 12, "bold"),
                 bg="white", fg=C_TEXT_PRIMARY).pack(side="left")
        if subtitle:
            tk.Label(head, text=subtitle, font=("微软雅黑", 8),
                     bg="white", fg=C_TEXT_MUTED).pack(side="left", padx=10, pady=2)
        tk.Frame(parent, bg=C_BORDER, height=1).pack(fill="x", pady=(0, 8))

    def _draw_analysis_pie(self, canvas, s):
        canvas.update()
        w = canvas.winfo_width()
        if w < 2: w = 600
        total = s["total"]
        segs = [("低风险", s["low"], C_SUCCESS), ("中等风险", s["medium"], C_WARNING), ("高风险", s["high"], C_DANGER)]

        cx = 140
        cy = 120
        r = 70

        # 背景圆
        canvas.create_oval(cx-r-8, cy-r-8, cx+r+8, cy+r+8, fill="#f8fafc", outline="")

        start = 90
        for label, n, color in segs:
            extent = -360.0 * n / total if total > 0 else 0
            if extent != 0:
                canvas.create_arc(cx-r, cy-r, cx+r, cy+r,
                                  start=start, extent=extent, fill=color, outline="white", width=4)
                # 文本
                mid_angle = start + extent / 2
                rad = math.radians(mid_angle)
                tx = cx + int(r * 0.55 * math.cos(rad))
                ty = cy - int(r * 0.55 * math.sin(rad))
                pct = "%.0f%%" % (100.0 * n / total) if total > 0 else "0%"
                canvas.create_text(tx, ty, text=pct, font=("微软雅黑", 11, "bold"), fill="white")
            start += extent

        # 中心白圆
        canvas.create_oval(cx-38, cy-38, cx+38, cy+38, fill="white", outline="#e2e8f0", width=2)
        canvas.create_text(cx, cy-4, text=str(total), font=("微软雅黑", 18, "bold"), fill=C_TEXT_PRIMARY)
        canvas.create_text(cx, cy+16, text="总人数", font=("微软雅黑", 9), fill=C_TEXT_MUTED)

        # 右侧图例
        legend_x0 = cx + r + 80
        y0 = 40
        for i, (label, n, color) in enumerate(segs):
            y = y0 + i * 48
            canvas.create_rectangle(legend_x0, y, legend_x0 + 220, y + 40,
                                   fill="#f8fafc", outline="#e2e8f0", width=1)
            # 颜色条
            canvas.create_rectangle(legend_x0, y, legend_x0 + 5, y + 40, fill=color, outline="")
            canvas.create_text(legend_x0 + 18, y + 13, text=label,
                              font=("微软雅黑", 10, "bold"), fill=C_TEXT_PRIMARY, anchor="w")
            pct = "%.1f%%" % (100.0 * n / total) if total > 0 else "0.0%"
            canvas.create_text(legend_x0 + 18, y + 28, text=str(n) + " 人  ·  " + pct,
                              font=("微软雅黑", 9), fill=C_TEXT_MUTED, anchor="w")

    def _bar_chart(self, parent, title, data, color):
        outer = tk.Frame(parent, bg=C_SHADOW)
        outer.pack(side="left", fill="both", expand=True, padx=4)
        border = tk.Frame(outer, bg=C_BORDER)
        border.pack(fill="both", expand=True, padx=(0, 2), pady=(0, 2))
        card = tk.Frame(border, bg="white", padx=20, pady=18)
        card.pack(fill="both", expand=True, padx=1, pady=1)
        self._card_title(card, title, "")
        canvas = tk.Canvas(card, height=210, bg="white", highlightthickness=0)
        canvas.pack(fill="x", pady=6)

        items = list(data.items())
        max_v = max((v for _, v in items), default=1)
        if max_v == 0: max_v = 1

        canvas.update()
        w = canvas.winfo_width()
        if w < 10: w = 500
        h = 210
        ml, mr, mt, mb = 50, 20, 10, 40
        chart_w = w - ml - mr
        chart_h = h - mt - mb

        # 网格线
        for g in range(5):
            y = mt + chart_h * g // 4
            canvas.create_line(ml, y, w-mr, y, fill=C_BORDER, dash=(3, 3))
            val = max_v * (1 - g/4)
            canvas.create_text(ml-8, y, text=str(round(val, 1)),
                             font=("微软雅黑", 8), fill=C_TEXT_MUTED, anchor="e")

        # 柱子
        bw = chart_w / len(items) * 0.55
        gap = chart_w / len(items) * 0.45
        for i, (lbl, v) in enumerate(items):
            x0 = ml + i * (bw + gap) + gap/2
            x1 = x0 + bw
            bh = chart_h * v / max_v
            y0 = mt + chart_h - bh
            y1 = mt + chart_h

            # 渐变
            for seg in range(12):
                sy0 = y0 + bh * seg / 12
                sy1 = y0 + bh * (seg + 1) / 12
                scol = mix_color(color, "#ffffff", seg/12 * 0.4)
                canvas.create_rectangle(x0, sy0, x1, sy1, fill=scol, outline="")
            # 顶部高光
            canvas.create_rectangle(x0, y0, x1, y0 + 3, fill=mix_color(color, "#ffffff", 0.6), outline="")
            canvas.create_text((x0+x1)//2, y0 - 10, text=str(v),
                             font=("微软雅黑", 10, "bold"), fill=color)
            canvas.create_text((x0+x1)//2, y1 + 14, text=lbl,
                             font=("微软雅黑", 9, "bold"), fill=C_TEXT_PRIMARY)

    # ============ 标签页 3: 数据可视化 ============
    def _build_viz(self):
        t = self._tab_viz

        # 工具栏
        ctrl_shadow = tk.Frame(t, bg=C_SHADOW)
        ctrl_shadow.pack(fill="x", padx=6, pady=(8, 8))
        ctrl_border = tk.Frame(ctrl_shadow, bg=C_BORDER)
        ctrl_border.pack(fill="x", padx=(0, 2), pady=(0, 2))
        ctrl = tk.Frame(ctrl_border, bg="white", padx=20, pady=14)
        ctrl.pack(fill="x", padx=1, pady=1)

        self._make_button(ctrl, "📊 生成样本数据", self._viz_gen, bg=C_PRIMARY).pack(side="left", padx=6)

        tk.Label(ctrl, text="  图表类型:", font=("微软雅黑", 10, "bold"),
                 bg="white", fg=C_TEXT_PRIMARY).pack(side="left", padx=(16, 8))

        self.viz_type = tk.StringVar(value="pie")
        chart_options = [("饼图-风险分布", "pie"), ("柱状图-年龄组", "bar_age"),
                        ("柱状图-体重指数组", "bar_bmi"), ("散点图-年龄vs分数", "scatter"),
                        ("直方图-分数分布", "hist")]
        for text, val in chart_options:
            rb = tk.Radiobutton(ctrl, text=text, variable=self.viz_type, value=val,
                               bg="white", fg=C_TEXT_SECOND, selectcolor="#dbeafe",
                               activebackground="#dbeafe", activeforeground=C_PRIMARY,
                               font=("微软雅黑", 9), indicatoron=False,
                               relief="flat", bd=1, padx=12, pady=6, cursor="hand2",
                               command=self._redraw_viz)
            rb.pack(side="left", padx=3)

        # 主画布
        main_shadow = tk.Frame(t, bg=C_SHADOW)
        main_shadow.pack(fill="both", expand=True, padx=6, pady=6)
        main_border = tk.Frame(main_shadow, bg=C_BORDER)
        main_border.pack(fill="both", expand=True, padx=(0, 2), pady=(0, 2))
        main_card = tk.Frame(main_border, bg="white", padx=20, pady=18)
        main_card.pack(fill="both", expand=True, padx=1, pady=1)
        self._card_title(main_card, "🎨 数据可视化", "通过不同图表类型直观展示数据分布")

        self.viz_canvas = tk.Canvas(main_card, bg="white", highlightthickness=0)
        self.viz_canvas.pack(fill="both", expand=True, pady=6)
        self.viz_canvas.bind("<Configure>", lambda e: self._redraw_viz())
        self._viz_hint()

    def _viz_hint(self):
        c = self.viz_canvas
        c.delete("all")
        w = c.winfo_width()
        h = c.winfo_height()
        if w < 10: w, h = 700, 400
        c.create_oval(w//2 - 80, h//2 - 80, w//2 + 80, h//2 + 80, fill=C_SUCCESS_LIGHT, outline="")
        c.create_text(w//2, h//2 - 10, text="点击上方『生成样本数据』开始可视化",
                     font=("微软雅黑", 14, "bold"), fill=C_TEXT_PRIMARY)
        c.create_text(w//2, h//2 + 20, text="这将生成 500 条模拟患者记录",
                     font=("微软雅黑", 10), fill=C_TEXT_MUTED)

    def _viz_gen(self):
        self.sample_data = generate_samples(500)
        self.stats = analyze(self.sample_data)
        self._redraw_viz()

    def _redraw_viz(self):
        if not self.stats:
            self._viz_hint()
            return
        c = self.viz_canvas
        c.delete("all")
        w = c.winfo_width()
        h = c.winfo_height()
        if w < 10: return
        tv = self.viz_type.get()
        if tv == "pie": self._draw_viz_pie(c, w, h)
        elif tv == "bar_age": self._draw_viz_bar(c, w, h, self.stats["age_groups"], "不同年龄组的平均风险分数", C_PRIMARY)
        elif tv == "bar_bmi": self._draw_viz_bar(c, w, h, self.stats["bmi_groups"], "不同体重指数组的平均风险分数", "#8b5cf6")
        elif tv == "scatter": self._draw_viz_scatter(c, w, h)
        elif tv == "hist": self._draw_viz_hist(c, w, h)

    def _draw_viz_pie(self, c, w, h):
        total = self.stats["total"]
        segs = [("低风险", self.stats["low"], C_SUCCESS),
                ("中等风险", self.stats["medium"], C_WARNING),
                ("高风险", self.stats["high"], C_DANGER)]
        cx, cy = w // 3, h // 2
        r = min(w, h) // 3
        if r > 120: r = 120

        c.create_oval(cx-r-10, cy-r-10, cx+r+10, cy+r+10, fill="#f8fafc", outline="")

        start = 90
        for label, n, color in segs:
            extent = -360.0 * n / total
            if abs(extent) > 0.1:
                c.create_arc(cx-r, cy-r, cx+r, cy+r,
                            start=start, extent=extent, fill=color, outline="white", width=4)
                mid_angle = start + extent / 2
                rad = math.radians(mid_angle)
                tx = cx + int(r * 0.55 * math.cos(rad))
                ty = cy - int(r * 0.55 * math.sin(rad))
                pct = "%.0f%%" % (100.0 * n / total)
                c.create_text(tx, ty, text=pct, font=("微软雅黑", 12, "bold"), fill="white")
            start += extent

        # 中心白圆
        inner_r = int(r * 0.55)
        c.create_oval(cx-inner_r, cy-inner_r, cx+inner_r, cy+inner_r,
                     fill="white", outline="#e2e8f0", width=2)
        c.create_text(cx, cy-4, text=str(total), font=("微软雅黑", 20, "bold"), fill=C_TEXT_PRIMARY)
        c.create_text(cx, cy+14, text="总人数", font=("微软雅黑", 9), fill=C_TEXT_MUTED)

        # 右侧图例
        legend_x0 = cx + r + 60
        y0 = cy - 80
        for i, (label, n, color) in enumerate(segs):
            y = y0 + i * 60
            pct = "%.1f%%" % (100.0 * n / total)
            c.create_rectangle(legend_x0, y, legend_x0 + 260, y + 48,
                              fill="#f8fafc", outline="#e2e8f0", width=1)
            c.create_rectangle(legend_x0 + 16, y + 14, legend_x0 + 36, y + 34,
                              fill=color, outline="")
            c.create_text(legend_x0 + 50, y + 18, text=label,
                         font=("微软雅黑", 10, "bold"), fill=C_TEXT_PRIMARY, anchor="w")
            c.create_text(legend_x0 + 50, y + 36, text=str(n) + " 人  ·  " + pct,
                         font=("微软雅黑", 9), fill=C_TEXT_MUTED, anchor="w")

    def _draw_viz_bar(self, c, w, h, data, title, color):
        ml, mt, mr, mb = 80, 60, 60, 80
        chart_w = w - ml - mr
        chart_h = h - mt - mb
        if chart_w <= 0 or not data: return
        items = list(data.items())
        max_v = max((v for _, v in items), default=1)
        if max_v == 0: max_v = 1

        # 标题
        c.create_text(w//2, 30, text=title, font=("微软雅黑", 14, "bold"), fill=C_TEXT_PRIMARY)

        # 网格线
        for g in range(6):
            y = mt + chart_h * g // 5
            c.create_line(ml, y, w-mr, y, fill=C_BORDER, dash=(3, 3))
            val = max_v * (1 - g/5)
            c.create_text(ml-15, y, text=str(round(val, 1)),
                         font=("微软雅黑", 9), fill=C_TEXT_MUTED, anchor="e")
        # 坐标轴
        c.create_line(ml, mt, ml, mt+chart_h, fill=C_PRIMARY, width=2)
        c.create_line(ml, mt+chart_h, w-mr, mt+chart_h, fill=C_PRIMARY, width=2)

        bw = chart_w / len(items) * 0.55
        gap = chart_w / len(items) * 0.45
        for i, (lbl, v) in enumerate(items):
            x0 = ml + i * (bw + gap) + gap/2
            x1 = x0 + bw
            bh = chart_h * v / max_v
            y0 = mt + chart_h - bh
            y1 = mt + chart_h

            for seg in range(10):
                sy0 = y0 + bh * seg / 10
                sy1 = y0 + bh * (seg + 1) / 10
                scol = mix_color(color, "#ffffff", seg/10 * 0.4)
                c.create_rectangle(x0, sy0, x1, sy1, fill=scol, outline="")
            c.create_rectangle(x0, y0, x1, y0 + 3, fill=mix_color(color, "#ffffff", 0.6), outline="")
            c.create_text((x0+x1)//2, y0 - 14, text=str(v),
                         font=("微软雅黑", 11, "bold"), fill=color)
            c.create_text((x0+x1)//2, y1 + 18, text=lbl,
                         font=("微软雅黑", 10, "bold"), fill=C_TEXT_PRIMARY)

        c.create_text(ml - 50, mt + chart_h//2, text="平均分数",
                     font=("微软雅黑", 9, "bold"), fill=C_TEXT_SECOND, angle=90)

    def _draw_viz_scatter(self, c, w, h):
        ml, mt, mr, mb = 80, 60, 60, 80
        chart_w = w - ml - mr
        chart_h = h - mt - mb
        if chart_w <= 0 or not self.sample_data: return

        # 背景网格
        c.create_rectangle(ml, mt, w-mr, mt+chart_h, fill="#fafbfc", outline=C_BORDER)
        for g in range(6):
            y = mt + chart_h * g // 5
            c.create_line(ml, y, w-mr, y, fill=C_BORDER, dash=(3, 3))
            c.create_text(ml-15, y, text=str(int(100 * (1-g/5))),
                         font=("微软雅黑", 9), fill=C_TEXT_MUTED, anchor="e")
        for g in range(9):
            x = ml + chart_w * g // 8
            c.create_line(x, mt, x, mt+chart_h, fill=C_BORDER, dash=(3, 3))
            c.create_text(x, mt+chart_h+15, text=str(int(80 * g/8)),
                         font=("微软雅黑", 9), fill=C_TEXT_MUTED)
        # 坐标轴
        c.create_line(ml, mt, ml, mt+chart_h, fill=C_PRIMARY, width=2)
        c.create_line(ml, mt+chart_h, w-mr, mt+chart_h, fill=C_PRIMARY, width=2)
        # 标题
        c.create_text(w//2, 30, text="年龄 vs 风险分数散点图",
                     font=("微软雅黑", 14, "bold"), fill=C_TEXT_PRIMARY)

        # 散点
        for d in self.sample_data[:min(len(self.sample_data), 500)]:
            x = ml + chart_w * d["age"] / 80.0
            y = mt + chart_h * (1 - d["score"] / 100.0)
            color = C_SUCCESS if d["risk"] == "低" else (C_WARNING if d["risk"] == "中" else C_DANGER)
            c.create_oval(x-3, y-3, x+3, y+3, fill=color, outline="")

        # 图例
        legend_x = w - mr - 240
        legend_y = mt + 10
        c.create_rectangle(legend_x, legend_y, legend_x + 240, legend_y + 40,
                          fill="#f8fafc", outline="#e2e8f0")
        for i, (name, color) in enumerate([("低风险", C_SUCCESS), ("中等风险", C_WARNING), ("高风险", C_DANGER)]):
            lx = legend_x + 15 + i * 75
            c.create_oval(lx, legend_y+13, lx+12, legend_y+25, fill=color, outline="")
            c.create_text(lx+18, legend_y+19, text=name, font=("微软雅黑", 9, "bold"),
                         fill=C_TEXT_PRIMARY, anchor="w")

        c.create_text(ml - 50, mt + chart_h//2, text="风险分数",
                     font=("微软雅黑", 10, "bold"), fill=C_TEXT_SECOND, angle=90)
        c.create_text(w//2, mt + chart_h + 40, text="年龄",
                     font=("微软雅黑", 10, "bold"), fill=C_TEXT_SECOND)

    def _draw_viz_hist(self, c, w, h):
        ml, mt, mr, mb = 80, 60, 60, 80
        chart_w = w - ml - mr
        chart_h = h - mt - mb
        if chart_w <= 0 or not self.sample_data: return

        # 统计
        bins = [0]*10
        for d in self.sample_data:
            bins[min(9, int(d["score"]//10))] += 1
        max_b = max(bins)
        if max_b == 0: return

        # 背景网格
        c.create_rectangle(ml, mt, w-mr, mt+chart_h, fill="#fafbfc", outline=C_BORDER)
        for g in range(6):
            y = mt + chart_h * g // 5
            c.create_line(ml, y, w-mr, y, fill=C_BORDER, dash=(3, 3))
            c.create_text(ml-15, y, text=str(int(max_b * (1-g/5))),
                         font=("微软雅黑", 9), fill=C_TEXT_MUTED, anchor="e")
        # 坐标轴
        c.create_line(ml, mt, ml, mt+chart_h, fill=C_PRIMARY, width=2)
        c.create_line(ml, mt+chart_h, w-mr, mt+chart_h, fill=C_PRIMARY, width=2)

        # 柱子
        bw = chart_w / 10 * 0.75
        for i, cnt in enumerate(bins):
            x0 = ml + i * chart_w/10 + chart_w/20 - bw/2
            x1 = x0 + bw
            bh = chart_h * cnt / max_b
            y1 = mt + chart_h
            y0 = y1 - bh
            base_color = C_SUCCESS if i < 3 else (C_WARNING if i < 6 else C_DANGER)
            for seg in range(10):
                sy0 = y0 + bh * seg / 10
                sy1 = y0 + bh * (seg + 1) / 10
                scol = mix_color(base_color, "#ffffff", seg/10 * 0.4)
                c.create_rectangle(x0, sy0, x1, sy1, fill=scol, outline="")
            c.create_text((x0+x1)//2, y0 - 12, text=str(cnt),
                         font=("微软雅黑", 10, "bold"), fill=base_color)
            c.create_text((x0+x1)//2, y1 + 18, text="%d-%d" % (i*10, (i+1)*10),
                         font=("微软雅黑", 9, "bold"), fill=C_TEXT_PRIMARY)

        c.create_text(ml - 50, mt + chart_h//2, text="人数",
                     font=("微软雅黑", 10, "bold"), fill=C_TEXT_SECOND, angle=90)
        c.create_text(w//2, mt + chart_h + 40, text="风险分数区间",
                     font=("微软雅黑", 10, "bold"), fill=C_TEXT_SECOND)

    # ============ CSV 导入导出 ============
    def _export_csv(self):
        if not self.sample_data:
            messagebox.showinfo("提示", "请先生成样本数据")
            return
        try:
            path = filedialog.asksaveasfilename(defaultextension=".csv",
                                                   initialfile="样本数据.csv",
                                                   filetypes=[("CSV 文件", "*.csv")])
            if not path: return
            keys = ["age", "bmi", "sbp", "dbp", "glucose", "cholesterol",
                    "smoking", "alcohol", "activity", "family", "stress", "sleep", "score", "risk"]
            with open(path, "w", encoding="utf-8-sig", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
                writer.writeheader()
                for d in self.sample_data: writer.writerow(d)
            messagebox.showinfo("成功", "已导出 %d 条记录到:\n%s" % (len(self.sample_data), path))
        except Exception as e:
            messagebox.showerror("导出失败", str(e))

    def _import_csv(self):
        try:
            path = filedialog.askopenfilename(filetypes=[("CSV 文件", "*.csv")])
            if not path: return
            with open(path, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                data = []
                for row in reader:
                    try:
                        age = float(row.get("age", row.get("年龄", 50)))
                        bmi = float(row.get("bmi", row.get("体重指数", 25)))
                        sbp = float(row.get("sbp", row.get("收缩压", 120)))
                        dbp = float(row.get("dbp", row.get("舒张压", 80)))
                        glucose = float(row.get("glucose", row.get("血糖", 100)))
                        cholesterol = float(row.get("cholesterol", row.get("胆固醇", 200)))
                        smoking = int(float(row.get("smoking", row.get("吸烟", 0))))
                        alcohol = int(float(row.get("alcohol", row.get("饮酒", 0))))
                        activity = int(float(row.get("activity", row.get("运动", 3))))
                        family = int(float(row.get("family", row.get("家族史", 0))))
                        stress = int(float(row.get("stress", row.get("压力", 5))))
                        sleep = float(row.get("sleep", row.get("睡眠", 7)))
                        score = calc_risk(age, bmi, sbp, dbp, glucose, cholesterol,
                                         smoking, alcohol, activity, family, stress, sleep)
                        risk = "低" if score < 30 else ("中" if score < 60 else "高")
                        data.append({"age": age, "bmi": bmi, "sbp": sbp, "dbp": dbp,
                                    "glucose": glucose, "cholesterol": cholesterol,
                                    "smoking": smoking, "alcohol": alcohol,
                                    "activity": activity, "family": family,
                                    "stress": stress, "sleep": sleep,
                                    "score": score, "risk": risk})
                    except (ValueError, KeyError):
                        continue
            if not data:
                messagebox.showwarning("警告", "CSV 中没有有效的数据记录"); return
            self.sample_data = data
            self.stats = analyze(data)
            self._render_analysis()
            messagebox.showinfo("成功", "已导入并分析 %d 条记录" % len(data))
        except Exception as e:
            messagebox.showerror("导入失败", str(e))

    # ============ 标签页 4: 关于说明 ============
    def _build_about(self):
        t = self._tab_about

        # 大标题卡片
        title_shadow = tk.Frame(t, bg=C_SHADOW)
        title_shadow.pack(fill="x", padx=6, pady=(8, 8))
        title_border = tk.Frame(title_shadow, bg=C_BORDER)
        title_border.pack(fill="x", padx=(0, 2), pady=(0, 2))
        title_card = tk.Frame(title_border, bg=C_PRIMARY, padx=40, pady=30)
        title_card.pack(fill="x", padx=1, pady=1)

        icon_c = tk.Canvas(title_card, width=64, height=64, bg=C_PRIMARY, highlightthickness=0)
        icon_c.pack(side="left", padx=(0, 20))
        icon_c.create_oval(4, 4, 60, 60, fill="white", outline="")
        icon_c.create_rectangle(26, 14, 38, 50, fill=C_PRIMARY, outline="")
        icon_c.create_rectangle(14, 26, 50, 38, fill=C_PRIMARY, outline="")

        tk.Label(title_card, text="慢性病风险预测与可视化分析平台",
                 font=("微软雅黑", 18, "bold"), bg=C_PRIMARY, fg="white").pack(anchor="w")
        tk.Label(title_card, text="基于 Python + Tkinter 构建 · 零外部依赖 · 全中文界面",
                 font=("微软雅黑", 10), bg=C_PRIMARY, fg="#bfdbfe").pack(anchor="w", pady=(4, 0))

        # 功能网格
        features_container = tk.Frame(t, bg=C_BG)
        features_container.pack(fill="both", expand=True, padx=6, pady=(0, 10))
        features = [
            ("📊", "风险预测", "输入健康数据（年龄、身高、体重、血压、血糖、胆固醇、生活习惯等），即时计算风险分数并给出个性化健康建议。", C_SUCCESS),
            ("📈", "数据分析", "生成模拟患者数据（100-2000 条），分析风险分布、分组统计、各指标与风险的相关性，支持 CSV 数据导入导出。", C_PRIMARY),
            ("🎨", "数据可视化", "交互式图表：饼图（风险分布）、柱状图（分组比较）、散点图（年龄-风险关系）、直方图（分数分布）。", C_ACCENT),
            ("🧮", "评分模型", "基于临床医学指南的规则评分系统：综合 12 项健康指标。体重指数异常 +5/10 分，血压高 +10/20 分，血糖高 +10/20 分，吸烟 +10 分等。分数范围 0-100，<30 低风险，30-60 中等风险，>60 高风险。", C_WARNING),
        ]
        for idx, (icon, name, desc, color) in enumerate(features):
            row, col = idx // 2, idx % 2
            outer = tk.Frame(features_container, bg=C_SHADOW)
            outer.grid(row=row, column=col, sticky="nsew", padx=6, pady=6)
            features_container.grid_columnconfigure(col, weight=1)
            features_container.grid_rowconfigure(row, weight=1)
            border = tk.Frame(outer, bg=C_BORDER)
            border.pack(fill="both", expand=True, padx=(0, 2), pady=(0, 2))
            card = tk.Frame(border, bg="white", padx=22, pady=22)
            card.pack(fill="both", expand=True, padx=1, pady=1)

            head = tk.Frame(card, bg="white")
            head.pack(fill="x")

            # 美化的圆形图标容器 - 双层设计 (外浅色光环 + 内彩色圆)
            icon_canvas = tk.Canvas(head, width=48, height=48, bg="white", highlightthickness=0)
            icon_canvas.pack(side="left")
            # 外浅色圈
            icon_canvas.create_oval(1, 1, 47, 47,
                                   fill=mix_color(color, "#ffffff", 0.75), outline="")
            # 内彩色圈
            icon_canvas.create_oval(7, 7, 41, 41, fill=color, outline="")
            # 高光效果
            icon_canvas.create_arc(10, 10, 38, 38, start=45, extent=90,
                                  style="arc", outline=mix_color(color, "#ffffff", 0.6), width=2)
            # 中心 emoji 图标
            icon_canvas.create_text(24, 25, text=icon, font=("微软雅黑", 18), fill="white")

            title_box = tk.Frame(head, bg="white")
            title_box.pack(side="left", fill="x", expand=True, padx=12)
            tk.Label(title_box, text=name, font=("微软雅黑", 13, "bold"),
                    bg="white", fg=C_TEXT_PRIMARY, anchor="w").pack(anchor="w")
            tk.Label(title_box, text="模块 " + str(idx + 1) + "/4",
                    font=("微软雅黑", 8), bg="white", fg=C_TEXT_MUTED, anchor="w").pack(anchor="w")
            tk.Frame(card, bg=C_BORDER, height=1).pack(fill="x", pady=14)
            tk.Label(card, text=desc, font=("微软雅黑", 10),
                    bg="white", fg=C_TEXT_SECOND, wraplength=400, justify="left", anchor="w").pack(fill="x")

    # ------ 健康趋势图（历史记录可视化） ------
    def _show_trend(self):
        if not self._history:
            messagebox.showinfo("提示", "暂无历史记录。\n请先在『风险预测』页完成至少一次评估。")
            return

        # 清空当前 analysis_body
        for w in self.analysis_body.winfo_children(): w.destroy()

        # 生成图表容器（左：趋势图，右：关键指标统计）
        main_row = tk.Frame(self.analysis_body, bg=C_BG)
        main_row.pack(fill="both", expand=True)

        # ---- 左：趋势折线图 ----
        left_card = tk.Frame(main_row, bg=C_BG)
        left_card.pack(side="left", fill="both", expand=True, padx=(4, 4), pady=4)

        title_shadow = tk.Frame(left_card, bg=C_SHADOW)
        title_shadow.pack(fill="x", pady=(0, 4))
        title_border = tk.Frame(title_shadow, bg=C_BORDER)
        title_border.pack(fill="x", padx=(0, 2), pady=(0, 2))
        title_box = tk.Frame(title_border, bg="white", padx=20, pady=10)
        title_box.pack(fill="x", padx=1, pady=1)
        tk.Label(title_box, text="📈 风险分数变化趋势",
                font=("微软雅黑", 12, "bold"), bg="white", fg=C_TEXT_PRIMARY, anchor="w").pack(side="left")
        tk.Label(title_box, text="共 " + str(len(self._history)) + " 条历史记录",
                font=("微软雅黑", 9), bg="white", fg=C_TEXT_MUTED).pack(side="right")

        chart_shadow = tk.Frame(left_card, bg=C_SHADOW)
        chart_shadow.pack(fill="both", expand=True)
        chart_border = tk.Frame(chart_shadow, bg=C_BORDER)
        chart_border.pack(fill="both", expand=True, padx=(0, 2), pady=(0, 2))
        chart_body = tk.Frame(chart_border, bg="white")
        chart_body.pack(fill="both", expand=True, padx=1, pady=1)

        # 画布 - 绘制折线图
        trend_canvas = tk.Canvas(chart_body, bg="white", highlightthickness=0, height=380)
        trend_canvas.pack(fill="both", expand=True, padx=16, pady=12)

        # 绘制
        self._draw_trend(trend_canvas)

        # ---- 右：关键指标卡片 ----
        right_col = tk.Frame(main_row, bg=C_BG)
        right_col.pack(side="right", fill="y", padx=(2, 4), pady=4)

        # 最新一次 vs 第一次
        first_rec = self._history[0]
        last_rec = self._history[-1]

        info_cards = [
            ("最近评估", last_rec, C_PRIMARY, C_PRIMARY),
            ("首次评估", first_rec, C_ACCENT, C_ACCENT),
        ]
        for title, rec, c_top, c_bot in info_cards:
            card_shadow = tk.Frame(right_col, bg=C_SHADOW)
            card_shadow.pack(fill="x", pady=(0, 6))
            card_border = tk.Frame(card_shadow, bg=C_BORDER)
            card_border.pack(fill="x", padx=(0, 2), pady=(0, 2))
            card = tk.Frame(card_border, bg="white", padx=16, pady=12)
            card.pack(fill="x", padx=1, pady=1)

            tk.Label(card, text=title, font=("微软雅黑", 10, "bold"),
                    bg="white", fg=c_top, anchor="w").pack(fill="x", anchor="w")
            tk.Label(card, text=rec.get("time", ""), font=("微软雅黑", 8),
                    bg="white", fg=C_TEXT_MUTED).pack(anchor="w", pady=(0, 6))

            # 分数
            score = rec.get("score", 0)
            if score < 30:
                score_color = C_SUCCESS
            elif score < 60:
                score_color = C_WARNING
            else:
                score_color = C_DANGER

            big_score_box = tk.Frame(card, bg="white")
            big_score_box.pack(fill="x", pady=(0, 4))
            tk.Label(big_score_box, text=str(score), font=("微软雅黑", 28, "bold"),
                    bg="white", fg=score_color).pack(side="left")
            tk.Label(big_score_box, text=" 分", font=("微软雅黑", 10),
                    bg="white", fg=C_TEXT_MUTED).pack(side="left", pady=(14, 0))

            tk.Label(card, text=rec.get("level", ""), font=("微软雅黑", 11, "bold"),
                    bg="white", fg=score_color).pack(anchor="w")
            tk.Frame(card, bg=C_BORDER, height=1).pack(fill="x", pady=8)

            # 关键指标
            metrics = [
                ("BMI", str(rec.get("bmi", ""))),
                ("收缩压", str(int(rec.get("sbp", 0)))),
                ("血糖", str(int(rec.get("glucose", 0)))),
                ("胆固醇", str(int(rec.get("chol", 0)))),
            ]
            for name, val in metrics:
                row = tk.Frame(card, bg="white")
                row.pack(fill="x", pady=1)
                tk.Label(row, text=name, font=("微软雅黑", 9),
                        bg="white", fg=C_TEXT_SECOND).pack(side="left")
                tk.Label(row, text=val, font=("微软雅黑", 9, "bold"),
                        bg="white", fg=C_TEXT_PRIMARY).pack(side="right")

        # 改善情况
        diff_score = last_rec.get("score", 0) - first_rec.get("score", 0)
        if diff_score < 0:
            trend_icon, trend_text, trend_color = "↘ 改善", str(abs(diff_score)) + " 分", C_SUCCESS
        elif diff_score > 0:
            trend_icon, trend_text, trend_color = "↗ 上升", str(diff_score) + " 分", C_WARNING
        else:
            trend_icon, trend_text, trend_color = "→ 持平", "0 分", C_TEXT_SECOND

        card_shadow = tk.Frame(right_col, bg=C_SHADOW)
        card_shadow.pack(fill="x", pady=(0, 6))
        card_border = tk.Frame(card_shadow, bg=C_BORDER)
        card_border.pack(fill="x", padx=(0, 2), pady=(0, 2))
        trend_card = tk.Frame(card_border, bg="white", padx=16, pady=12)
        trend_card.pack(fill="x", padx=1, pady=1)

        tk.Label(trend_card, text="总体变化", font=("微软雅黑", 10, "bold"),
                bg="white", fg=C_TEXT_PRIMARY, anchor="w").pack(fill="x", anchor="w")
        tk.Label(trend_card, text=trend_icon, font=("微软雅黑", 20, "bold"),
                bg="white", fg=trend_color).pack(anchor="w", pady=(6, 0))
        tk.Label(trend_card, text="（相比首次评估：" + trend_text + "）", font=("微软雅黑", 9),
                bg="white", fg=C_TEXT_MUTED).pack(anchor="w")

    def _draw_trend(self, canvas):
        """绘制健康风险趋势折线图"""
        # 等待布局完成获取尺寸
        canvas.update_idletasks()
        try:
            w = canvas.winfo_width()
            h = canvas.winfo_height()
            if w < 50: w = 800
            if h < 50: h = 360
        except Exception:
            w, h = 800, 360

        margin_l, margin_r, margin_t, margin_b = 50, 30, 20, 40
        plot_w = w - margin_l - margin_r
        plot_h = h - margin_t - margin_b

        # 数据
        n = len(self._history)
        if n == 0:
            return

        # 取分数
        scores = [r.get("score", 0) for r in self._history]
        min_s, max_s = min(scores), max(scores)
        # y 轴 0-100
        y_min, y_max = 0, 100

        # 绘制 y 轴刻度线（每 20 分一条）
        for y_val in range(0, 101, 20):
            y_pos = margin_t + plot_h * (1 - (y_val - y_min) / (y_max - y_min))
            # 虚线
            canvas.create_line(margin_l, y_pos, w - margin_r, y_pos,
                              dash=(3, 3), fill=mix_color(C_PRIMARY, "#ffffff", 0.82))
            canvas.create_text(margin_l - 8, y_pos, text=str(y_val),
                              font=("微软雅黑", 8), fill=C_TEXT_MUTED, anchor="e")

        # y 轴标签
        canvas.create_text(16, margin_t + plot_h / 2, text="风险分数",
                          font=("微软雅黑", 8, "bold"), fill=C_TEXT_SECOND, angle=90)

        # 绘制风险等级分区（浅彩色背景）
        # 低风险 (0-30): 绿色
        y_30 = margin_t + plot_h * (1 - 30 / 100)
        y_60 = margin_t + plot_h * (1 - 60 / 100)
        canvas.create_rectangle(margin_l, margin_t, w - margin_r, y_30,
                               fill=mix_color(C_SUCCESS, "#ffffff", 0.93), outline="")
        canvas.create_rectangle(margin_l, y_30, w - margin_r, y_60,
                               fill=mix_color(C_WARNING, "#ffffff", 0.93), outline="")
        canvas.create_rectangle(margin_l, y_60, w - margin_r, margin_t + plot_h,
                               fill=mix_color(C_DANGER, "#ffffff", 0.93), outline="")

        # 区域标签
        label_y_safe = margin_t + (y_30 - margin_t) / 2
        canvas.create_text(w - margin_r - 6, label_y_safe, text="低风险",
                          font=("微软雅黑", 8, "bold"), fill=C_SUCCESS, anchor="e")
        label_y_mid = y_30 + (y_60 - y_30) / 2
        canvas.create_text(w - margin_r - 6, label_y_mid, text="中等风险",
                          font=("微软雅黑", 8, "bold"), fill=C_WARNING, anchor="e")
        label_y_high = y_60 + (margin_t + plot_h - y_60) / 2
        canvas.create_text(w - margin_r - 6, label_y_high, text="高风险",
                          font=("微软雅黑", 8, "bold"), fill=C_DANGER, anchor="e")

        # 计算每个点的 x 位置
        if n == 1:
            x_positions = [margin_l + plot_w / 2]
        else:
            x_positions = [margin_l + plot_w * i / (n - 1) for i in range(n)]

        y_positions = [margin_t + plot_h * (1 - (s - y_min) / (y_max - y_min)) for s in scores]

        # 绘制折线（平滑：简单直线即可）
        pts = []
        for i in range(n):
            pts.extend([x_positions[i], y_positions[i]])

        # 先画填充区域
        if n > 1:
            fill_pts = [x_positions[0], margin_t + plot_h] + pts + [x_positions[-1], margin_t + plot_h]
            canvas.create_polygon(*fill_pts, fill=mix_color(C_PRIMARY, "#ffffff", 0.78), outline="")

        # 再画折线
        if n > 1:
            canvas.create_line(*pts, fill=C_PRIMARY, width=3, smooth=False)

        # 画点（带颜色：根据分数）
        for i in range(n):
            if scores[i] < 30:
                c = C_SUCCESS
            elif scores[i] < 60:
                c = C_WARNING
            else:
                c = C_DANGER
            x, y = x_positions[i], y_positions[i]
            # 白色外圈（让点更明显）
            canvas.create_oval(x - 7, y - 7, x + 7, y + 7, fill="white", outline="", width=0)
            canvas.create_oval(x - 5, y - 5, x + 5, y + 5, fill=c, outline="white", width=2)
            # 仅展示部分 x 标签（最多 5 个）
            show_every = max(1, n // 5)
            if i % show_every == 0 or i == n - 1:
                canvas.create_text(x, margin_t + plot_h + 14,
                                  text=str(i + 1),
                                  font=("微软雅黑", 8), fill=C_TEXT_MUTED)
                # 分数
                canvas.create_text(x, y - 14, text=str(scores[i]),
                                  font=("微软雅黑", 9, "bold"), fill=c)

        # x 轴说明
        canvas.create_text(margin_l + plot_w / 2, margin_t + plot_h + 32,
                          text="评估次数（按顺序）", font=("微软雅黑", 9, "bold"), fill=C_TEXT_SECOND)

    def _clear_history(self):
        if not self._history:
            messagebox.showinfo("提示", "当前没有历史记录。")
            return
        if messagebox.askyesno("确认", "确认清除所有 " + str(len(self._history)) + " 条历史记录吗？\n此操作不可撤销。"):
            self._history = []
            try:
                if os.path.exists(self._history_file):
                    os.remove(self._history_file)
            except Exception:
                pass
            # 刷新当前 analysis_body（如果显示的是趋势图）
            for w in self.analysis_body.winfo_children(): w.destroy()
            self._render_analysis_hint()
            messagebox.showinfo("完成", "历史记录已清除。")

    # ============ 标签页 5: 健康知识科普 ============
    def _build_education(self):
        t = self._tab_edu

        # 标题栏
        title_shadow = tk.Frame(t, bg=C_SHADOW)
        title_shadow.pack(fill="x", padx=6, pady=(8, 8))
        title_border = tk.Frame(title_shadow, bg=C_BORDER)
        title_border.pack(fill="x", padx=(0, 2), pady=(0, 2))
        header = tk.Frame(title_border, bg="white", padx=24, pady=14)
        header.pack(fill="x", padx=1, pady=1)
        tk.Label(header, text="📚 慢性病健康知识科普", font=("微软雅黑", 14, "bold"),
                bg="white", fg=C_TEXT_PRIMARY, anchor="w").pack(fill="x")
        tk.Label(header, text="了解常见慢性病的成因、风险因素和预防方法，助您科学管理健康。",
                font=("微软雅黑", 10), bg="white", fg=C_TEXT_MUTED).pack(fill="x", pady=(4, 0))

        # 主体：4 大主题（2 列布局）
        edu_body = tk.Frame(t, bg=C_BG)
        edu_body.pack(fill="both", expand=True, padx=6, pady=(0, 8))

        # 四个卡片主题
        topics = [
            ("💗 高血压", "成年人理想血压应低于 120/80 mmHg。长期血压偏高会增加心脏病、中风和肾病的风险。",
             C_DANGER, "预防要点\n\n① 限制盐分摄入：每日低于 5 克\n② 规律运动：每周 3-5 次有氧运动\n③ 控制体重：保持 BMI 18.5-23.9\n④ 戒烟限酒：避免血压进一步升高\n⑤ 规律监测：定期测量并记录\n⑥ 减轻压力：保持良好心态"),

            ("🍬 糖尿病", "空腹血糖正常范围为 70-99 mg/dL。糖尿病是由胰岛素分泌不足或作用障碍引起的代谢疾病。",
             C_WARNING, "预防要点\n\n① 控制饮食：减少精制糖和碳水\n② 均衡营养：增加蔬菜、全谷物\n③ 定期运动：帮助维持血糖稳定\n④ 体重管理：尤其是腹部肥胖\n⑤ 定期体检：40 岁后每年筛查\n⑥ 规律作息：避免熬夜引起代谢紊乱"),

            ("🧠 心脑血管", "胆固醇正常应低于 200 mg/dL。高血脂是动脉粥样硬化的主因，可引发心梗和中风。",
             C_PRIMARY, "预防要点\n\n① 健康饮食：减少饱和脂肪、反式脂肪\n② 多吃纤维：蔬菜水果、全谷物\n③ 规律运动：提升好胆固醇(HDL)\n④ 戒烟：吸烟是心脑血管大害\n⑤ 控三高：血压、血糖、血脂并重\n⑥ 适度饮酒：男性每日酒精≤25g"),

            ("🏃 健康生活方式", "良好的生活习惯能预防 80% 以上的慢性病。科学饮食、规律运动、健康作息是基石。",
             C_SUCCESS, "健康生活金标准\n\n① 每日活动 30 分钟以上\n② 每周至少 3 次中等强度运动\n③ 每日蔬菜 300-500g，水果 200-350g\n④ 饮水量 1500-2000 mL\n⑤ 睡眠时间 7-8 小时\n⑥ 保持健康 BMI：18.5-23.9\n⑦ 定期体检：35 岁后每年一次\n⑧ 心理健康：保持积极乐观心态"),
        ]

        # 两行两列
        for row_idx in range(2):
            row_frame = tk.Frame(edu_body, bg=C_BG)
            row_frame.pack(fill="x", pady=6)
            for col_idx in range(2):
                topic_idx = row_idx * 2 + col_idx
                icon_title, desc, color, tips = topics[topic_idx]
                icon_char = icon_title[:1]  # 第一个 emoji 字符
                title_text = icon_title[1:].strip()  # 剩余文本
                card_shadow = tk.Frame(row_frame, bg=C_SHADOW)
                card_shadow.pack(side="left", fill="both", expand=True, padx=6)
                card_border = tk.Frame(card_shadow, bg=C_BORDER)
                card_border.pack(fill="both", expand=True, padx=(0, 2), pady=(0, 2))
                card = tk.Frame(card_border, bg="white", padx=22, pady=20)
                card.pack(fill="both", expand=True, padx=1, pady=1)

                # 标题行：圆图标 + 文字
                head = tk.Frame(card, bg="white")
                head.pack(fill="x")

                icon_c = tk.Canvas(head, width=48, height=48, bg="white", highlightthickness=0)
                icon_c.pack(side="left")
                icon_c.create_oval(2, 2, 46, 46, fill=mix_color(color, "#ffffff", 0.75), outline="")
                icon_c.create_oval(6, 6, 42, 42, fill=color, outline="")
                icon_c.create_text(24, 25, text=icon_char, font=("微软雅黑", 18), fill="white")

                title_box = tk.Frame(head, bg="white")
                title_box.pack(side="left", fill="x", expand=True, padx=14)
                tk.Label(title_box, text=title_text, font=("微软雅黑", 14, "bold"),
                        bg="white", fg=color, anchor="w").pack(anchor="w")
                tk.Label(title_box, text="模块 " + str(topic_idx + 1) + " / 4",
                        font=("微软雅黑", 10), bg="white", fg=C_TEXT_MUTED, anchor="w").pack(anchor="w")

                tk.Frame(card, bg=C_BORDER, height=1).pack(fill="x", pady=14)

                # 描述
                tk.Label(card, text=desc, font=("微软雅黑", 11),
                        bg="white", fg=C_TEXT_SECOND, wraplength=460, justify="left", anchor="w").pack(fill="x")

                tk.Frame(card, bg=mix_color(color, "#ffffff", 0.8), height=1).pack(fill="x", pady=12)

                # 要点
                tk.Label(card, text=tips, font=("微软雅黑", 11),
                        bg="white", fg=C_TEXT_PRIMARY, justify="left", anchor="w").pack(fill="x", pady=(0, 4))


# ============ 启动程序 ============
if __name__ == "__main__":
    try:
        app = App()
        app.title("慢性病风险预测与可视化分析平台")
        app.mainloop()
    except Exception as e:
        try:
            import traceback
            err_msg = "程序启动失败：\n" + str(e) + "\n\n" + traceback.format_exc()
            tk.Tk().withdraw()
            messagebox.showerror("启动错误", err_msg)
        except Exception:
            pass
        print("程序启动失败: " + str(e))
