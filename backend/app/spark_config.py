"""
Spark配置模块
"""
from pyspark.sql import SparkSession
from pyspark.conf import SparkConf

def create_spark_session(app_name="ChronicDiseasePrediction"):
    """
    创建Spark Session
    
    Args:
        app_name: 应用名称
    
    Returns:
        SparkSession对象
    """
    conf = SparkConf() \
        .setAppName(app_name) \
        .setMaster("local[*]") \
        .set("spark.driver.memory", "4g") \
        .set("spark.executor.memory", "4g") \
        .set("spark.sql.adaptive.enabled", "true") \
        .set("spark.sql.adaptive.coalescePartitions.enabled", "true")
    
    spark = SparkSession.builder \
        .config(conf=conf) \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel("WARN")
    
    return spark

def get_spark_session():
    """
    获取或创建Spark Session（单例模式）
    """
    if not hasattr(get_spark_session, "spark"):
        get_spark_session.spark = create_spark_session()
    return get_spark_session.spark