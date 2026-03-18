import { useFilters } from '../../hooks/useFilters'
import { SECTORS } from '../../utils/constants'

const GEOGRAPHIES = [
  'California', 'New York', 'Texas', 'Florida', 'Illinois', 'Massachusetts',
  'Pennsylvania', 'Ohio', 'Virginia', 'Colorado', 'Georgia', 'North Carolina',
  'Michigan', 'Tennessee', 'Arizona', 'Washington', 'Connecticut', 'Minnesota',
]

export default function Sidebar() {
  const { filters, setFilter, clearFilters, hasActiveFilters } = useFilters()

  return (
    <aside className="w-64 shrink-0 bg-white border-r border-gray-200 p-5 space-y-5 overflow-y-auto">
      <div className="flex items-center justify-between">
        <h2 className="text-sm font-semibold text-gray-700 uppercase tracking-wide">Filters</h2>
        {hasActiveFilters && (
          <button onClick={clearFilters} className="text-xs text-blue-600 hover:underline">
            Clear all
          </button>
        )}
      </div>

      {/* Search */}
      <div>
        <label className="block text-xs font-medium text-gray-500 mb-1">Search</label>
        <input
          type="text"
          placeholder="Buyer, target, headline..."
          value={filters.search}
          onChange={e => setFilter('search', e.target.value)}
          className="w-full border border-gray-300 rounded-md px-3 py-1.5 text-sm focus:ring-1 focus:ring-blue-500 focus:border-blue-500"
        />
      </div>

      {/* Sector */}
      <div>
        <label className="block text-xs font-medium text-gray-500 mb-1">Sector</label>
        <select
          value={filters.sector}
          onChange={e => setFilter('sector', e.target.value)}
          className="w-full border border-gray-300 rounded-md px-3 py-1.5 text-sm"
        >
          <option value="">All Sectors</option>
          {SECTORS.map(s => <option key={s} value={s}>{s}</option>)}
        </select>
      </div>

      {/* Geography */}
      <div>
        <label className="block text-xs font-medium text-gray-500 mb-1">Geography</label>
        <select
          value={filters.geography}
          onChange={e => setFilter('geography', e.target.value)}
          className="w-full border border-gray-300 rounded-md px-3 py-1.5 text-sm"
        >
          <option value="">All Geographies</option>
          {GEOGRAPHIES.map(g => <option key={g} value={g}>{g}</option>)}
        </select>
      </div>

      {/* EV Range */}
      <div>
        <label className="block text-xs font-medium text-gray-500 mb-1">Enterprise Value ($M)</label>
        <div className="flex gap-2">
          <input
            type="number"
            placeholder="Min"
            value={filters.min_value}
            onChange={e => setFilter('min_value', e.target.value)}
            className="w-1/2 border border-gray-300 rounded-md px-2 py-1.5 text-sm"
            min="10"
            max="500"
          />
          <input
            type="number"
            placeholder="Max"
            value={filters.max_value}
            onChange={e => setFilter('max_value', e.target.value)}
            className="w-1/2 border border-gray-300 rounded-md px-2 py-1.5 text-sm"
            min="10"
            max="500"
          />
        </div>
      </div>

      {/* Date Range */}
      <div>
        <label className="block text-xs font-medium text-gray-500 mb-1">Date Range</label>
        <input
          type="date"
          value={filters.date_from}
          onChange={e => setFilter('date_from', e.target.value)}
          className="w-full border border-gray-300 rounded-md px-3 py-1.5 text-sm mb-1"
        />
        <input
          type="date"
          value={filters.date_to}
          onChange={e => setFilter('date_to', e.target.value)}
          className="w-full border border-gray-300 rounded-md px-3 py-1.5 text-sm"
        />
      </div>
    </aside>
  )
}
