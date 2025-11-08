import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";
import { AlertTriangle, CheckCircle } from "lucide-react";

const AlertsList = ({ alerts, onAcknowledge }) => {
  if (!alerts || alerts.length === 0) {
    return (
      <div className="text-center py-12" data-testid="no-alerts">
        <CheckCircle className="w-16 h-16 text-green-500 mx-auto mb-4" />
        <p className="text-gray-500 text-lg font-medium">No alerts at this time</p>
        <p className="text-gray-400 text-sm">All transactions are looking good!</p>
      </div>
    );
  }

  return (
    <ScrollArea className="h-[500px] w-full" data-testid="alerts-list">
      <div className="space-y-4">
        {alerts.map((alert) => (
          <div
            key={alert.id}
            className={`p-4 rounded-lg border-2 transition-all ${
              alert.acknowledged
                ? 'bg-gray-50 border-gray-200 opacity-60'
                : 'bg-red-50 border-red-200 hover:shadow-md pulse-alert'
            }`}
            data-testid={`alert-${alert.id}`}
          >
            <div className="flex items-start justify-between gap-4">
              <div className="flex items-start gap-3 flex-1">
                <div className="p-2 bg-red-100 rounded-lg">
                  <AlertTriangle className="w-5 h-5 text-red-600" />
                </div>
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-1">
                    <h4 className="font-semibold text-gray-900" data-testid={`alert-title-${alert.id}`}>
                      Transaction #{alert.transaction_id}
                    </h4>
                    <Badge variant={alert.severity === 'high' ? 'destructive' : 'default'}>
                      {alert.severity.toUpperCase()}
                    </Badge>
                    {alert.acknowledged && (
                      <Badge variant="secondary" className="bg-green-100 text-green-800">
                        <CheckCircle className="w-3 h-3 mr-1" />
                        Acknowledged
                      </Badge>
                    )}
                  </div>
                  <p className="text-sm text-gray-700 mb-2" data-testid={`alert-message-${alert.id}`}>
                    {alert.message}
                  </p>
                  <div className="flex items-center gap-4 text-xs text-gray-500">
                    <span>Amount: ₹{alert.amount.toFixed(2)}</span>
                    <span>Risk: {(alert.fraud_probability * 100).toFixed(0)}%</span>
                    <span>{new Date(alert.timestamp).toLocaleString()}</span>
                  </div>
                </div>
              </div>
              {!alert.acknowledged && (
                <Button
                  size="sm"
                  variant="outline"
                  onClick={() => onAcknowledge(alert.id)}
                  className="whitespace-nowrap"
                  data-testid={`acknowledge-btn-${alert.id}`}
                >
                  Acknowledge
                </Button>
              )}
            </div>
          </div>
        ))}
      </div>
    </ScrollArea>
  );
};

export default AlertsList;
