"""
数据处理模块 - 基于Spark的分布式数据处理
"""
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, when, isnan, count, mean, stddev
from pyspark.sql.types import DoubleType, IntegerType
from pyspark.ml.feature import VectorAssembler, StandardScaler, StringIndexer, OneHotEncoder
from pyspark.ml import Pipeline
import pandas as pd
import numpy as np

class DataProcessor:
    """
    分布式数据处理器
    """
    
    def __init__(self, spark):
        """
        初始化数据处理器
        
        Args:
            spark: SparkSession对象
        """
        self.spark = spark
        self.feature_columns = [
            'age', 'gender', 'bmi', 'blood_pressure_systolic', 
            'blood_pressure_diastolic', 'blood_glucose', 'cholesterol',
            'smoking', 'alcohol_consumption', 'physical_activity',
            'family_history', 'diet_score', 'stress_level', 'sleep_hours'
        ]
        self.target_column = 'chronic_disease_risk'
        
    def load_data(self, file_path):
        """
        加载数据
        
        Args:
            file_path: 数据文件路径
        
        Returns:
            Spark DataFrame
        """
        if file_path.endswith('.csv'):
            df = self.spark.read.csv(file_path, header=True, inferSchema=True)
        elif file_path.endswith('.parquet'):
            df = self.spark.read.parquet(file_path)
        else:
            raise ValueError("不支持的文件格式，请使用CSV或Parquet格式")
        
        print(f"成功加载数据，共 {df.count()} 条记录，{len(df.columns)} 个字段")
        return df
    
    def analyze_missing_values(self, df):
        """
        分析缺失值
        
        Args:
            df: Spark DataFrame
        
        Returns:
            缺失值统计结果
        """
        missing_stats = {}
        total_count = df.count()
        
        for column in df.columns:
            missing_count = df.filter(col(column).isNull() | isnan(col(column))).count()
            missing_percentage = (missing_count / total_count) * 100
            missing_stats[column] = {
                'missing_count': missing_count,
                'missing_percentage': round(missing_percentage, 2)
            }
        
        return missing_stats
    
    def handle_missing_values(self, df, strategy='mean'):
        """
        处理缺失值
        
        Args:
            df: Spark DataFrame
            strategy: 处理策略 ('mean', 'median', 'drop')
        
        Returns:
            处理后的DataFrame
        """
        numeric_cols = [f.name for f in df.schema.fields 
                       if isinstance(f.dataType, (DoubleType, IntegerType))]
        
        for col_name in numeric_cols:
            if strategy == 'mean':
                mean_val = df.select(mean(col(col_name))).collect()[0][0]
                df = df.fillna({col_name: mean_val})
            elif strategy == 'median':
                median_val = df.approxQuantile(col_name, [0.5], 0.01)[0]
                df = df.fillna({col_name: median_val})
        
        if strategy == 'drop':
            df = df.dropna()
        
        return df
    
    def remove_outliers(self, df, columns=None, method='iqr'):
        """
        移除异常值
        
        Args:
            df: Spark DataFrame
            columns: 需要处理的列
            method: 处理方法 ('iqr', 'zscore')
        
        Returns:
            处理后的DataFrame
        """
        if columns is None:
            columns = [f.name for f in df.schema.fields 
                      if isinstance(f.dataType, (DoubleType, IntegerType))]
        
        for col_name in columns:
            if method == 'iqr':
                quantiles = df.approxQuantile(col_name, [0.25, 0.75], 0.01)
                q1, q3 = quantiles[0], quantiles[1]
                iqr = q3 - q1
                lower_bound = q1 - 1.5 * iqr
                upper_bound = q3 + 1.5 * iqr
                df = df.filter((col(col_name) >= lower_bound) & (col(col_name) <= upper_bound))
            elif method == 'zscore':
                stats = df.select(mean(col(col_name)), stddev(col(col_name))).collect()[0]
                mean_val, std_val = stats[0], stats[1]
                if std_val and std_val > 0:
                    df = df.filter(abs((col(col_name) - mean_val) / std_val) <= 3)
        
        return df
    
    def feature_engineering(self, df):
        """
        特征工程
        
        Args:
            df: Spark DataFrame
        
        Returns:
            处理后的DataFrame
        """
        # 创建衍生特征
        df = df.withColumn('bmi_category', 
            when(col('bmi') < 18.5, 0)
            .when((col('bmi') >= 18.5) & (col('bmi') < 25), 1)
            .when((col('bmi') >= 25) & (col('bmi') < 30), 2)
            .otherwise(3))
        
        df = df.withColumn('bp_category',
            when((col('blood_pressure_systolic') < 120) & (col('blood_pressure_diastolic') < 80), 0)
            .when((col('blood_pressure_systolic') >= 120) & (col('blood_pressure_systolic') < 140), 1)
            .otherwise(2))
        
        df = df.withColumn('glucose_risk',
            when(col('blood_glucose') < 100, 0)
            .when((col('blood_glucose') >= 100) & (col('blood_glucose') < 126), 1)
            .otherwise(2))
        
        df = df.withColumn('age_group',
            when(col('age') < 30, 0)
            .when((col('age') >= 30) & (col('age') < 45), 1)
            .when((col('age') >= 45) & (col('age') < 60), 2)
            .otherwise(3))
        
        # 综合风险评分
        df = df.withColumn('lifestyle_score',
            col('physical_activity') * 0.3 + 
            col('diet_score') * 0.3 + 
            (10 - col('stress_level')) * 0.2 +
            (col('sleep_hours') / 8) * 0.2)
        
        return df
    
    def prepare_features_for_ml(self, df):
        """
        为机器学习准备特征
        
        Args:
            df: Spark DataFrame
        
        Returns:
            特征向量DataFrame
        """
        feature_cols = self.feature_columns + [
            'bmi_category', 'bp_category', 'glucose_risk', 
            'age_group', 'lifestyle_score'
        ]
        
        # 特征向量化
        assembler = VectorAssembler(
            inputCols=feature_cols,
            outputCol="features_raw",
            handleInvalid="keep"
        )
        
        # 特征标准化
        scaler = StandardScaler(
            inputCol="features_raw",
            outputCol="features",
            withMean=True,
            withStd=True
        )
        
        pipeline = Pipeline(stages=[assembler, scaler])
        model = pipeline.fit(df)
        df_transformed = model.transform(df)
        
        return df_transformed, model
    
    def get_data_statistics(self, df):
        """
        获取数据统计信息
        
        Args:
            df: Spark DataFrame
        
        Returns:
            统计信息字典
        """
        stats = {}
        
        # 基本统计
        stats['total_records'] = df.count()
        stats['total_features'] = len(df.columns)
        
        # 数值列统计
        numeric_cols = [f.name for f in df.schema.fields 
                       if isinstance(f.dataType, (DoubleType, IntegerType))]
        
        numeric_stats = {}
        for col_name in numeric_cols[:10]:  # 限制前10个数值列
            col_stats = df.select(
                mean(col(col_name)).alias('mean'),
                stddev(col(col_name)).alias('std'),
            ).collect()[0]
            numeric_stats[col_name] = {
                'mean': round(col_stats['mean'], 2) if col_stats['mean'] else None,
                'std': round(col_stats['std'], 2) if col_stats['std'] else None
            }
        
        stats['numeric_statistics'] = numeric_stats
        
        return stats
    
    def convert_to_pandas(self, df, limit=10000):
        """
        将Spark DataFrame转换为Pandas DataFrame
        
        Args:
            df: Spark DataFrame
            limit: 最大记录数
        
        Returns:
            Pandas DataFrame
        """
        return df.limit(limit).toPandas()