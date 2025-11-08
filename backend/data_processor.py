import pandas as pd
import json
import logging
from datetime import datetime, timezone
import numpy as np
from io import BytesIO
import uuid


logger = logging.getLogger(__name__)

class DataProcessor:    
    @staticmethod
    def ingest_csv(file_content):
        try:
            df = pd.read_csv(BytesIO(file_content))
            logger.info(f"Ingested CSV with {len(df)} rows")
            return df
        except Exception as e:
            logger.error(f"Error ingesting CSV: {str(e)}")
            raise ValueError(f"Invalid CSV format: {str(e)}")
    
    @staticmethod
    def ingest_json(file_content):
        try:
            data = json.loads(file_content.decode('utf-8'))
            if isinstance(data, list):
                df = pd.DataFrame(data)
            else:
                df = pd.DataFrame([data])
            logger.info(f"Ingested JSON with {len(df)} rows")
            return df
        except Exception as e:
            logger.error(f"Error ingesting JSON: {str(e)}")
            raise ValueError(f"Invalid JSON format: {str(e)}")
    
    @staticmethod
    def clean_data(df):
        try:
            original_count = len(df)
            
            if 'Amount' in df.columns:
                median_amount = df['Amount'].median()
                df['Amount'] = df['Amount'].fillna(median_amount)
                
                df.loc[df['Amount'] <= 0, 'Amount'] = median_amount
            
            critical_fields = ['TransactionID', 'CustomerID']
            for field in critical_fields:
                if field in df.columns:
                    df = df.dropna(subset=[field])
            
            if 'TransactionID' in df.columns:
                df = df.drop_duplicates(subset=['TransactionID'])
            
            if 'Timestamp' in df.columns:
                df['Timestamp'] = pd.to_datetime(df['Timestamp'], errors='coerce')
                df['Timestamp'] = df['Timestamp'].fillna(pd.Timestamp.utcnow())
                df = df[df['Timestamp'] <= pd.Timestamp.utcnow()]
            else:
                df['Timestamp'] = datetime.now(timezone.utc)
            
            if 'MerchantID' not in df.columns:
                df['MerchantID'] = df.get('MerchantID', 0) 
            
            if 'Category' not in df.columns:
                df['Category'] = df.get('Category', 'Other')
            
            if 'Location' not in df.columns and 'MerchantID' in df.columns:
                df['Location'] = df.get('Location', 'Unknown')
            
            cleaned_count = len(df)
            logger.info(f"Cleaned data: {original_count} -> {cleaned_count} rows")
            
            return df, {
                'original_count': original_count,
                'cleaned_count': cleaned_count,
                'removed_count': original_count - cleaned_count
            }
            
        except Exception as e:
            logger.error(f"Error cleaning data: {str(e)}")
            raise
    
    @staticmethod
    def validate_transaction_data(df):
        required_fields = ['TransactionID', 'Amount', 'CustomerID']
        missing_fields = [f for f in required_fields if f not in df.columns or df[f].isna().any()]
        
        if missing_fields:
            raise ValueError(f"Missing required fields: {', '.join(missing_fields)}")
        
        return True
    
    @staticmethod
    def generate_sample_transactions(count=100):
        np.random.seed(42)
        
        transactions = []
        for i in range(count):
            is_fraud = np.random.random() < 0.15 
            
            if is_fraud:
                amount = np.random.uniform(500, 5000) 
                hour = np.random.choice([0, 1, 2, 3, 23])
                anomaly_score = np.random.uniform(0.6, 0.99)
            else:
                amount = np.random.uniform(10, 300) 
                hour = np.random.choice(range(8, 22)) 
                anomaly_score = np.random.uniform(0.01, 0.49)
            
            timestamp = datetime.now(timezone.utc).replace(
    hour=hour,
    minute=np.random.randint(0, 60),
    second=np.random.randint(0, 60),
    microsecond=0
)

            
            transaction = {
                'TransactionID': str(uuid.uuid4()),
                'Amount': round(amount, 2),
                'CustomerID': np.random.randint(1000, 2000),
                'MerchantID': np.random.randint(2000, 3000),
                'Timestamp': timestamp.isoformat(),
                'Category': np.random.choice(['Online', 'Travel', 'Retail', 'Food', 'Other']),
                'Location': f"Location {np.random.randint(1, 100)}",
                'AnomalyScore': round(anomaly_score, 4),
                'IsFraud': int(is_fraud)
            }
            transactions.append(transaction)
        
        df = pd.DataFrame(transactions)
        logger.info(f"Generated {count} sample transactions")
        return df
