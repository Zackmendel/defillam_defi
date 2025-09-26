'use client';

import { useState, useEffect } from 'react';
import { MetricsCard } from '@/components/dashboard/MetricsCard';
import { NavigationTabs } from '@/components/dashboard/NavigationTabs';
import { HistoricalTVLChart } from '@/components/dashboard/HistoricalTVLChart';
import { AdoptionChart } from '@/components/dashboard/AdoptionChart';
import { TVLDistributionChart } from '@/components/dashboard/TVLDistributionChart';
import { TVLSummaryCard } from '@/components/dashboard/TVLSummaryCard';
import { loadTVLSummary, loadMonthlyAdoption } from '@/lib/data';
import { formatCurrency, formatNumber, calculateGrowthRate } from '@/lib/utils';
import { TVLSummary, MonthlyAdoption } from '@/lib/types';

const tabs = [
  {
    id: 'historical',
    label: 'DeFi Eras',
    icon: '🏛️',
    description: 'Historical evolution'
  },
  {
    id: 'adoption',
    label: 'Adoption',
    icon: '📈',
    description: 'Growth trends'
  },
  {
    id: 'distribution',
    label: 'Distribution',
    icon: '🏆',
    description: 'Market share'
  },
  {
    id: 'summary',
    label: 'TVL Summary',
    icon: '💰',
    description: 'Overview metrics'
  },
  {
    id: 'all',
    label: 'Show All',
    icon: '📋',
    description: 'Complete view'
  }
];

export default function Dashboard() {
  const [activeTab, setActiveTab] = useState('historical');
  const [summary, setSummary] = useState<TVLSummary | null>(null);
  const [adoption, setAdoption] = useState<MonthlyAdoption[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadData = async () => {
      try {
        const [summaryData, adoptionData] = await Promise.all([
          loadTVLSummary(),
          loadMonthlyAdoption()
        ]);
        
        setSummary(summaryData);
        setAdoption(adoptionData);
      } catch (error) {
        console.error('Error loading dashboard data:', error);
      } finally {
        setLoading(false);
      }
    };

    loadData();
  }, []);

  const getGrowthRate = () => {
    if (adoption.length < 2) return 0;
    const latest = adoption[adoption.length - 1];
    const previous = adoption[adoption.length - 2];
    return calculateGrowthRate(latest.cumulative_total, previous.cumulative_total);
  };

  const renderContent = () => {
    switch (activeTab) {
      case 'historical':
        return <HistoricalTVLChart />;
      case 'adoption':
        return <AdoptionChart />;
      case 'distribution':
        return <TVLDistributionChart />;
      case 'summary':
        return <TVLSummaryCard />;
      case 'all':
        return (
          <div className="space-y-8">
            <HistoricalTVLChart />
            <AdoptionChart />
            <TVLDistributionChart />
            <TVLSummaryCard />
          </div>
        );
      default:
        return <HistoricalTVLChart />;
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-50 dark:from-slate-900 dark:via-slate-800 dark:to-slate-900">
      {/* Background Pattern */}
      <div className="absolute inset-0 bg-gray-50/20 dark:bg-gray-900/20"></div>
      
      <div className="relative z-10">
        {/* Header */}
        <header className="bg-white/80 backdrop-blur-sm border-b border-gray-200/50 sticky top-0 z-50">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
            <div className="text-center">
              <h1 className="text-4xl md:text-5xl font-bold bg-gradient-to-r from-blue-600 via-purple-600 to-indigo-600 bg-clip-text text-transparent">
                🚀 DeFi Analytics
              </h1>
              <p className="mt-2 text-lg text-gray-600 dark:text-gray-300">
                Real-time insights into the decentralized finance ecosystem
              </p>
            </div>
          </div>
        </header>

        {/* Main Content */}
        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {/* Key Metrics */}
          <section className="mb-8">
            <h2 className="text-2xl font-bold text-gray-900 dark:text-gray-100 mb-6 text-center">
              📊 Key Metrics
            </h2>
            
            {loading ? (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                {[...Array(4)].map((_, i) => (
                  <div key={i} className="h-32 bg-white/50 backdrop-blur-sm rounded-xl animate-pulse"></div>
                ))}
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                <MetricsCard
                  title="Total TVL"
                  value={summary?.total_tvl || 0}
                  icon="💰"
                  description="All chains combined"
                />
                <MetricsCard
                  title="Chains"
                  value={formatNumber(summary?.chains_count || 0)}
                  icon="⛓️"
                  description="Active blockchain networks"
                />
                <MetricsCard
                  title="Protocols"
                  value={formatNumber(summary?.defi_protocols_count || 0)}
                  icon="🔥"
                  description="DeFi protocols tracked"
                />
                <MetricsCard
                  title="Growth Rate"
                  value={`${getGrowthRate().toFixed(1)}%`}
                  icon="📈"
                  description="Monthly ecosystem growth"
                  change={getGrowthRate()}
                  changeType="percentage"
                />
              </div>
            )}
          </section>

          {/* Navigation */}
          <section className="mb-8">
            <h2 className="text-2xl font-bold text-gray-900 dark:text-gray-100 mb-6 text-center">
              🎯 Explore Analytics
            </h2>
            <NavigationTabs
              activeTab={activeTab}
              onTabChange={setActiveTab}
              tabs={tabs}
            />
          </section>

          {/* Charts Section */}
          <section className="space-y-8">
            {renderContent()}
          </section>
        </main>

        {/* Footer */}
        <footer className="bg-white/80 backdrop-blur-sm border-t border-gray-200/50 mt-16">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
            <div className="text-center">
              <p className="text-gray-600 dark:text-gray-400">
                Powered by{' '}
                <a 
                  href="https://defillama.com" 
                  target="_blank" 
                  rel="noopener noreferrer"
                  className="text-blue-600 hover:text-blue-800 font-medium"
                >
                  DefiLlama API
                </a>
                {' • '}
                Built with ❤️ using Next.js & Tailwind CSS
              </p>
              <div className="mt-2 text-sm text-gray-500">
                {summary && (
                  <span>Last updated: {new Date(summary.timestamp).toLocaleString()}</span>
                )}
              </div>
            </div>
          </div>
        </footer>
      </div>
    </div>
  );
}