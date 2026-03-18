import { useQuery } from '@tanstack/react-query'
import { getByGeography } from '../../api/client'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import LoadingSpinner from '../common/LoadingSpinner'
import EmptyState from '../common/EmptyState'

export default function GeographyChart({ filterParams }) {
  const { data, isLoading } = useQuery({
    queryKey: ['by-geography', filterParams],
    queryFn: () => getByGeography(filterParams),
  })

  if (isLoading) return <LoadingSpinner />
  if (!data || data.length === 0) return <EmptyState message="No geography data" />

  // Take top 10 geographies
  const chartData = data
    .filter(d => d.geography !== 'Not Specified')
    .slice(0, 10)

  return (
    <div className="card">
      <h3 className="text-sm font-semibold text-gray-700 mb-4">Deals by Geography (Top 10)</h3>
      <ResponsiveContainer width="100%" height={260}>
        <BarChart data={chartData} layout="vertical" margin={{ left: 20 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
          <XAxis type="number" allowDecimals={false} tick={{ fontSize: 11 }} />
          <YAxis dataKey="geography" type="category" width={100} tick={{ fontSize: 10 }} />
          <Tooltip formatter={(value) => [value, 'Deals']} />
          <Bar dataKey="count" fill="#10b981" radius={[0, 4, 4, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}
