"""
慢性病风险预测模型 - 基于Spark MLlib的分布式机器学习
"""
from pyspark.sql import SparkSession
from pyspark.ml.classification import RandomForestClassifier, LogisticRegression, GBTClassifier
from pyspark.ml.evaluation import BinaryClassificationEvaluator, MulticlassClassificationEvaluator
from pyspark.ml.tuning import ParamGridBuilder, CrossValidator
from pyspark.ml import Pipeline
import numpy as np
import pandas as pd
from datetime import datetime
import json

class ChronicDiseasePredictor:
    """
    慢性病风险预测器
    支持多种机器学习算法和分布式训练
    """
    
    def __init__(self, spark, model_type='random_forest'):
        """
        初始化预测器
        
        Args:
            spark: SparkSession对象
            model_type: 模型类型 ('random_forest', 'logistic_regression', 'gbt')
        """
        self.spark = spark
        self.model_type = model_type
        self.model = None
        self.pipeline_model = None
        self.feature_importance = None
        self.training_history = []
        
    def create_model(self):
        """
        创建机器学习模型
        
        Returns:
            ML模型实例
        """
        if self.model_type == 'random_forest':
            return RandomForestClassifier(
                labelCol="label",
                featuresCol="features",
                numTrees=100,
                maxDepth=10,
                seed=42
            )
        elif self.model_type == 'logistic_regression':
            return LogisticRegression(
                labelCol="label",
                featuresCol="features",
                maxIter=100,
                regParam=0.01
            )
        elif self.model_type == 'gbt':
            return GBTClassifier(
                labelCol="label",
                featuresCol="features",
                maxIter=100,
                maxDepth=5
            )
        else:
            raise ValueError(f"不支持的模型类型: {self.model_type}")
    
    def train(self, train_df, validation_df=None):
        """
        训练模型
        
        Args:
            train_df: 训练数据DataFrame
            validation_df: 验证数据DataFrame
        
        Returns:
            训练结果字典
        """
        start_time = datetime.now()
        
        # 创建模型
        self.model = self.create_model()
        
        # 训练模型
        print(f"开始训练 {self.model_type} 模型...")
        self.pipeline_model = self.model.fit(train_df)
        
        training_time = (datetime.now() - start_time).total_seconds()
        
        # 评估训练集
        train_predictions = self.pipeline_model.transform(train_df)
        train_metrics = self._evaluate(train_predictions)
        
        results = {
            'model_type': self.model_type,
            'training_time': training_time,
            'train_metrics': train_metrics,
            'training_records': train_df.count()
        }
        
        # 如果有验证集，评估验证集
        if validation_df:
            val_predictions = self.pipeline_model.transform(validation_df)
            val_metrics = self._evaluate(val_predictions)
            results['validation_metrics'] = val_metrics
        
        # 获取特征重要性
        if self.model_type == 'random_forest':
            self.feature_importance = self.pipeline_model.featureImportances.toArray()
        
        self.training_history.append(results)
        
        print(f"模型训练完成，耗时: {training_time:.2f}秒")
        return results
    
    def _evaluate(self, predictions):
        """
        评估模型性能
        
        Args:
            predictions: 预测结果DataFrame
        
        Returns:
            评估指标字典
        """
        # AUC
        evaluator_auc = BinaryClassificationEvaluator(
            labelCol="label",
            rawPredictionCol="rawPrediction",
            metricName="areaUnderROC"
        )
        auc = evaluator_auc.evaluate(predictions)
        
        # 准确率
        evaluator_accuracy = MulticlassClassificationEvaluator(
            labelCol="label",
            predictionCol="prediction",
            metricName="accuracy"
        )
        accuracy = evaluator_accuracy.evaluate(predictions)
        
        # 精确率
        evaluator_precision = MulticlassClassificationEvaluator(
            labelCol="label",
            predictionCol="prediction",
            metricName="weightedPrecision"
        )
        precision = evaluator_precision.evaluate(predictions)
        
        # 召回率
        evaluator_recall = MulticlassClassificationEvaluator(
            labelCol="label",
            predictionCol="prediction",
            metricName="weightedRecall"
        )
        recall = evaluator_recall.evaluate(predictions)
        
        # F1分数
        evaluator_f1 = MulticlassClassificationEvaluator(
            labelCol="label",
            predictionCol="prediction",
            metricName="f1"
        )
        f1 = evaluator_f1.evaluate(predictions)
        
        return {
            'auc': round(auc, 4),
            'accuracy': round(accuracy, 4),
            'precision': round(precision, 4),
            'recall': round(recall, 4),
            'f1': round(f1, 4)
        }
    
    def predict(self, df):
        """
        进行预测
        
        Args:
            df: 输入数据DataFrame
        
        Returns:
            预测结果DataFrame
        """
        if self.pipeline_model is None:
            raise ValueError("模型尚未训练，请先调用train方法")
        
        predictions = self.pipeline_model.transform(df)
        return predictions
    
    def predict_single(self, features_dict):
        """
        单条数据预测
        
        Args:
            features_dict: 特征字典
        
        Returns:
            预测结果字典
        """
        # 创建DataFrame
        df = self.spark.createDataFrame([features_dict])
        predictions = self.predict(df)
        
        result = predictions.select('prediction', 'probability').collect()[0]
        
        return {
            'prediction': int(result['prediction']),
            'probability': result['probability'].toArray().tolist(),
            'risk_level': self._get_risk_level(result['prediction'])
        }
    
    def _get_risk_level(self, prediction):
        """
        获取风险等级
        
        Args:
            prediction: 预测值
        
        Returns:
            风险等级描述
        """
        if prediction == 0:
            return "低风险"
        elif prediction == 1:
            return "中风险"
        else:
            return "高风险"
    
    def cross_validate(self, df, num_folds=5):
        """
        交叉验证
        
        Args:
            df: 数据DataFrame
            num_folds: 折数
        
        Returns:
            交叉验证结果
        """
        model = self.create_model()
        
        paramGrid = ParamGridBuilder() \
            .addGrid(model.maxDepth, [5, 10, 15]) \
            .addGrid(model.numTrees, [50, 100, 150]) \
            .build()
        
        evaluator = BinaryClassificationEvaluator(
            labelCol="label",
            rawPredictionCol="rawPrediction",
            metricName="areaUnderROC"
        )
        
        crossval = CrossValidator(
            estimator=model,
            estimatorParamMaps=paramGrid,
            evaluator=evaluator,
            numFolds=num_folds,
            seed=42
        )
        
        print(f"开始 {num_folds} 折交叉验证...")
        cv_model = crossval.fit(df)
        
        return {
            'avg_auc': cv_model.avgMetrics[0],
            'best_model_params': cv_model.bestModel.extractParamMap()
        }
    
    def get_feature_importance(self, feature_names):
        """
        获取特征重要性
        
        Args:
            feature_names: 特征名称列表
        
        Returns:
            特征重要性字典
        """
        if self.feature_importance is None:
            return None
        
        importance_dict = {}
        for name, importance in zip(feature_names, self.feature_importance):
            importance_dict[name] = float(importance)
        
        # 排序
        sorted_importance = dict(sorted(importance_dict.items(), 
                                       key=lambda x: x[1], reverse=True))
        
        return sorted_importance
    
    def save_model(self, path):
        """
        保存模型
        
        Args:
            path: 保存路径
        """
        if self.pipeline_model:
            self.pipeline_model.save(path)
            print(f"模型已保存到: {path}")
    
    def load_model(self, path):
        """
        加载模型
        
        Args:
            path: 模型路径
        """
        if self.model_type == 'random_forest':
            from pyspark.ml.classification import RandomForestClassificationModel
            self.pipeline_model = RandomForestClassificationModel.load(path)
        elif self.model_type == 'logistic_regression':
            from pyspark.ml.classification import LogisticRegressionModel
            self.pipeline_model = LogisticRegressionModel.load(path)
        elif self.model_type == 'gbt':
            from pyspark.ml.classification import GBTClassificationModel
            self.pipeline_model = GBTClassificationModel.load(path)
        
        print(f"模型已从 {path} 加载")


