import { useFilters } from '../hooks/useFilters'
import SummaryCards from '../components/analytics/SummaryCards'
import DealFlowChart from '../components/analytics/DealFlowChart'
import SectorBreakdown from '../components/analytics/SectorBreakdown'
import DealSizeDistribution from '../components/analytics/DealSizeDistribution'
import MultiplesScatter from '../components/analytics/MultiplesScatter'
import GeographyChart from '../components/analytics/GeographyChart'
import TrendLine from '../components/analytics/TrendLine'

export default function DashboardPage() {
  const { apiParams } = useFilters()

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-bold text-gray-900">LMM PE Deal Dashboard</h1>
        <span className="text-xs text-gray-400">Enterprise Value: $10M - $500M</span>
      </div>

      {/* KPI Summary Cards */}
      <SummaryCards filterParams={apiParams} />

      {/* Row 2: Deal Flow + Sector Breakdown */}
      <div className="grid grid-cols-2 gap-6">
        <DealFlowChart filterParams={apiParams} />
        <SectorBreakdown filterParams={apiParams} />
      </div>

      {/* Row 3: Deal Size Distribution + Multiples Scatter */}
      <div className="grid grid-cols-2 gap-6">
        <DealSizeDistribution filterParams={apiParams} />
        <MultiplesScatter filterParams={apiParams} />
      </div>

      {/* Row 4: Geography + Trend Line */}
      <div className="grid grid-cols-2 gap-6">
        <GeographyChart filterParams={apiParams} />
        <TrendLine filterParams={apiParams} />
      </div>
    </div>
  )
}
