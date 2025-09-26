'use client';

import { useState, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Bar, ComposedChart } from 'recharts';
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "@/components/ui/tabs";
import { formatNumber } from "@/lib/utils";
import { loadMonthlyAdoption } from "@/lib/data";
import { MonthlyAdoption } from "@/lib/types";

interface ChartDataPoint extends MonthlyAdoption {
  dateFormatted: string;
  ma_3?: number;
  ma_6?: number;
}

export function AdoptionChart() {
  const [data, setData] = useState<ChartDataPoint[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState("cumulative");

  // Debug logging
  useEffect(() => {
    if (data.length > 0) {
      console.log('AdoptionChart: Component rendered with data, length:', data.length);
      console.log('AdoptionChart: Active tab:', activeTab);
    }
  }, [data, activeTab]);

  useEffect(() => {
    const loadData = async () => {
      try {
        console.log('AdoptionChart: Starting to load data...');
        const adoptionData = await loadMonthlyAdoption();
        console.log('AdoptionChart: Raw adoption data:', adoptionData);
        
        if (!adoptionData || adoptionData.length === 0) {
          console.warn('AdoptionChart: No adoption data received');
          setLoading(false);
          return;
        }
        
        const chartData = adoptionData.map((item, index) => {
          const date = new Date(item.date);
          
          // Calculate moving averages
          const ma_3 = index >= 2 
            ? adoptionData.slice(Math.max(0, index - 2), index + 1)
                .reduce((sum, d) => sum + d.total_count, 0) / Math.min(3, index + 1)
            : undefined;
          
          const ma_6 = index >= 5 
            ? adoptionData.slice(Math.max(0, index - 5), index + 1)
                .reduce((sum, d) => sum + d.total_count, 0) / Math.min(6, index + 1)
            : undefined;

          return {
            ...item,
            dateFormatted: date.toLocaleDateString('en-US', { 
              year: 'numeric', 
              month: 'short' 
            }),
            ma_3,
            ma_6
          };
        });
        
        console.log('AdoptionChart: Processed chart data:', chartData);
        console.log('AdoptionChart: Sample data point:', chartData[0]);
        setData(chartData);
      } catch (error) {
        console.error('Error loading adoption data:', error);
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
          <CardTitle>📈 DeFi Adoption</CardTitle>
        </CardHeader>
        <CardContent className="h-96 flex items-center justify-center">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
        </CardContent>
      </Card>
    );
  }

  if (!data || data.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>📈 DeFi Adoption</CardTitle>
        </CardHeader>
        <CardContent className="h-96 flex items-center justify-center">
          <div className="text-center">
            <p className="text-gray-500">No adoption data available</p>
            <p className="text-sm text-gray-400 mt-2">Check console for errors</p>
          </div>
        </CardContent>
      </Card>
    );
  }

  const CustomTooltip = ({ active, payload, label }: { active?: boolean; payload?: Array<{ color: string; name: string; value: number }>; label?: string }) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-white/95 backdrop-blur-sm p-4 rounded-lg shadow-lg border border-gray-200">
          <p className="font-semibold text-gray-900">{label}</p>
          {payload.map((entry: { color: string; name: string; value: number }, index: number) => (
            <p key={index} style={{ color: entry.color }}>
              {entry.name}: {formatNumber(entry.value)}
            </p>
          ))}
        </div>
      );
    }
    return null;
  };

  const latestData = data[data.length - 1];
  const growthRate = data.length > 1 
    ? ((latestData?.cumulative_total - data[data.length - 2]?.cumulative_total) / 
       data[data.length - 2]?.cumulative_total * 100) || 0
    : 0;


  return (
    <Card className="overflow-hidden">
      <CardHeader className="bg-gradient-to-r from-green-50 to-blue-50 dark:from-green-950/20 dark:to-blue-950/20">
        <CardTitle className="flex items-center gap-2">
          📈 DeFi Adoption
          <span className="text-sm font-normal text-gray-600">
            Growth Trends Over Time
          </span>
        </CardTitle>
      </CardHeader>
      <CardContent className="p-6">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
          <div className="text-center">
            <p className="text-2xl font-bold text-blue-600">
              {formatNumber(latestData?.cumulative_total || 0)}
            </p>
            <p className="text-sm text-gray-500">Total Entities</p>
          </div>
          <div className="text-center">
            <p className="text-2xl font-bold text-green-600">
              {formatNumber(latestData?.cumulative_chains || 0)}
            </p>
            <p className="text-sm text-gray-500">Chains</p>
          </div>
          <div className="text-center">
            <p className="text-2xl font-bold text-purple-600">
              {formatNumber(latestData?.cumulative_protocols || 0)}
            </p>
            <p className="text-sm text-gray-500">Protocols</p>
          </div>
          <div className="text-center">
            <p className={`text-2xl font-bold ${growthRate >= 0 ? 'text-green-600' : 'text-red-600'}`}>
              {growthRate >= 0 ? '+' : ''}{growthRate.toFixed(1)}%
            </p>
            <p className="text-sm text-gray-500">Monthly Growth</p>
          </div>
        </div>

        <Tabs value={activeTab} onValueChange={(value) => {
          console.log('AdoptionChart: Tab changed to:', value);
          setActiveTab(value);
        }} className="w-full">
          <TabsList className="grid w-full grid-cols-3">
            <TabsTrigger value="cumulative">Cumulative</TabsTrigger>
            <TabsTrigger value="monthly">Monthly</TabsTrigger>
            <TabsTrigger value="trends">Trends</TabsTrigger>
          </TabsList>
          
          <TabsContent value="cumulative" className="mt-6">
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={data}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" opacity={0.5} />
                  <XAxis 
                    dataKey="dateFormatted"
                    tick={{ fontSize: 12 }}
                    tickLine={false}
                    axisLine={false}
                  />
                  <YAxis 
                    tick={{ fontSize: 12 }}
                    tickLine={false}
                    axisLine={false}
                  />
                  <Tooltip content={<CustomTooltip />} />
                  <Line
                    type="monotone"
                    dataKey="cumulative_chains"
                    stroke="#3B82F6"
                    strokeWidth={3}
                    name="Cumulative Chains"
                    dot={false}
                  />
                  <Line
                    type="monotone"
                    dataKey="cumulative_protocols"
                    stroke="#F59E0B"
                    strokeWidth={3}
                    name="Cumulative Protocols"
                    dot={false}
                  />
                  <Line
                    type="monotone"
                    dataKey="cumulative_total"
                    stroke="#10B981"
                    strokeWidth={3}
                    name="Total"
                    dot={false}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </TabsContent>
          
          <TabsContent value="monthly" className="mt-6">
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <ComposedChart data={data}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" opacity={0.5} />
                  <XAxis 
                    dataKey="dateFormatted"
                    tick={{ fontSize: 12 }}
                    tickLine={false}
                    axisLine={false}
                  />
                  <YAxis 
                    tick={{ fontSize: 12 }}
                    tickLine={false}
                    axisLine={false}
                  />
                  <Tooltip content={<CustomTooltip />} />
                  <Bar 
                    dataKey="chain_count" 
                    fill="#3B82F6" 
                    opacity={0.7}
                    name="New Chains"
                  />
                  <Bar 
                    dataKey="protocol_count" 
                    fill="#F59E0B" 
                    opacity={0.7}
                    name="New Protocols"
                  />
                  <Line
                    type="monotone"
                    dataKey="total_count"
                    stroke="#10B981"
                    strokeWidth={3}
                    name="Total New"
                    dot={false}
                  />
                </ComposedChart>
              </ResponsiveContainer>
            </div>
          </TabsContent>
          
          <TabsContent value="trends" className="mt-6">
            {data.length > 12 ? (
              <div className="h-80">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={data}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" opacity={0.5} />
                    <XAxis 
                      dataKey="dateFormatted"
                      tick={{ fontSize: 12 }}
                      tickLine={false}
                      axisLine={false}
                    />
                    <YAxis 
                      tick={{ fontSize: 12 }}
                      tickLine={false}
                      axisLine={false}
                    />
                    <Tooltip content={<CustomTooltip />} />
                    <Line
                      type="monotone"
                      dataKey="total_count"
                      stroke="#93C5FD"
                      strokeWidth={1}
                      name="Monthly New"
                      opacity={0.6}
                      dot={false}
                    />
                    <Line
                      type="monotone"
                      dataKey="ma_3"
                      stroke="#3B82F6"
                      strokeWidth={2}
                      name="3-Month Average"
                      dot={false}
                    />
                    <Line
                      type="monotone"
                      dataKey="ma_6"
                      stroke="#1E40AF"
                      strokeWidth={3}
                      name="6-Month Average"
                      dot={false}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            ) : (
              <div className="h-80 flex items-center justify-center text-gray-500">
                <p>📊 Need 12+ months for trend analysis</p>
              </div>
            )}
          </TabsContent>
        </Tabs>
      </CardContent>
    </Card>
  );
}
