import os
from fastapi import FastAPI, APIRouter, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone
import pandas as pd

from ml_model import FraudDetectionModel
from data_processor import DataProcessor

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

mongo_url = os.environ.get('MONGO_URL')
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ.get('DB_NAME', 'fraud_db')]

app = FastAPI()
api_router = APIRouter(prefix="/api")
import os

os.environ["JAVA_HOME"] = r"C:\Program Files\Java\jdk-21"
os.environ["SPARK_HOME"] = r"C:\Users\Anant Singh\AppData\Local\Programs\Python\Python311\Lib\site-packages\pyspark"
os.environ["HADOOP_HOME"] = r"C:\hadoop"
os.environ["PYSPARK_PYTHON"] = r"C:\Users\Anant~1\AppData\Local\Programs\Python\Python311\python.exe"
os.environ["PYSPARK_DRIVER_PYTHON"] = os.environ["PYSPARK_PYTHON"]
print("JAVA_HOME:", os.environ["JAVA_HOME"])
print("SPARK_HOME:", os.environ["SPARK_HOME"])
print("HADOOP_HOME:", os.environ["HADOOP_HOME"])
print("PYSPARK_PYTHON:", os.environ["PYSPARK_PYTHON"])


data_processor = DataProcessor()
ml_model: Optional[FraudDetectionModel] = None
model_trained: bool = False
training_in_progress: bool = False

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def get_ml_model(fraud_threshold: float = 0.5):
    global ml_model
    if ml_model is None:
        ml_model = FraudDetectionModel(fraud_threshold=fraud_threshold)
    return ml_model
