'use client';

import { Card, CardContent } from "@/components/ui/card";
import { formatCurrency, formatNumber, formatPercentage } from "@/lib/utils";

interface MetricsCardProps {
  title: string;
  value: string | number;
  icon: string;
  description?: string;
  change?: number;
  changeType?: 'percentage' | 'currency' | 'number';
}

export function MetricsCard({ 
  title, 
  value, 
  icon, 
  description, 
  change, 
  changeType = 'percentage' 
}: MetricsCardProps) {
  const formatChange = (change: number) => {
    switch (changeType) {
      case 'currency':
        return formatCurrency(change);
      case 'number':
        return formatNumber(change);
      default:
        return formatPercentage(change);
    }
  };

  const changeColor = change !== undefined 
    ? change >= 0 ? 'text-green-600' : 'text-red-600'
    : 'text-gray-500';

  return (
    <Card className="relative overflow-hidden group hover:shadow-xl transition-all duration-300 border-2 border-gray-200 dark:border-gray-700 hover:border-blue-300 dark:hover:border-blue-600 bg-gradient-to-br from-white/90 to-white/70 backdrop-blur-sm">
      <div className="absolute inset-0 bg-gradient-to-br from-blue-500/10 to-purple-600/10 opacity-0 group-hover:opacity-100 transition-opacity duration-300" />
      
      <CardContent className="p-6 relative z-10">
        <div className="flex items-center justify-between">
          <div className="flex-1">
            <div className="flex items-center gap-2 mb-2">
              <span className="text-2xl">{icon}</span>
              <h3 className="text-sm font-medium text-gray-600 dark:text-gray-300">
                {title}
              </h3>
            </div>
            
            <div className="space-y-1">
              <p className="text-2xl font-bold text-gray-900 dark:text-gray-100">
                {typeof value === 'number' ? formatCurrency(value) : value}
              </p>
              
              {change !== undefined && (
                <p className={`text-sm font-medium ${changeColor}`}>
                  {change >= 0 ? '+' : ''}{formatChange(change)}
                </p>
              )}
              
              {description && (
                <p className="text-xs text-gray-500 dark:text-gray-400">
                  {description}
                </p>
              )}
            </div>
          </div>
          
          <div className="w-12 h-12 rounded-full bg-gradient-to-br from-blue-500/20 to-purple-600/20 flex items-center justify-center group-hover:scale-110 transition-transform duration-300">
            <span className="text-xl">{icon}</span>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
