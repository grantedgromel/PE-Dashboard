import { formatCurrency, formatMultiple, formatDate } from '../../utils/formatters'

export default function DealDetail({ deal, onClose }) {
  if (!deal) return null

  const fields = [
    { label: 'Target', value: deal.target },
    { label: 'Buyer', value: deal.buyer },
    { label: 'Seller', value: deal.seller },
    { label: 'Deal Value', value: formatCurrency(deal.deal_value) },
    { label: 'EV/EBITDA', value: formatMultiple(deal.ev_ebitda) },
    { label: 'EV/Revenue', value: formatMultiple(deal.ev_revenue) },
    { label: 'Sector', value: deal.sector },
    { label: 'Geography', value: deal.geography },
    { label: 'Date', value: formatDate(deal.deal_date) },
    { label: 'Confidence', value: deal.confidence_score ? `${(deal.confidence_score * 100).toFixed(0)}%` : 'N/A' },
  ]

  return (
    <div className="fixed inset-0 z-50 flex justify-end">
      <div className="absolute inset-0 bg-black/30" onClick={onClose} />
      <div className="relative w-[480px] bg-white shadow-xl overflow-y-auto">
        <div className="sticky top-0 bg-white border-b px-6 py-4 flex items-center justify-between">
          <h2 className="text-lg font-semibold text-gray-900">Deal Details</h2>
          <button onClick={onClose} className="text-gray-400 hover:text-gray-600 text-2xl leading-none">&times;</button>
        </div>
        <div className="p-6 space-y-6">
          {deal.headline && (
            <div>
              <p className="text-sm font-medium text-gray-900 leading-snug">{deal.headline}</p>
            </div>
          )}
          <div className="grid grid-cols-2 gap-4">
            {fields.map(f => (
              <div key={f.label}>
                <dt className="text-xs text-gray-500 font-medium">{f.label}</dt>
                <dd className="text-sm text-gray-900 mt-0.5">{f.value || '—'}</dd>
              </div>
            ))}
          </div>
          {deal.source_url && (
            <a
              href={deal.source_url}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-block text-sm text-blue-600 hover:underline"
            >
              View Original Press Release &rarr;
            </a>
          )}
        </div>
      </div>
    </div>
  )
}