class Transaction(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    transaction_id: str
    amount: float
    customer_id: str
    merchant_id: Optional[str] = None
    timestamp: str
    category: Optional[str] = "Other"
    location: Optional[str] = "Unknown"
    anomaly_score: Optional[float] = 0.0
    is_fraud: int = 0
    fraud_probability: Optional[float] = 0.0
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class Alert(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    transaction_id: str
    alert_type: str = "fraud_detected"
    severity: str = "high"
    message: str
    fraud_probability: float
    amount: float
    timestamp: str
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    acknowledged: bool = False

class ModelMetrics(BaseModel):
    auc: float
    trained_at: str
    training_samples: int
    test_samples: int

class DataUploadResponse(BaseModel):
    message: str
    transactions_ingested: int
    transactions_stored: int
    fraud_detected: int
    alerts_generated: int

class DashboardStats(BaseModel):
    total_transactions: int
    fraud_count: int
    fraud_rate: float
    total_alerts: int
    total_amount: float
    avg_amount: float
    model_metrics: Optional[Dict[str, Any]] = None

@api_router.get("/")
async def root():
    return {"message": "Fraud Detection System API", "status": "running"}

@api_router.post("/train-model")
async def train_model(background_tasks: BackgroundTasks):
    global model_trained, training_in_progress
    if training_in_progress:
        raise HTTPException(status_code=409, detail="Model training already in progress")

    try:
        training_in_progress = True
        fraud_threshold = float(os.getenv("FRAUD_THRESHOLD", 0.5))
        model = get_ml_model(fraud_threshold=fraud_threshold)
        df = model.load_and_merge_data()
        df = model.engineer_features(df)
        metrics = model.train_model(df)
        model.save_model(path=os.getenv("MODEL_PATH", "models/fraud_model"))
        await db.model_metrics.insert_one({**metrics, 'stored_at': datetime.now(timezone.utc).isoformat()})

        model_trained = True
        training_in_progress = False
        return {"message": "Model trained successfully", "metrics": metrics}
    except Exception as e:
        training_in_progress = False
        logger.error(f"Error training model: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/upload-data", response_model=DataUploadResponse)
async def upload_data(file: UploadFile = File(...)):
    global model_trained
    try:
        content = await file.read()
        if file.filename.endswith('.csv'):
            df = data_processor.ingest_csv(content)
        elif file.filename.endswith('.json'):
            df = data_processor.ingest_json(content)
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format. Use CSV or JSON.")

        df, cleaning_stats = data_processor.clean_data(df)

        fraud_detected = 0
        alerts_generated = 0
        if model_trained and ml_model is not None:
            try:
                predictions = ml_model.predict(df)
                df = df.merge(predictions, on='TransactionID', how='left')
                fraud_detected = int(df['IsFraud'].sum())
                fraud_txns = df[df['IsFraud'] == 1]
                for _, txn in fraud_txns.iterrows():
                    alert = Alert(
                        transaction_id=str(txn['TransactionID']),
                        message=f"Suspicious transaction detected: ${txn['Amount']:.2f}",
                        fraud_probability=float(txn.get('FraudProbability', 0.0)),
                        amount=float(txn['Amount']),
                        timestamp=str(txn['Timestamp'])
                    )
                    await db.alerts.insert_one(alert.model_dump())
                    alerts_generated += 1
            except Exception as e:
                logger.warning(f"Prediction failed: {str(e)}")

        transactions = []
        for _, row in df.iterrows():
            txn = Transaction(
                transaction_id=str(row.get('TransactionID', '0')),
                amount=float(row.get('Amount', 0.0)),
                customer_id=str(row.get('CustomerID', '0')),
                merchant_id=str(row.get('MerchantID', '0')),
                timestamp=str(row.get('Timestamp', datetime.now(timezone.utc).isoformat())),
                category=str(row.get('Category', 'Other')),
                location=str(row.get('Location', 'Unknown')),
                anomaly_score=float(row.get('AnomalyScore', 0.0)),
                is_fraud=int(row.get('IsFraud', 0)),
                fraud_probability=float(row.get('FraudProbability', 0.0))
            )
            transactions.append(txn.model_dump())

        if transactions:
            await db.transactions.insert_many(transactions)

        return DataUploadResponse(
            message="Data uploaded and processed successfully",
            transactions_ingested=cleaning_stats['original_count'],
            transactions_stored=len(transactions),
            fraud_detected=fraud_detected,
            alerts_generated=alerts_generated
        )
    except Exception as e:
        logger.error(f"Error uploading data: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/transactions", response_model=List[Transaction])
async def get_transactions(limit: int = 100, fraud_only: bool = False):
    try:
        query = {"is_fraud": 1} if fraud_only else {}
        transactions = await db.transactions.find(query, {"_id": 0}).sort("created_at", -1).limit(limit).to_list(limit)
        return transactions
    except Exception as e:
        logger.error(f"Error fetching transactions: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/alerts", response_model=List[Alert])
async def get_alerts(limit: int = 50):
    try:
        alerts = await db.alerts.find({}, {"_id": 0}).sort("created_at", -1).limit(limit).to_list(limit)
        return alerts
    except Exception as e:
        logger.error(f"Error fetching alerts: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.patch("/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(alert_id: str):
    try:
        result = await db.alerts.update_one({"id": alert_id}, {"$set": {"acknowledged": True}})
        if result.modified_count == 0:
            raise HTTPException(status_code=404, detail="Alert not found")
        return {"message": "Alert acknowledged"}
    except Exception as e:
        logger.error(f"Error acknowledging alert: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/dashboard-stats", response_model=DashboardStats)
async def get_dashboard_stats():
    try:
        total_transactions = await db.transactions.count_documents({})
        fraud_count = await db.transactions.count_documents({"is_fraud": 1})
        total_alerts = await db.alerts.count_documents({})
        fraud_rate = (fraud_count / total_transactions * 100) if total_transactions > 0 else 0

        pipeline = [{"$group": {"_id": None, "total_amount": {"$sum": "$amount"}, "avg_amount": {"$avg": "$amount"}}}]
        amount_stats = await db.transactions.aggregate(pipeline).to_list(1)
        total_amount = amount_stats[0]['total_amount'] if amount_stats else 0
        avg_amount = amount_stats[0]['avg_amount'] if amount_stats else 0

        latest_metrics = await db.model_metrics.find_one({}, {"_id": 0}, sort=[("stored_at", -1)])

        return DashboardStats(
            total_transactions=total_transactions,
            fraud_count=fraud_count,
            fraud_rate=round(fraud_rate, 2),
            total_alerts=total_alerts,
            total_amount=round(total_amount, 2),
            avg_amount=round(avg_amount, 2),
            model_metrics=latest_metrics
        )
    except Exception as e:
        logger.error(f"Error fetching dashboard stats: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/generate-sample-data")
async def generate_sample_data(count: int = 100):
    try:
        df = data_processor.generate_sample_transactions(count)
        transactions = []
        for _, row in df.iterrows():
            txn = Transaction(
                transaction_id=str(row['TransactionID']),
                amount=float(row['Amount']),
                customer_id=str(row['CustomerID']),
                merchant_id=str(row['MerchantID']),
                timestamp=str(row['Timestamp']),
                category=str(row['Category']),
                location=str(row['Location']),
                anomaly_score=float(row['AnomalyScore']),
                is_fraud=int(row['IsFraud'])
            )
            transactions.append(txn.model_dump())
        await db.transactions.insert_many(transactions)
        return {"message": f"{count} sample transactions generated", "transactions_created": len(transactions)}
    except Exception as e:
        logger.error(f"Error generating sample data: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.delete("/clear-data")
async def clear_data():
    try:
        await db.transactions.delete_many({})
        await db.alerts.delete_many({})
        return {"message": "All data cleared"}
    except Exception as e:
        logger.error(f"Error clearing data: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
app.include_router(api_router)
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.on_event("startup")
async def startup_event():
    logger.info("Fraud Detection System started")
    await db.transactions.create_index("transaction_id")
    await db.transactions.create_index("is_fraud")
    await db.alerts.create_index("transaction_id")

@app.on_event("shutdown")
async def shutdown_event():
    client.close()
    if ml_model is not None:
        try:
            ml_model.stop()
        except Exception as e:
            logger.warning(f"Error stopping Spark session: {str(e)}")
    logger.info("Fraud Detection System stopped")
