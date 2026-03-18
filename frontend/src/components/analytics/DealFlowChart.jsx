import { useQuery } from '@tanstack/react-query'
import { getByMonth } from '../../api/client'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import LoadingSpinner from '../common/LoadingSpinner'
import EmptyState from '../common/EmptyState'

export default function DealFlowChart({ filterParams }) {
  const { data, isLoading } = useQuery({
    queryKey: ['by-month', filterParams],
    queryFn: () => getByMonth(filterParams),
  })

  if (isLoading) return <LoadingSpinner />
  if (!data || data.length === 0) return <EmptyState message="No monthly data" />

  const chartData = data.map(d => ({
    ...d,
    label: d.month.slice(5), // MM from YYYY-MM
  }))

  return (
    <div className="card">
      <h3 className="text-sm font-semibold text-gray-700 mb-4">Deal Flow by Month</h3>
      <ResponsiveContainer width="100%" height={260}>
        <BarChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
          <XAxis dataKey="month" tick={{ fontSize: 11 }} />
          <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
          <Tooltip
            formatter={(value, name) => [value, name === 'count' ? 'Deals' : 'Total Value ($M)']}
            labelFormatter={l => `Month: ${l}`}
          />
          <Bar dataKey="count" fill="#3b82f6" radius={[4, 4, 0, 0]} name="Deals" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}
