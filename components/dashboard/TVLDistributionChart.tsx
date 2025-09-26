'use client';

import { useState, useEffect } from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Treemap } from 'recharts';
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "@/components/ui/tabs";
import { Button } from "@/components/ui/button";
import { formatCurrency, formatPercentage } from "@/lib/utils";
import { loadTVLShare } from "@/lib/data";
import { TVLEntity } from "@/lib/types";

const COLORS = ['#3B82F6', '#F59E0B', '#10B981', '#EF4444', '#8B5CF6', '#F97316', '#06B6D4', '#84CC16'];

export function TVLDistributionChart() {
  const [data, setData] = useState<TVLEntity[]>([]);
  const [loading, setLoading] = useState(true);
  const [topN, setTopN] = useState(20);
  const [minTVL, setMinTVL] = useState(1000000);

  useEffect(() => {
    const loadData = async () => {
      try {
        const tvlData = await loadTVLShare();
        setData(tvlData);
      } catch (error) {
        console.error('Error loading TVL distribution data:', error);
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
          <CardTitle>🏆 TVL Distribution</CardTitle>
        </CardHeader>
        <CardContent className="h-96 flex items-center justify-center">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
        </CardContent>
      </Card>
    );
  }

  const chainsData = data
    .filter(item => item.type === 'Chain' && item.tvl >= minTVL)
    .slice(0, topN);

  const protocolsData = data
    .filter(item => item.type === 'Protocol' && item.tvl >= minTVL)
    .slice(0, topN);

  const typeDistribution = [
    {
      name: 'Chains',
      value: data.filter(item => item.type === 'Chain').reduce((sum, item) => sum + item.tvl, 0),
      count: data.filter(item => item.type === 'Chain').length
    },
    {
      name: 'Protocols',
      value: data.filter(item => item.type === 'Protocol').reduce((sum, item) => sum + item.tvl, 0),
      count: data.filter(item => item.type === 'Protocol').length
    }
  ];

  const categoryData = Object.entries(
    data.reduce((acc, item) => {
      if (!acc[item.category]) {
        acc[item.category] = { tvl: 0, count: 0 };
      }
      acc[item.category].tvl += item.tvl;
      acc[item.category].count += 1;
      return acc;
    }, {} as Record<string, { tvl: number; count: number }>)
  ).map(([category, stats]) => ({
    category,
    tvl: stats.tvl,
    count: stats.count,
    avgTvl: stats.tvl / stats.count
  })).sort((a, b) => b.tvl - a.tvl);

  // Concentration analysis
  const sortedData = [...data].sort((a, b) => b.tvl - a.tvl);
  const totalTVL = sortedData.reduce((sum, item) => sum + item.tvl, 0);
  let cumulativePercentage = 0;
  const concentrationData = sortedData.map((item, index) => {
    cumulativePercentage += (item.tvl / totalTVL) * 100;
    return {
      rank: index + 1,
      name: item.name,
      tvl: item.tvl,
      cumulativePercentage
    };
  });

  const top10Share = concentrationData.slice(0, 10).reduce((sum, item) => sum + (item.tvl / totalTVL) * 100, 0);
  const top20Share = concentrationData.slice(0, 20).reduce((sum, item) => sum + (item.tvl / totalTVL) * 100, 0);

  const CustomTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      const data = payload[0];
      return (
        <div className="bg-white/95 backdrop-blur-sm p-4 rounded-lg shadow-lg border border-gray-200">
          <p className="font-semibold text-gray-900">{data.payload.name || label}</p>
          <p className="text-blue-600">
            TVL: {formatCurrency(data.value)}
          </p>
          {data.payload.tvl_percentage && (
            <p className="text-gray-600">
              Share: {formatPercentage(data.payload.tvl_percentage)}
            </p>
          )}
        </div>
      );
    }
    return null;
  };

  return (
    <Card className="overflow-hidden">
      <CardHeader className="bg-gradient-to-r from-purple-50 to-pink-50 dark:from-purple-950/20 dark:to-pink-950/20">
        <CardTitle className="flex items-center gap-2">
          🏆 TVL Distribution
          <span className="text-sm font-normal text-gray-600">
            Market Share Analysis
          </span>
        </CardTitle>
      </CardHeader>
      <CardContent className="p-6">
        <Tabs defaultValue="top" className="w-full">
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="top">Top Entities</TabsTrigger>
            <TabsTrigger value="types">Types</TabsTrigger>
            <TabsTrigger value="categories">Categories</TabsTrigger>
            <TabsTrigger value="concentration">Concentration</TabsTrigger>
          </TabsList>
          
          <TabsContent value="top" className="mt-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
              <div className="flex gap-2">
                <select 
                  value={topN} 
                  onChange={(e) => setTopN(Number(e.target.value))}
                  className="px-3 py-2 border border-gray-300 rounded-md text-sm"
                >
                  <option value={10}>Top 10</option>
                  <option value={20}>Top 20</option>
                  <option value={50}>Top 50</option>
                </select>
                <input
                  type="number"
                  placeholder="Min TVL (USD)"
                  value={minTVL}
                  onChange={(e) => setMinTVL(Number(e.target.value))}
                  className="px-3 py-2 border border-gray-300 rounded-md text-sm flex-1"
                />
              </div>
            </div>

            <div className="space-y-8">
              <div>
                <h3 className="text-lg font-semibold mb-4 text-blue-600">🔗 Top Chains by TVL</h3>
                <div className="h-80">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={chainsData} layout="horizontal">
                      <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" opacity={0.5} />
                      <XAxis 
                        type="number"
                        tick={{ fontSize: 12 }}
                        tickFormatter={(value) => formatCurrency(value)}
                      />
                      <YAxis 
                        type="category"
                        dataKey="name"
                        tick={{ fontSize: 12 }}
                        width={100}
                      />
                      <Tooltip content={<CustomTooltip />} />
                      <Bar dataKey="tvl" fill="#3B82F6" />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              <div>
                <h3 className="text-lg font-semibold mb-4 text-orange-600">🔥 Top Protocols by TVL</h3>
                <div className="h-80">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={protocolsData} layout="horizontal">
                      <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" opacity={0.5} />
                      <XAxis 
                        type="number"
                        tick={{ fontSize: 12 }}
                        tickFormatter={(value) => formatCurrency(value)}
                      />
                      <YAxis 
                        type="category"
                        dataKey="name"
                        tick={{ fontSize: 12 }}
                        width={100}
                      />
                      <Tooltip content={<CustomTooltip />} />
                      <Bar dataKey="tvl" fill="#F59E0B" />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>
          </TabsContent>
          
          <TabsContent value="types" className="mt-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <h3 className="text-lg font-semibold mb-4">TVL Distribution</h3>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={typeDistribution}
                        cx="50%"
                        cy="50%"
                        outerRadius={80}
                        fill="#8884d8"
                        dataKey="value"
                        label={(entry) => `${entry.name}: ${formatCurrency(entry.value)}`}
                      >
                        {typeDistribution.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip formatter={(value) => formatCurrency(Number(value))} />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              </div>
              <div>
                <h3 className="text-lg font-semibold mb-4">Entity Count</h3>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={typeDistribution}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" opacity={0.5} />
                      <XAxis dataKey="name" />
                      <YAxis />
                      <Tooltip />
                      <Bar dataKey="count" fill="#8B5CF6" />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>
          </TabsContent>
          
          <TabsContent value="categories" className="mt-6">
            <div className="h-96">
              <ResponsiveContainer width="100%" height="100%">
                <Treemap
                  data={categoryData}
                  dataKey="tvl"
                  aspectRatio={4/3}
                  stroke="#fff"
                  fill="#8884d8"
                  content={(props) => {
                    const { x, y, width, height, payload } = props;
                    if (width < 50 || height < 30) return null;
                    
                    return (
                      <g>
                        <rect
                          x={x}
                          y={y}
                          width={width}
                          height={height}
                          style={{
                            fill: COLORS[Math.floor(Math.random() * COLORS.length)],
                            stroke: '#fff',
                            strokeWidth: 2,
                          }}
                        />
                        <text
                          x={x + width / 2}
                          y={y + height / 2 - 10}
                          textAnchor="middle"
                          fill="#fff"
                          fontSize="12"
                          fontWeight="bold"
                        >
                          {payload.category}
                        </text>
                        <text
                          x={x + width / 2}
                          y={y + height / 2 + 10}
                          textAnchor="middle"
                          fill="#fff"
                          fontSize="10"
                        >
                          {formatCurrency(payload.tvl)}
                        </text>
                      </g>
                    );
                  }}
                />
              </ResponsiveContainer>
            </div>
          </TabsContent>
          
          <TabsContent value="concentration" className="mt-6">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
              <div className="text-center">
                <p className="text-2xl font-bold text-blue-600">
                  {formatPercentage(top10Share)}
                </p>
                <p className="text-sm text-gray-500">Top 10 Share</p>
              </div>
              <div className="text-center">
                <p className="text-2xl font-bold text-green-600">
                  {formatPercentage(top20Share)}
                </p>
                <p className="text-sm text-gray-500">Top 20 Share</p>
              </div>
              <div className="text-center">
                <p className="text-2xl font-bold text-purple-600">
                  {concentrationData.findIndex(d => d.cumulativePercentage >= 50) + 1}
                </p>
                <p className="text-sm text-gray-500">Entities for 50%</p>
              </div>
              <div className="text-center">
                <p className="text-2xl font-bold text-orange-600">
                  {concentrationData.findIndex(d => d.cumulativePercentage >= 80) + 1}
                </p>
                <p className="text-sm text-gray-500">Entities for 80%</p>
              </div>
            </div>
            
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={concentrationData.slice(0, 50)}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" opacity={0.5} />
                  <XAxis 
                    dataKey="rank"
                    tick={{ fontSize: 12 }}
                  />
                  <YAxis 
                    tick={{ fontSize: 12 }}
                    tickFormatter={(value) => `${value}%`}
                  />
                  <Tooltip 
                    formatter={(value, name) => [`${Number(value).toFixed(1)}%`, 'Cumulative %']}
                    labelFormatter={(value) => `Rank: ${value}`}
                  />
                  <Bar dataKey="cumulativePercentage" fill="#3B82F6" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </TabsContent>
        </Tabs>
      </CardContent>
    </Card>
  );
}