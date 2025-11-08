import os
os.environ["JAVA_HOME"] = r"C:\Program Files\Java\jdk-21"
os.environ["HADOOP_HOME"] = r"C:\hadoop"
os.environ["PATH"] = os.path.join(os.environ["JAVA_HOME"], "bin") + ";" + \
                     os.path.join(os.environ["HADOOP_HOME"], "bin") + ";" + \
                     os.environ["PATH"]
os.environ["PYSPARK_PYTHON"] = r'"C:\Users\Anant Singh\AppData\Local\Programs\Python\Python311\python.exe"'
os.environ["PYSPARK_DRIVER_PYTHON"] = os.environ["PYSPARK_PYTHON"]
print("JAVA_HOME:", os.environ["JAVA_HOME"])
print("HADOOP_HOME:", os.environ["HADOOP_HOME"])
print("PYSPARK_PYTHON:", os.environ["PYSPARK_PYTHON"])

import pandas as pd
import numpy as np
from pyspark.sql import SparkSession
from pyspark.ml import Pipeline
from pyspark.ml.feature import VectorAssembler, StandardScaler, StringIndexer
from pyspark.ml.classification import GBTClassifier
from pyspark.ml.evaluation import BinaryClassificationEvaluator
from datetime import datetime, timezone
import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# # Set environment variables for Spark on Windows
# os.environ['JAVA_HOME'] = "C:\\Program Files\\Java\\jdk-21"
# os.environ['HADOOP_HOME'] = "C:\\hadoop"
# os.environ['PATH'] = os.path.join(os.environ['JAVA_HOME'], 'bin') + ";" + \
#                      os.path.join(os.environ['HADOOP_HOME'], 'bin') + ";" + os.environ['PATH']
# # os.environ['PYSPARK_PYTHON'] = os.path.abspath("python.exe")
# # import os

# os.environ["PYSPARK_PYTHON"] = r"C:\Python311\python.exe"
# os.environ["PYSPARK_DRIVER_PYTHON"] = os.environ["PYSPARK_PYTHON"]




