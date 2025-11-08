import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Brain, TrendingUp } from "lucide-react";

const ModelMetrics = ({ metrics }) => {
  if (!metrics) return null;

  const metricData = [
    { label: "Accuracy", value: metrics.accuracy, color: "blue" },
    { label: "Precision", value: metrics.precision, color: "green" },
    { label: "Recall", value: metrics.recall, color: "purple" },
    { label: "F1 Score", value: metrics.f1_score, color: "orange" },
    { label: "AUC-ROC", value: metrics.auc, color: "pink" }
  ];

  return (
    <Card className="glass-card hover-lift" data-testid="model-metrics-card">
      <CardHeader>
        <div className="flex items-center justify-between">
          <div>
            <CardTitle className="text-2xl flex items-center gap-2">
              <Brain className="w-6 h-6" />
              ML Model Performance
            </CardTitle>
            <CardDescription>
              Gradient Boosted Trees Classifier
            </CardDescription>
          </div>
          <Badge variant="secondary" className="bg-green-100 text-green-800">
            <TrendingUp className="w-3 h-3 mr-1" />
            Active
          </Badge>
        </div>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-6">
          {metricData.map((metric) => (
            <div key={metric.label} className="space-y-2" data-testid={`metric-${metric.label.toLowerCase().replace(' ', '-')}`}>
              <div className="flex justify-between items-center">
                <span className="text-sm font-medium text-gray-600">{metric.label}</span>
                <span className="text-lg font-bold gradient-text" data-testid={`metric-value-${metric.label.toLowerCase().replace(' ', '-')}`}>
                  {(metric.value * 100).toFixed(2)}%
                </span>
              </div>
              <Progress value={metric.value * 100} className="h-2" />
            </div>
          ))}
        </div>
        <div className="mt-6 grid grid-cols-2 md:grid-cols-4 gap-4 pt-6 border-t">
          <div>
            <p className="text-xs text-gray-500 mb-1">Training Samples</p>
            <p className="text-lg font-semibold" data-testid="training-samples">{metrics.training_samples}</p>
          </div>
          <div>
            <p className="text-xs text-gray-500 mb-1">Test Samples</p>
            <p className="text-lg font-semibold" data-testid="test-samples">{metrics.test_samples}</p>
          </div>
          <div className="md:col-span-2">
            <p className="text-xs text-gray-500 mb-1">Last Trained</p>
            <p className="text-sm font-medium" data-testid="last-trained">
              {new Date(metrics.trained_at).toLocaleString()}
            </p>
          </div>
        </div>
      </CardContent>
    </Card>
  );
};

export default ModelMetrics;
