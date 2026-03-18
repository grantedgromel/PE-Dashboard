import { useQuery } from '@tanstack/react-query'
import { getBySector } from '../../api/client'
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer, Legend } from 'recharts'
import { SECTOR_COLORS, CHART_COLORS } from '../../utils/constants'
import LoadingSpinner from '../common/LoadingSpinner'
import EmptyState from '../common/EmptyState'

export default function SectorBreakdown({ filterParams }) {
  const { data, isLoading } = useQuery({
    queryKey: ['by-sector', filterParams],
    queryFn: () => getBySector(filterParams),
  })

  if (isLoading) return <LoadingSpinner />
  if (!data || data.length === 0) return <EmptyState message="No sector data" />

  return (
    <div className="card">
      <h3 className="text-sm font-semibold text-gray-700 mb-4">Deals by Sector</h3>
      <ResponsiveContainer width="100%" height={260}>
        <PieChart>
          <Pie
            data={data}
            dataKey="count"
            nameKey="sector"
            cx="50%"
            cy="50%"
            innerRadius={50}
            outerRadius={90}
            paddingAngle={2}
            label={({ sector, count }) => `${sector} (${count})`}
            labelLine={{ strokeWidth: 1 }}
          >
            {data.map((entry, index) => (
              <Cell
                key={entry.sector}
                fill={SECTOR_COLORS[entry.sector] || CHART_COLORS[index % CHART_COLORS.length]}
              />
            ))}
          </Pie>
          <Tooltip formatter={(value) => [value, 'Deals']} />
        </PieChart>
      </ResponsiveContainer>
    </div>
  )
}
