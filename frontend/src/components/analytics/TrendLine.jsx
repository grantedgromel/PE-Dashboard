import { useQuery } from '@tanstack/react-query'
import { getMultiplesTrend } from '../../api/client'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts'
import LoadingSpinner from '../common/LoadingSpinner'
import EmptyState from '../common/EmptyState'

export default function TrendLine({ filterParams }) {
  const { data, isLoading } = useQuery({
    queryKey: ['multiples-trend', filterParams],
    queryFn: () => getMultiplesTrend(filterParams),
  })

  if (isLoading) return <LoadingSpinner />
  if (!data || data.length === 0) return <EmptyState message="No trend data" />

  return (
    <div className="card">
      <h3 className="text-sm font-semibold text-gray-700 mb-4">Multiples Trend Over Time</h3>
      <ResponsiveContainer width="100%" height={260}>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
          <XAxis dataKey="month" tick={{ fontSize: 11 }} />
          <YAxis tick={{ fontSize: 11 }} />
          <Tooltip
            formatter={(value, name) => {
              const label = name === 'avg_ev_ebitda' ? 'Avg EV/EBITDA' : 'Avg EV/Revenue'
              return [value ? `${value}x` : 'N/A', label]
            }}
          />
          <Legend
            formatter={(value) => value === 'avg_ev_ebitda' ? 'EV/EBITDA' : 'EV/Revenue'}
            wrapperStyle={{ fontSize: 11 }}
          />
          <Line
            type="monotone"
            dataKey="avg_ev_ebitda"
            stroke="#3b82f6"
            strokeWidth={2}
            dot={{ r: 4 }}
            connectNulls
          />
          <Line
            type="monotone"
            dataKey="avg_ev_revenue"
            stroke="#8b5cf6"
            strokeWidth={2}
            dot={{ r: 4 }}
            connectNulls
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}
