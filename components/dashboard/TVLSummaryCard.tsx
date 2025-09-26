'use client';

import { useState, useEffect } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { formatCurrency, formatNumber } from "@/lib/utils";
import { loadTVLSummary } from "@/lib/data";
import { TVLSummary } from "@/lib/types";

export function TVLSummaryCard() {
  const [data, setData] = useState<TVLSummary | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadData = async () => {
      try {
        const summaryData = await loadTVLSummary();
        setData(summaryData);
      } catch (error) {
        console.error('Error loading TVL summary:', error);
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
          <CardTitle>💰 TVL Overview</CardTitle>
        </CardHeader>
        <CardContent className="h-96 flex items-center justify-center">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
        </CardContent>
      </Card>
    );
  }

  if (!data) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>💰 TVL Overview</CardTitle>
        </CardHeader>
        <CardContent className="h-96 flex items-center justify-center">
          <p className="text-gray-500">No TVL summary data available</p>
        </CardContent>
      </Card>
    );
  }

  const chartData = [
    {
      name: 'Chains TVL',
      value: data.total_chains_tvl,
      color: '#3B82F6'
    },
    {
      name: 'DeFi Protocols TVL',
      value: data.total_defi_protocols_tvl,
      color: '#F59E0B'
    }
  ];

  const defiRatio = data.total_tvl > 0 
    ? (data.total_defi_protocols_tvl / data.total_tvl) * 100 
    : 0;

  const avgTVLPerChain = data.chains_count > 0 
    ? data.total_chains_tvl / data.chains_count 
    : 0;

  const avgTVLPerProtocol = data.defi_protocols_count > 0 
    ? data.total_defi_protocols_tvl / data.defi_protocols_count 
    : 0;

  const CustomTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-white/95 backdrop-blur-sm p-4 rounded-lg shadow-lg border border-gray-200">
          <p className="font-semibold text-gray-900">{label}</p>
          <p className="text-blue-600">
            TVL: {formatCurrency(payload[0].value)}
          </p>
        </div>
      );
    }
    return null;
  };

  return (
    <Card className="overflow-hidden">
      <CardHeader className="bg-gradient-to-r from-yellow-50 to-green-50 dark:from-yellow-950/20 dark:to-green-950/20">
        <CardTitle className="flex items-center gap-2">
          💰 TVL Overview
          <span className="text-sm font-normal text-gray-600">
            Total Value Locked Summary
          </span>
        </CardTitle>
      </CardHeader>
      <CardContent className="p-6">
        <div className="grid grid-cols-2 md:grid-cols-3 gap-4 mb-6">
          <div className="text-center">
            <p className="text-2xl font-bold text-blue-600">
              {formatCurrency(data.total_tvl)}
            </p>
            <p className="text-sm text-gray-500">All Chains</p>
          </div>
          <div className="text-center">
            <p className="text-2xl font-bold text-orange-600">
              {formatCurrency(data.total_defi_protocols_tvl)}
            </p>
            <p className="text-sm text-gray-500">DeFi Only</p>
          </div>
          <div className="text-center">
            <p className="text-2xl font-bold text-green-600">
              {formatNumber(defiRatio.toFixed(1))}%
            </p>
            <p className="text-sm text-gray-500">DeFi Share</p>
          </div>
        </div>

        <div className="h-64 mb-6">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" opacity={0.5} />
              <XAxis 
                dataKey="name"
                tick={{ fontSize: 12 }}
                tickLine={false}
                axisLine={false}
              />
              <YAxis 
                tick={{ fontSize: 12 }}
                tickLine={false}
                axisLine={false}
                tickFormatter={(value) => formatCurrency(value)}
              />
              <Tooltip content={<CustomTooltip />} />
              <Bar 
                dataKey="value" 
                fill="#8884d8"
                radius={[4, 4, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 p-4 bg-gray-50 dark:bg-gray-800 rounded-lg">
          <div className="text-center">
            <p className="text-lg font-semibold text-gray-900 dark:text-gray-100">
              {formatNumber(data.chains_count)}
            </p>
            <p className="text-xs text-gray-500">Chains</p>
          </div>
          <div className="text-center">
            <p className="text-lg font-semibold text-gray-900 dark:text-gray-100">
              {formatNumber(data.defi_protocols_count)}
            </p>
            <p className="text-xs text-gray-500">Protocols</p>
          </div>
          <div className="text-center">
            <p className="text-lg font-semibold text-gray-900 dark:text-gray-100">
              {formatCurrency(avgTVLPerChain)}
            </p>
            <p className="text-xs text-gray-500">Avg/Chain</p>
          </div>
          <div className="text-center">
            <p className="text-lg font-semibold text-gray-900 dark:text-gray-100">
              {formatCurrency(avgTVLPerProtocol)}
            </p>
            <p className="text-xs text-gray-500">Avg/Protocol</p>
          </div>
        </div>

        <div className="mt-4 text-center">
          <p className="text-xs text-gray-500">
            📅 Last Updated: {new Date(data.timestamp).toLocaleDateString()}
          </p>
        </div>
      </CardContent>
    </Card>
  );
}