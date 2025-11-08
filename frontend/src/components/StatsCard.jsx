import { Card, CardContent } from "@/components/ui/card";
import { ArrowUpRight, ArrowDownRight } from "lucide-react";

const StatsCard = ({ title, value, icon: Icon, color, subtitle, trend, testId }) => {
  const colorClasses = {
    blue: "from-blue-500 to-cyan-500",
    red: "from-red-500 to-pink-500",
    orange: "from-orange-500 to-yellow-500",
    green: "from-green-500 to-emerald-500",
    purple: "from-purple-500 to-indigo-500"
  };

  const bgColorClasses = {
    blue: "bg-blue-50",
    red: "bg-red-50",
    orange: "bg-orange-50",
    green: "bg-green-50",
    purple: "bg-purple-50"
  };

  return (
    <Card className="glass-card hover-lift" data-testid={testId}>
      <CardContent className="p-6">
        <div className="flex items-start justify-between">
          <div className="flex-1">
            <p className="text-sm font-medium text-gray-600 mb-1">{title}</p>
            <h3 className="text-3xl font-bold gradient-text mb-2" data-testid={`${testId}-value`}>
              {value}
            </h3>
            {subtitle && (
              <p className="text-sm text-gray-500" data-testid={`${testId}-subtitle`}>{subtitle}</p>
            )}
            {trend && (
              <div className="flex items-center mt-2 text-sm">
                {trend > 0 ? (
                  <ArrowUpRight className="w-4 h-4 text-green-500 mr-1" />
                ) : (
                  <ArrowDownRight className="w-4 h-4 text-red-500 mr-1" />
                )}
                <span className={trend > 0 ? "text-green-500" : "text-red-500"}>
                  {Math.abs(trend)}%
                </span>
              </div>
            )}
          </div>
          <div className={`p-3 rounded-xl bg-gradient-to-br ${colorClasses[color]} ${bgColorClasses[color]}`}>
            <Icon className="w-6 h-6 text-white" />
          </div>
        </div>
      </CardContent>
    </Card>
  );
};

export default StatsCard;
