import { useState, useEffect } from "react";
import axios from "axios";
import { toast } from "sonner";
import { 
  Upload, 
  AlertTriangle, 
  TrendingUp, 
  Activity, 
  Currency,
  CheckCircle,
  XCircle,
  RefreshCw,
  Database,
  Brain,
  BarChart3
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { ScrollArea } from "@/components/ui/scroll-area";
import StatsCard from "@/components/StatsCard";
import TransactionTable from "@/components/TransactionTable";
import AlertsList from "@/components/AlertsList";
import ModelMetrics from "@/components/ModelMetrics";
import FileUpload from "@/components/FileUpload";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;
const INRIcon = () => <span style={{ fontWeight: 'bold', fontSize: '1.2em' }}>₹</span>;

const Dashboard = () => {
  const [stats, setStats] = useState(null);
  const [transactions, setTransactions] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [trainingModel, setTrainingModel] = useState(false);

  useEffect(() => {
    fetchDashboardData();
    const interval = setInterval(fetchDashboardData, 30000);
    return () => clearInterval(interval);
  }, []);

  const fetchDashboardData = async () => {
    try {
      const [statsRes, transactionsRes, alertsRes] = await Promise.all([
        axios.get(`${API}/dashboard-stats`),
        axios.get(`${API}/transactions?limit=100`),
        axios.get(`${API}/alerts?limit=50`)
      ]);
      
      setStats(statsRes.data);
      setTransactions(transactionsRes.data);
      setAlerts(alertsRes.data);
      setLoading(false);
    } catch (error) {
      console.error("Error fetching dashboard data:", error);
      toast.error("Failed to fetch dashboard data");
      setLoading(false);
    }
  };

  const handleTrainModel = async () => {
    setTrainingModel(true);
    toast.info("Training model... This may take a few minutes");
    
    try {
      const response = await axios.post(`${API}/train-model`);
      toast.success(`Model trained successfully! Accuracy: ${(response.data.metrics.accuracy * 100).toFixed(2)}%`);
      await fetchDashboardData();
    } catch (error) {
      console.error("Error training model:", error);
      toast.error(error.response?.data?.detail || "Failed to train model");
    } finally {
      setTrainingModel(false);
    }
  };

  const handleGenerateSampleData = async () => {
    try {
      const response = await axios.post(`${API}/generate-sample-data?count=100`);
      toast.success(response.data.message);
      await fetchDashboardData();
    } catch (error) {
      console.error("Error generating sample data:", error);
      toast.error("Failed to generate sample data");
    }
  };

  const handleFileUpload = async (file) => {
    const formData = new FormData();
    formData.append("file", file);
    
    try {
      const response = await axios.post(`${API}/upload-data`, formData, {
        headers: { "Content-Type": "multipart/form-data" }
      });
      
      toast.success(
        `${response.data.transactions_stored} transactions uploaded. ${response.data.fraud_detected} fraud detected!`
      );
      await fetchDashboardData();
    } catch (error) {
      console.error("Error uploading file:", error);
      toast.error(error.response?.data?.detail || "Failed to upload file");
    }
  };

  const handleClearData = async () => {
    if (window.confirm("Are you sure you want to clear all data?")) {
      try {
        await axios.delete(`${API}/clear-data`);
        toast.success("All data cleared");
        await fetchDashboardData();
      } catch (error) {
        console.error("Error clearing data:", error);
        toast.error("Failed to clear data");
      }
    }
  };

  const handleAcknowledgeAlert = async (alertId) => {
    try {
      await axios.patch(`${API}/alerts/${alertId}/acknowledge`);
      toast.success("Alert acknowledged");
      await fetchDashboardData();
    } catch (error) {
      console.error("Error acknowledging alert:", error);
      toast.error("Failed to acknowledge alert");
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <RefreshCw className="w-12 h-12 animate-spin mx-auto mb-4 text-white" />
          <p className="text-white text-lg">Loading dashboard...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen p-6" data-testid="fraud-detection-dashboard">
      <div className="max-w-7xl mx-auto space-y-8 animate-fade-in">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-5xl font-bold text-white mb-2" data-testid="dashboard-title">
              FraudShield
            </h1>
            <p className="text-white/80 text-lg">Real-time Financial Fraud Detection System</p>
          </div>
          <div className="flex gap-3">
            <Button
              onClick={handleGenerateSampleData}
              variant="outline"
              className="bg-white/10 hover:bg-white/20 text-white border-white/30"
              data-testid="generate-sample-data-btn"
            >
              <Database className="w-4 h-4 mr-2" />
              Generate Sample Data
            </Button>
            <Button
              onClick={handleTrainModel}
              disabled={trainingModel}
              className="bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700 text-white"
              data-testid="train-model-btn"
            >
              {trainingModel ? (
                <RefreshCw className="w-4 h-4 mr-2 animate-spin" />
              ) : (
                <Brain className="w-4 h-4 mr-2" />
              )}
              {trainingModel ? "Training..." : "Train Model"}
            </Button>
          </div>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <StatsCard
            title="Total Transactions"
            value={stats?.total_transactions || 0}
            icon={Activity}
            color="blue"
            testId="stat-total-transactions"
          />
          <StatsCard
            title="Fraud Detected"
            value={stats?.fraud_count || 0}
            icon={AlertTriangle}
            color="red"
            subtitle={`${stats?.fraud_rate || 0}% fraud rate`}
            testId="stat-fraud-detected"
          />
          <StatsCard
            title="Total Alerts"
            value={stats?.total_alerts || 0}
            icon={XCircle}
            color="orange"
            testId="stat-total-alerts"
          />
          <StatsCard
            title="Total Amount"
            value={`₹${(stats?.total_amount || 0).toLocaleString()}`}
            icon={INRIcon}
            color="green"
            subtitle={`Avg: ₹${(stats?.avg_amount || 0).toFixed(2)}`}
            testId="stat-total-amount"
          />
        </div>
        <FileUpload onFileUpload={handleFileUpload} />
        {stats?.model_metrics && <ModelMetrics metrics={stats.model_metrics} />}
        <Card className="glass-card hover-lift" data-testid="main-content-card">
          <CardHeader>
            <CardTitle className="text-2xl flex items-center gap-2">
              <BarChart3 className="w-6 h-6" />
              Transaction Analysis
            </CardTitle>
            <CardDescription>Monitor and analyze transactions in real-time</CardDescription>
          </CardHeader>
          <CardContent>
            <Tabs defaultValue="transactions" className="w-full">
              <TabsList className="grid w-full grid-cols-3 mb-6">
                <TabsTrigger value="transactions" data-testid="tab-transactions">
                  All Transactions ({transactions.length})
                </TabsTrigger>
                <TabsTrigger value="fraud" data-testid="tab-fraud">
                  Fraudulent ({transactions.filter(t => t.is_fraud === 1).length})
                </TabsTrigger>
                <TabsTrigger value="alerts" data-testid="tab-alerts">
                  Alerts ({alerts.length})
                </TabsTrigger>
              </TabsList>

              <TabsContent value="transactions" data-testid="transactions-content">
                <TransactionTable transactions={transactions} />
              </TabsContent>

              <TabsContent value="fraud" data-testid="fraud-content">
                <TransactionTable 
                  transactions={transactions.filter(t => t.is_fraud === 1)} 
                />
              </TabsContent>

              <TabsContent value="alerts" data-testid="alerts-content">
                <AlertsList 
                  alerts={alerts} 
                  onAcknowledge={handleAcknowledgeAlert}
                />
              </TabsContent>
            </Tabs>
          </CardContent>
        </Card>
        <div className="flex justify-center gap-4">
          <Button
            onClick={fetchDashboardData}
            variant="outline"
            className="bg-white/10 hover:bg-white/20 text-white border-white/30"
            data-testid="refresh-btn"
          >
            <RefreshCw className="w-4 h-4 mr-2" />
            Refresh Data
          </Button>
          <Button
            onClick={handleClearData}
            variant="destructive"
            data-testid="clear-data-btn"
          >
            Clear All Data
          </Button>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
