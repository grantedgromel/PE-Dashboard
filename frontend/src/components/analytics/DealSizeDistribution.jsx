import { useQuery } from '@tanstack/react-query'
import { getDealSizeDistribution } from '../../api/client'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import LoadingSpinner from '../common/LoadingSpinner'
import EmptyState from '../common/EmptyState'

export default function DealSizeDistribution({ filterParams }) {
  const { data, isLoading } = useQuery({
    queryKey: ['deal-size-dist', filterParams],
    queryFn: () => getDealSizeDistribution(filterParams),
  })

  if (isLoading) return <LoadingSpinner />
  if (!data || data.length === 0) return <EmptyState message="No size distribution data" />

  return (
    <div className="card">
      <h3 className="text-sm font-semibold text-gray-700 mb-4">Deal Size Distribution</h3>
      <ResponsiveContainer width="100%" height={260}>
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
          <XAxis dataKey="bucket" tick={{ fontSize: 10 }} />
          <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
          <Tooltip formatter={(value) => [value, 'Deals']} />
          <Bar dataKey="count" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}
