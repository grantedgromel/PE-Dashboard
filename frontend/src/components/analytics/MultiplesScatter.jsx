import { useQuery } from '@tanstack/react-query'
import { getMultiples } from '../../api/client'
import { ScatterChart, Scatter, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ZAxis } from 'recharts'
import { SECTOR_COLORS, CHART_COLORS } from '../../utils/constants'
import LoadingSpinner from '../common/LoadingSpinner'
import EmptyState from '../common/EmptyState'

export default function MultiplesScatter({ filterParams }) {
  const { data, isLoading } = useQuery({
    queryKey: ['multiples', filterParams],
    queryFn: () => getMultiples(filterParams),
  })

  if (isLoading) return <LoadingSpinner />
  if (!data || data.length === 0) return <EmptyState message="No multiples data" />

  // Group by sector for color coding
  const sectors = [...new Set(data.map(d => d.sector))]

  const CustomTooltip = ({ active, payload }) => {
    if (!active || !payload?.[0]) return null
    const d = payload[0].payload
    return (
      <div className="bg-white border rounded shadow-lg p-3 text-xs">
        <p className="font-semibold">{d.target || 'Unknown'}</p>
        <p>EV/EBITDA: {d.ev_ebitda ? `${d.ev_ebitda}x` : 'N/A'}</p>
        <p>Deal Value: {d.deal_value ? `$${d.deal_value}M` : 'N/A'}</p>
        <p>Sector: {d.sector}</p>
      </div>
    )
  }

  return (
    <div className="card">
      <h3 className="text-sm font-semibold text-gray-700 mb-4">Valuation Multiples (EV/EBITDA vs Deal Size)</h3>
      <ResponsiveContainer width="100%" height={260}>
        <ScatterChart margin={{ top: 10, right: 10, bottom: 10, left: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
          <XAxis
            dataKey="deal_value"
            name="Deal Value ($M)"
            tick={{ fontSize: 11 }}
            label={{ value: 'Deal Value ($M)', position: 'bottom', fontSize: 10, offset: -5 }}
          />
          <YAxis
            dataKey="ev_ebitda"
            name="EV/EBITDA"
            tick={{ fontSize: 11 }}
            label={{ value: 'EV/EBITDA', angle: -90, position: 'insideLeft', fontSize: 10 }}
          />
          <Tooltip content={<CustomTooltip />} />
          {sectors.map((sector, i) => (
            <Scatter
              key={sector}
              name={sector}
              data={data.filter(d => d.sector === sector && d.ev_ebitda && d.deal_value)}
              fill={SECTOR_COLORS[sector] || CHART_COLORS[i % CHART_COLORS.length]}
            />
          ))}
        </ScatterChart>
      </ResponsiveContainer>
      <div className="flex flex-wrap gap-3 mt-2 px-2">
        {sectors.map((s, i) => (
          <div key={s} className="flex items-center gap-1 text-xs text-gray-600">
            <div
              className="w-2.5 h-2.5 rounded-full"
              style={{ backgroundColor: SECTOR_COLORS[s] || CHART_COLORS[i % CHART_COLORS.length] }}
            />
            {s}
          </div>
        ))}
      </div>
    </div>
  )
}
