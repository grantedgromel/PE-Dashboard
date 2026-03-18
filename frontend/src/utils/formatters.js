export function formatCurrency(value) {
  if (value == null) return 'N/A'
  if (value >= 1000) return `$${(value / 1000).toFixed(1)}B`
  return `$${value.toFixed(0)}M`
}

export function formatMultiple(value) {
  if (value == null) return 'N/A'
  return `${value.toFixed(1)}x`
}

export function formatDate(dateStr) {
  if (!dateStr) return 'N/A'
  const d = new Date(dateStr + 'T00:00:00')
  return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
}

export function formatNumber(value) {
  if (value == null) return 'N/A'
  return value.toLocaleString()
}
