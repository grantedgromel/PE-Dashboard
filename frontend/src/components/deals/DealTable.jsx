import { useState } from 'react'
import { formatCurrency, formatMultiple, formatDate } from '../../utils/formatters'
import DealDetail from './DealDetail'

export default function DealTable({ deals, sortBy, sortDir, onSort }) {
  const [selectedDeal, setSelectedDeal] = useState(null)

  const columns = [
    { key: 'deal_date', label: 'Date', width: 'w-24' },
    { key: 'target', label: 'Target', width: 'w-48' },
    { key: 'buyer', label: 'Buyer', width: 'w-48' },
    { key: 'sector', label: 'Sector', width: 'w-36' },
    { key: 'deal_value', label: 'Deal Value', width: 'w-28', align: 'right' },
    { key: 'ev_ebitda', label: 'EV/EBITDA', width: 'w-24', align: 'right' },
    { key: 'geography', label: 'Geography', width: 'w-32' },
  ]

  const handleSort = (key) => {
    if (sortBy === key) {
      onSort(key, sortDir === 'asc' ? 'desc' : 'asc')
    } else {
      onSort(key, 'desc')
    }
  }

  const SortIcon = ({ column }) => {
    if (sortBy !== column) return <span className="text-gray-300 ml-1">&#8597;</span>
    return <span className="text-blue-600 ml-1">{sortDir === 'asc' ? '&#9650;' : '&#9660;'}</span>
  }

  return (
    <>
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-gray-200 bg-gray-50">
              {columns.map(col => (
                <th
                  key={col.key}
                  onClick={() => handleSort(col.key)}
                  className={`px-4 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wider cursor-pointer hover:text-gray-700 ${col.width} ${col.align === 'right' ? 'text-right' : 'text-left'}`}
                >
                  {col.label}
                  <SortIcon column={col.key} />
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {deals.map(deal => (
              <tr
                key={deal.id}
                onClick={() => setSelectedDeal(deal)}
                className="hover:bg-blue-50 cursor-pointer transition-colors"
              >
                <td className="px-4 py-3 text-gray-500">{formatDate(deal.deal_date)}</td>
                <td className="px-4 py-3 font-medium text-gray-900">{deal.target || '—'}</td>
                <td className="px-4 py-3 text-gray-700">{deal.buyer || '—'}</td>
                <td className="px-4 py-3">
                  <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-blue-50 text-blue-700">
                    {deal.sector}
                  </span>
                </td>
                <td className="px-4 py-3 text-right font-medium text-gray-900">
                  {formatCurrency(deal.deal_value)}
                </td>
                <td className="px-4 py-3 text-right text-gray-600">
                  {formatMultiple(deal.ev_ebitda)}
                </td>
                <td className="px-4 py-3 text-gray-600">{deal.geography}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {selectedDeal && (
        <DealDetail deal={selectedDeal} onClose={() => setSelectedDeal(null)} />
      )}
    </>
  )
}