class RiskAssessment:
    """
    风险评估工具类
    """
    
    @staticmethod
    def calculate_risk_score(features):
        """
        计算综合风险评分
        
        Args:
            features: 特征字典
        
        Returns:
            风险评分
        """
        score = 0
        
        # 年龄风险
        age = features.get('age', 0)
        if age > 60:
            score += 20
        elif age > 45:
            score += 15
        elif age > 30:
            score += 10
        
        # BMI风险
        bmi = features.get('bmi', 0)
        if bmi > 30:
            score += 15
        elif bmi > 25:
            score += 10
        
        # 血压风险
        bp_systolic = features.get('blood_pressure_systolic', 0)
        bp_diastolic = features.get('blood_pressure_diastolic', 0)
        if bp_systolic > 140 or bp_diastolic > 90:
            score += 20
        elif bp_systolic > 130 or bp_diastolic > 85:
            score += 10
        
        # 血糖风险
        glucose = features.get('blood_glucose', 0)
        if glucose > 126:
            score += 20
        elif glucose > 100:
            score += 10
        
        # 胆固醇风险
        cholesterol = features.get('cholesterol', 0)
        if cholesterol > 240:
            score += 15
        elif cholesterol > 200:
            score += 10
        
        # 生活方式风险
        if features.get('smoking', 0) == 1:
            score += 15
        if features.get('alcohol_consumption', 0) == 1:
            score += 10
        if features.get('physical_activity', 0) < 3:
            score += 10
        if features.get('family_history', 0) == 1:
            score += 15
        
        return min(score, 100)  # 最大100分
    
    @staticmethod
    def get_risk_category(score):
        """
        根据评分获取风险类别
        
        Args:
            score: 风险评分
        
        Returns:
            风险类别
        """
        if score < 30:
            return "低风险"
        elif score < 60:
            return "中风险"
        else:
            return "高风险"
    
    @staticmethod
    def get_recommendations(features, risk_score):
        """
        获取健康建议
        
        Args:
            features: 特征字典
            risk_score: 风险评分
        
        Returns:
            建议列表
        """
        recommendations = []
        
        if features.get('bmi', 0) > 25:
            recommendations.append("建议控制体重，BMI应保持在18.5-24.9之间")
        
        if features.get('blood_pressure_systolic', 0) > 130:
            recommendations.append("血压偏高，建议减少盐分摄入，定期监测血压")
        
        if features.get('blood_glucose', 0) > 100:
            recommendations.append("血糖偏高，建议控制糖分摄入，定期检查血糖")
        
        if features.get('cholesterol', 0) > 200:
            recommendations.append("胆固醇偏高，建议减少高脂肪食物摄入")
        
        if features.get('smoking', 0) == 1:
            recommendations.append("建议戒烟，吸烟是多种慢性病的主要风险因素")
        
        if features.get('alcohol_consumption', 0) == 1:
            recommendations.append("建议限制饮酒，过量饮酒会增加慢性病风险")
        
        if features.get('physical_activity', 0) < 3:
            recommendations.append("建议增加体育锻炼，每周至少150分钟中等强度运动")
        
        if features.get('sleep_hours', 0) < 7:
            recommendations.append("建议保证充足睡眠，成年人每天需要7-9小时睡眠")
        
        if features.get('stress_level', 0) > 6:
            recommendations.append("建议学习压力管理技巧，长期高压会影响健康")
        
        if not recommendations:
            recommendations.append("您的健康状况良好，请继续保持健康的生活方式")
        
        return recommendations