class FraudDetectionModel:
    def __init__(self, fraud_threshold=0.5):
        self.fraud_threshold = fraud_threshold
        self.spark = SparkSession.builder \
            .appName("FraudDetection") \
            .master("local[*]") \
            .config("spark.driver.memory", "2g") \
            .config("spark.executor.memory", "2g") \
            .config("spark.sql.shuffle.partitions", 8) \
            .getOrCreate()
        self.spark.sparkContext.setLogLevel("ERROR")
        self.model = None
        self.pipeline = None
        self.feature_cols = []
        self.metrics = {}

    def load_and_merge_data(self, data_dir="C:/Users/Anant Singh/Documents/Fruad/backend/data"):
        try:
            transactions = pd.read_csv(os.path.join(data_dir, "transaction_records.csv"))
            metadata = pd.read_csv(os.path.join(data_dir, "transaction_metadata.csv"))
            merchant = pd.read_csv(os.path.join(data_dir, "merchant_data.csv"))
            anomaly = pd.read_csv(os.path.join(data_dir, "anomaly_scores.csv"))
            category = pd.read_csv(os.path.join(data_dir, "transaction_category_labels.csv"))
            df = transactions.merge(metadata, on='TransactionID', how='left')
            df = df.merge(merchant, on='MerchantID', how='left')
            df = df.merge(anomaly, on='TransactionID', how='left')
            df = df.merge(category, on='TransactionID', how='left')
            df['Timestamp'] = pd.to_datetime(df['Timestamp'], errors='coerce').fillna(pd.Timestamp.utcnow())
            df['Category'] = df['Category'].fillna('Other')
            df['IsFraud'] = (df['AnomalyScore'].fillna(0) > self.fraud_threshold).astype(int)

            logger.info(f"Loaded {len(df)} transactions")
            return df
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            raise

    def engineer_features(self, df):
        try:
            df['Hour'] = df['Timestamp'].dt.hour
            df['DayOfWeek'] = df['Timestamp'].dt.dayofweek
            df['IsWeekend'] = df['DayOfWeek'].isin([5, 6]).astype(int)
            df['IsNightTime'] = df['Hour'].isin(range(0, 6)).astype(int)
            cust_stats = df.groupby('CustomerID').agg({
                'Amount': ['mean', 'std', 'count'],
                'IsFraud': 'sum'
            }).reset_index()
            cust_stats.columns = ['CustomerID', 'AvgAmount', 'StdAmount', 'TxnCount', 'FraudCount']
            cust_stats['StdAmount'] = cust_stats['StdAmount'].fillna(1)
            cust_stats['FraudRate'] = cust_stats['FraudCount'] / cust_stats['TxnCount']
            df = df.merge(cust_stats, on='CustomerID', how='left')
            merch_stats = df.groupby('MerchantID').agg({
                'Amount': 'mean',
                'IsFraud': 'mean'
            }).reset_index()
            merch_stats.columns = ['MerchantID', 'MerchantAvgAmount', 'MerchantFraudRate']
            df = df.merge(merch_stats, on='MerchantID', how='left')

            df['AmountLog'] = np.log1p(df['Amount'])
            df['AmountDeviation'] = (df['Amount'] - df['AvgAmount']) / (df['StdAmount'] + 1)

            logger.info("Feature engineering completed")
            return df.fillna(0)
        except Exception as e:
            logger.error(f"Error in feature engineering: {e}")
            raise

    def train_model(self, df, test_size=0.3):
        try:
            spark_df = self.spark.createDataFrame(df)

            numeric_features = [
                'Amount', 'AmountLog', 'Hour', 'DayOfWeek', 'IsWeekend',
                'IsNightTime', 'AvgAmount', 'StdAmount', 'TxnCount',
                'FraudRate', 'MerchantAvgAmount', 'MerchantFraudRate',
                'AmountDeviation', 'AnomalyScore'
            ]

            category_indexer = StringIndexer(inputCol='Category', outputCol='CategoryIndex')
            assembler = VectorAssembler(inputCols=numeric_features + ['CategoryIndex'], outputCol='features_raw')
            scaler = StandardScaler(inputCol='features_raw', outputCol='features')
            gbt = GBTClassifier(featuresCol='features', labelCol='IsFraud', maxIter=20, maxDepth=5, stepSize=0.1)
            self.pipeline = Pipeline(stages=[category_indexer, assembler, scaler, gbt])

            train_df, test_df = spark_df.randomSplit([1-test_size, test_size], seed=42)
            self.model = self.pipeline.fit(train_df)

            predictions = self.model.transform(test_df)
            evaluator = BinaryClassificationEvaluator(labelCol='IsFraud', metricName='areaUnderROC')
            auc = evaluator.evaluate(predictions)

            self.metrics = {
                'auc': float(auc),
                'training_samples': train_df.count(),
                'test_samples': test_df.count(),
                'trained_at': datetime.now(timezone.utc).isoformat()
            }
            logger.info(f"Model trained successfully. AUC={auc:.4f}")
            return self.metrics
        except Exception as e:
            logger.error(f"Error training model: {e}")
            raise

    def predict(self, df):
        if self.model is None:
            raise ValueError("Model not trained")
        try:
            df = self.engineer_features(df)
            spark_df = self.spark.createDataFrame(df)
            predictions = self.model.transform(spark_df)
            result_df = predictions.select('TransactionID','prediction','probability').toPandas()
            result_df['FraudProbability'] = result_df['probability'].apply(lambda x: float(x[1]))
            result_df['IsFraud'] = result_df['prediction'].astype(int)
            return result_df.drop(['prediction','probability'], axis=1)
        except Exception as e:
            logger.error(f"Error in prediction: {e}")
            raise

    def save_model(self, path="models/fraud_model"):
        abs_path = os.path.abspath(path).replace("\\","/")
        os.makedirs(abs_path, exist_ok=True)
        self.model.write().overwrite().save(abs_path)
        logger.info(f"Model saved at {abs_path}")

    def load_model(self, path="models/fraud_model"):
        from pyspark.ml import PipelineModel
        abs_path = os.path.abspath(path).replace("\\","/")
        self.model = PipelineModel.load(abs_path)
        logger.info(f"Model loaded from {abs_path}")

    def stop(self):
        if self.spark:
            self.spark.stop()


if __name__ == "__main__":
    data_dir = "C:/Users/Anant Singh/Documents/Fruad/backend/data"
    model = FraudDetectionModel(fraud_threshold=0.5)
    df = model.load_and_merge_data(data_dir)
    df = model.engineer_features(df)
    metrics = model.train_model(df)
    print(metrics)
