import { useQuery } from '@tanstack/react-query'
import { getSummary } from '../../api/client'
import { formatCurrency, formatMultiple } from '../../utils/formatters'

export default function SummaryCards({ filterParams }) {
  const { data, isLoading } = useQuery({
    queryKey: ['summary', filterParams],
    queryFn: () => getSummary(filterParams),
  })

  const cards = [
    {
      label: 'Total Deals',
      value: data?.total_deals ?? '—',
      sub: 'tracked in pipeline',
      color: 'bg-blue-50 text-blue-700',
    },
    {
      label: 'Total Deal Value',
      value: data?.total_value ? formatCurrency(data.total_value) : '—',
      sub: 'aggregate enterprise value',
      color: 'bg-green-50 text-green-700',
    },
    {
      label: 'Avg Enterprise Value',
      value: data?.avg_value ? formatCurrency(data.avg_value) : '—',
      sub: 'per deal',
      color: 'bg-purple-50 text-purple-700',
    },
    {
      label: 'Median EV/EBITDA',
      value: data?.median_ev_ebitda ? formatMultiple(data.median_ev_ebitda) : '—',
      sub: 'deal multiple',
      color: 'bg-amber-50 text-amber-700',
    },
  ]

  return (
    <div className="grid grid-cols-4 gap-4">
      {cards.map(card => (
        <div key={card.label} className="card">
          <div className={`inline-flex px-2 py-0.5 rounded text-xs font-medium mb-2 ${card.color}`}>
            {card.label}
          </div>
          <div className="text-2xl font-bold text-gray-900">
            {isLoading ? '...' : card.value}
          </div>
          <div className="text-xs text-gray-400 mt-1">{card.sub}</div>
        </div>
      ))}
    </div>
  )
}
