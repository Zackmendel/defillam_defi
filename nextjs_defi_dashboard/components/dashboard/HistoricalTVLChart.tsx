'use client';

import { useState, useEffect } from 'react';
import { XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Area, AreaChart } from 'recharts';
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { formatCurrency, getDeFiEra } from "@/lib/utils";
import { fetchHistoricalTVL } from "@/lib/data";
import { HistoricalTVL } from "@/lib/types";

interface ChartDataPoint extends HistoricalTVL {
  dateFormatted: string;
  tvlBillion: number;
  era: string;
}

export function HistoricalTVLChart() {
  const [data, setData] = useState<ChartDataPoint[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const loadData = async () => {
      try {
        setLoading(true);
        const historicalData = await fetchHistoricalTVL();
        
        const chartData = historicalData.map(item => {
          const date = new Date(item.date);
          const era = getDeFiEra(date);
          
          return {
            ...item,
            dateFormatted: date.toLocaleDateString(),
            tvlBillion: item.tvl / 1e9,
            era: era.name
          };
        });
        
        setData(chartData);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load historical TVL data');
      } finally {
        setLoading(false);
      }
    };

    loadData();
  }, []);

  if (loading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>🏛️ DeFi Evolution</CardTitle>
        </CardHeader>
        <CardContent className="h-96 flex items-center justify-center">
          <div className="text-center">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto mb-4"></div>
            <p className="text-gray-500">Loading historical TVL data...</p>
          </div>
        </CardContent>
      </Card>
    );
  }

  if (error) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>🏛️ DeFi Evolution</CardTitle>
        </CardHeader>
        <CardContent className="h-96 flex items-center justify-center">
          <div className="text-center text-red-500">
            <p>⚠️ {error}</p>
            <p className="text-sm text-gray-500 mt-2">
              Unable to fetch live data from DefiLlama API
            </p>
          </div>
        </CardContent>
      </Card>
    );
  }

  const CustomTooltip = ({ active, payload }: { active?: boolean; payload?: Array<{ value: number; payload: { dateFormatted: string; era: string } }> }) => {
    if (active && payload && payload.length) {
      const data = payload[0].payload;
      return (
        <div className="bg-white/95 backdrop-blur-sm p-4 rounded-lg shadow-lg border border-gray-200">
          <p className="font-semibold text-gray-900">{data.dateFormatted}</p>
          <p className="text-blue-600">
            TVL: {formatCurrency(payload[0].value * 1e9)}
          </p>
          <p className="text-sm text-gray-600">Era: {data.era}</p>
        </div>
      );
    }
    return null;
  };

  const maxTVL = Math.max(...data.map(d => d.tvlBillion));
  const latestData = data[data.length - 1];

  return (
    <Card className="overflow-hidden">
      <CardHeader className="bg-gradient-to-r from-blue-50 to-purple-50 dark:from-blue-950/20 dark:to-purple-950/20">
        <CardTitle className="flex items-center gap-2">
          🏛️ DeFi Evolution
          <span className="text-sm font-normal text-gray-600">
            Total Value Locked Over Time
          </span>
        </CardTitle>
      </CardHeader>
      <CardContent className="p-6">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
          <div className="text-center">
            <p className="text-2xl font-bold text-blue-600">
              {formatCurrency(latestData?.tvl || 0)}
            </p>
            <p className="text-sm text-gray-500">Current TVL</p>
          </div>
          <div className="text-center">
            <p className="text-2xl font-bold text-green-600">
              {formatCurrency(maxTVL * 1e9)}
            </p>
            <p className="text-sm text-gray-500">All-Time High</p>
          </div>
          <div className="text-center">
            <p className="text-2xl font-bold text-purple-600">
              {data.length > 0 ? latestData?.era.split(' ')[1] : 'N/A'}
            </p>
            <p className="text-sm text-gray-500">Current Era</p>
          </div>
          <div className="text-center">
            <p className="text-2xl font-bold text-orange-600">
              {data.length}
            </p>
            <p className="text-sm text-gray-500">Data Points</p>
          </div>
        </div>

        <div className="h-96">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={data}>
              <defs>
                <linearGradient id="tvlGradient" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#3B82F6" stopOpacity={0.3}/>
                  <stop offset="95%" stopColor="#3B82F6" stopOpacity={0.05}/>
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" opacity={0.5} />
              <XAxis 
                dataKey="dateFormatted"
                tick={{ fontSize: 12 }}
                tickLine={false}
                axisLine={false}
                interval="preserveStartEnd"
              />
              <YAxis 
                tick={{ fontSize: 12 }}
                tickLine={false}
                axisLine={false}
                tickFormatter={(value) => `$${value}B`}
              />
              <Tooltip content={<CustomTooltip />} />
              <Area
                type="monotone"
                dataKey="tvlBillion"
                stroke="#3B82F6"
                strokeWidth={3}
                fill="url(#tvlGradient)"
                dot={false}
                activeDot={{ r: 6, fill: "#3B82F6" }}
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        <div className="mt-6 grid grid-cols-2 md:grid-cols-4 gap-2 text-xs">
          {[
            { era: "🌱 Origins", period: "Pre-2013", color: "bg-gray-200" },
            { era: "🏗️ Foundation", period: "2013-2016", color: "bg-blue-200" },
            { era: "🧱 Building", period: "2016-2018", color: "bg-green-200" },
            { era: "📈 Expansion", period: "2018-2020", color: "bg-orange-200" },
            { era: "🌞 DeFi Summer", period: "2020-2022", color: "bg-red-200" },
            { era: "⚡ Shock Wave", period: "2022", color: "bg-purple-200" },
            { era: "🚀 Maturation", period: "2023+", color: "bg-cyan-200" }
          ].map((item, index) => (
            <div key={index} className="flex items-center gap-1">
              <div className={`w-3 h-3 rounded-full ${item.color}`}></div>
              <span className="text-gray-600">{item.era}</span>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
