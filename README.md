# FraudShield | Fullstack Fraud Detection Dashboard

A modern fullstack application for real-time fraud detection and analytics. Built with Python, FastAPI, PySpark, React and Tailwind CSS, FraudShield enables monitoring, analyzing and visualizing transactional data with predictive insights.

---

## Table of Contents

* [Project Overview](#project-overview)
* [Features](#features)
* [Tech Stack](#tech-stack)
* [Machine Learning Model](#machine-learning-model)
* [Installation](#installation)
* [Environment Variables](#environment-variables)
* [Usage](#usage)
* [Folder Structure](#folder-structure)
* [Contributing](#contributing)
* [License](#license)

---

## Project Overview

FraudShield is designed to help businesses detect and analyze fraudulent activities efficiently. The backend uses PySpark for distributed data processing, a pre-trained ML model for fraud prediction and FastAPI for serving APIs. The frontend dashboard provides interactive visualizations, alerts and statistical insights.

---

## Features

* Real-time fraud alerts
* Transaction analytics and summaries
* Dashboard statistics (total amount, average amount, risk scores)
* Predictive modeling using PySpark and Gradient Boosted Trees
* Interactive React frontend with Tailwind CSS
* Support for INR currency formatting
* Secure API endpoints with CORS and authentication

---

## Tech Stack

**Backend:**

* Python 3.11
* FastAPI
* PySpark
* Pandas, NumPy
* MongoDB

**Frontend:**

* React
* Tailwind CSS
* TypeScript
* Charting: Recharts

**Dev Tools:**

* VS Code
* Node.js
* Git

---

## Machine Learning Model

FraudShield uses a **Gradient Boosted Trees (GBT) classifier** implemented with **PySpark MLlib** to predict fraudulent transactions.

*Workflow:*

1. **Data Ingestion & Cleaning**

   * Load CSV/JSON transaction data.
   * Handle missing values, outliers and incorrect timestamps.
   * Remove duplicates and invalid transactions.

2. **Feature Engineering**

   * Extract temporal features: `Hour`, `DayOfWeek`, `IsWeekend`, `IsNightTime`.
   * Compute customer-level statistics: average transaction amount, standard deviation, transaction count, fraud rate.
   * Compute merchant-level statistics: average amount, fraud rate.
   * Create derived features: `AmountLog`, `AmountDeviation`.

3. **Model Training**

   * Split dataset into training and test sets (default 70/30 split).
   * Encode categorical variables with `StringIndexer`.
   * Assemble features using `VectorAssembler` and scale them with `StandardScaler`.
   * Train a `GBTClassifier` to predict `IsFraud`.
   * Evaluate model performance using **Area Under ROC (AUC)**.

4. **Prediction & Scoring**

   * Transform new transaction data using the same feature engineering pipeline.
   * Output `FraudProbability` and `IsFraud` flag for each transaction.
   * Can be used in real-time or batch scoring pipelines.

5. **Model Persistence**

   * Save and load the trained model using PySpark's `PipelineModel`.
   * Ensures reproducibility and integration with production APIs.

*Note:* `CategoryIndex` is generated after `StringIndexer` during pipeline execution. All missing values are safely filled with `0` before training.

---

## Installation

### Prerequisites

* Python 3.11+
* Node.js 18+
* MongoDB
* Java 21
* Spark 3.x
* Hadoop (winutils.exe if on Windows)

### Steps

1. **Clone the repository**

```bash
git clone <repository-url>
cd <repository-folder>
```

2. **Setup Python environment**

```bash
python -m venv venv
```

**Activate the environment:**

```bash
# Linux/Mac
source venv/bin/activate

# Windows
venv\Scripts\activate
```

**Install Python dependencies:**

```bash
pip install -r requirements.txt
```

3. **Install frontend dependencies**

```bash
cd frontend
npm install
```

---

## Environment Variables

Create a `.env` file in the project root:

```env
MONGO_URL="mongodb://localhost:27017"
DB_NAME="test_database_anant"
JAVA_HOME="C:/Program Files/Java/jdk-21"
SPARK_HOME="C:/spark"
HADOOP_HOME="C:/hadoop"
PYSPARK_PYTHON="C:/Users/Anant Singh/AppData/Local/Programs/Python/Python311/python.exe"
MODEL_PATH="C:/Users/Anant Singh/Documents/FraudShield/backend/models/fraud_model"
```

---

## Usage

### Backend

```bash
cd backend
uvicorn main:app --reload
```

Access APIs at: [http://localhost:8000/api](http://localhost:8000/api)

### Frontend

```bash
cd frontend
npm start
```

Access dashboard at: [http://localhost:3000](http://localhost:3000)

---

## Contributing

1. Fork the repository
2. Create a feature branch:

```bash
git checkout -b feature/my-feature
```

3. Commit changes:

```bash
git commit -m "Add feature"
```

4. Push to branch:

```bash
git push origin feature/my-feature
```

5. Create a Pull Request

---

## License

[MIT](LICENSE)
