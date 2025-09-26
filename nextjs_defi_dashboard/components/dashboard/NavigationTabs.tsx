'use client';

import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

interface TabOption {
  id: string;
  label: string;
  icon: string;
  description: string;
}

interface NavigationTabsProps {
  activeTab: string;
  onTabChange: (tabId: string) => void;
  tabs: TabOption[];
}

export function NavigationTabs({ activeTab, onTabChange, tabs }: NavigationTabsProps) {
  return (
    <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-3">
      {tabs.map((tab) => (
        <Button
          key={tab.id}
          onClick={() => onTabChange(tab.id)}
          variant={activeTab === tab.id ? "default" : "outline"}
          size="lg"
          className={cn(
            "h-auto p-4 flex flex-col items-center gap-2 transition-all duration-300",
            activeTab === tab.id
              ? "bg-gradient-to-br from-blue-600 to-purple-600 text-white shadow-lg scale-105 border-0"
              : "hover:scale-105 hover:shadow-md bg-white/80 backdrop-blur-sm border-gray-200/50"
          )}
        >
          <span className="text-2xl">{tab.icon}</span>
          <div className="text-center">
            <div className="font-semibold text-sm">{tab.label}</div>
            <div className="text-xs opacity-75 mt-1">{tab.description}</div>
          </div>
          {activeTab === tab.id && (
            <div className="absolute top-2 right-2 w-2 h-2 bg-white rounded-full opacity-75" />
          )}
        </Button>
      ))}
    </div>
  );
}
