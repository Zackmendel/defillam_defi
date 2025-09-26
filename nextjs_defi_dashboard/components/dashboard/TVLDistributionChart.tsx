'use client';

import { useState, useEffect } from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip } from 'recharts';
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "@/components/ui/tabs";
import { formatCurrency } from "@/lib/utils";
import { loadTVLShare } from "@/lib/data";
import { TVLEntity } from "@/lib/types";

const COLORS = ['#3B82F6', '#F59E0B', '#10B981', '#EF4444', '#8B5CF6', '#F97316', '#06B6D4', '#84CC16'];

export function TVLDistributionChart() {
  const [data, setData] = useState<TVLEntity[]>([]);
  const [loading, setLoading] = useState(true);
  const topN = 20;
  const minTVL = 1000000;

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
          <TabsList className="grid w-full grid-cols-2">
            <TabsTrigger value="top">Top Entities</TabsTrigger>
            <TabsTrigger value="types">Types</TabsTrigger>
          </TabsList>
          
          <TabsContent value="top" className="mt-6">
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
                      <Tooltip />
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
                      <Tooltip />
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
        </Tabs>
      </CardContent>
    </Card>
  );
}
