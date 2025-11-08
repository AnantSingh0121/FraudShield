import { Badge } from "@/components/ui/badge";
import { ScrollArea } from "@/components/ui/scroll-area";
import { AlertTriangle, CheckCircle } from "lucide-react";

const TransactionTable = ({ transactions }) => {
  if (!transactions || transactions.length === 0) {
    return (
      <div className="text-center py-12" data-testid="no-transactions">
        <p className="text-gray-500">No transactions found</p>
      </div>
    );
  }

  return (
    <ScrollArea className="h-[500px] w-full" data-testid="transaction-table">
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead className="bg-gray-50 sticky top-0 z-10">
            <tr>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                ID
              </th>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Amount
              </th>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Customer
              </th>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Category
              </th>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Time
              </th>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Risk Score
              </th>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Status
              </th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {transactions.map((txn) => (
              <tr 
                key={txn.id} 
                className={`hover:bg-gray-50 transition-colors ${txn.is_fraud === 1 ? 'bg-red-50' : ''}`}
                data-testid={`transaction-row-${txn.transaction_id}`}
              >
                <td className="px-4 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                  #{txn.transaction_id}
                </td>
                <td className="px-4 py-4 whitespace-nowrap text-sm text-gray-900 font-semibold">
                  ₹{txn.amount.toFixed(2)}
                </td>
                <td className="px-4 py-4 whitespace-nowrap text-sm text-gray-600">
                  {txn.customer_id}
                </td>
                <td className="px-4 py-4 whitespace-nowrap">
                  <Badge variant="secondary" className="text-xs">
                    {txn.category || 'Other'}
                  </Badge>
                </td>
                <td className="px-4 py-4 whitespace-nowrap text-sm text-gray-600">
                  {new Date(txn.timestamp).toLocaleString()}
                </td>
                <td className="px-4 py-4 whitespace-nowrap">
                  <div className="flex items-center gap-2">
                    <div className="w-20 bg-gray-200 rounded-full h-2">
                      <div 
                        className={`h-2 rounded-full ${
                          txn.fraud_probability > 0.7 ? 'bg-red-500' :
                          txn.fraud_probability > 0.5 ? 'bg-orange-500' :
                          'bg-green-500'
                        }`}
                        style={{ width: `${(txn.fraud_probability || txn.anomaly_score) * 100}%` }}
                      />
                    </div>
                    <span className="text-xs text-gray-600">
                      {((txn.fraud_probability || txn.anomaly_score) * 100).toFixed(0)}%
                    </span>
                  </div>
                </td>
                <td className="px-4 py-4 whitespace-nowrap">
                  {txn.is_fraud === 1 ? (
                    <Badge variant="destructive" className="flex items-center gap-1 w-fit" data-testid={`fraud-badge-${txn.transaction_id}`}>
                      <AlertTriangle className="w-3 h-3" />
                      Fraud
                    </Badge>
                  ) : (
                    <Badge variant="success" className="flex items-center gap-1 w-fit bg-green-100 text-green-800 hover:bg-green-200" data-testid={`safe-badge-${txn.transaction_id}`}>
                      <CheckCircle className="w-3 h-3" />
                      Safe
                    </Badge>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </ScrollArea>
  );
};

export default TransactionTable;
