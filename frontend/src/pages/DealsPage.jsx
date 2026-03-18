import { useQuery } from '@tanstack/react-query'
import { useSearchParams } from 'react-router-dom'
import { getDeals } from '../api/client'
import { useFilters } from '../hooks/useFilters'
import DealTable from '../components/deals/DealTable'
import LoadingSpinner from '../components/common/LoadingSpinner'
import EmptyState from '../components/common/EmptyState'

export default function DealsPage() {
  const [searchParams, setSearchParams] = useSearchParams()
  const { apiParams } = useFilters()

  const page = parseInt(searchParams.get('page') || '1', 10)
  const sortBy = searchParams.get('sort_by') || 'deal_date'
  const sortDir = searchParams.get('sort_dir') || 'desc'

  const { data, isLoading } = useQuery({
    queryKey: ['deals', { ...apiParams, page, sort_by: sortBy, sort_dir: sortDir }],
    queryFn: () => getDeals({ ...apiParams, page, per_page: 25, sort_by: sortBy, sort_dir: sortDir }),
  })

  const handleSort = (key, dir) => {
    setSearchParams(prev => {
      const next = new URLSearchParams(prev)
      next.set('sort_by', key)
      next.set('sort_dir', dir)
      next.delete('page')
      return next
    })
  }

  const handlePageChange = (newPage) => {
    setSearchParams(prev => {
      const next = new URLSearchParams(prev)
      next.set('page', String(newPage))
      return next
    })
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-bold text-gray-900">Deal Pipeline</h1>
        {data && (
          <span className="text-sm text-gray-500">
            {data.total} deal{data.total !== 1 ? 's' : ''} found
          </span>
        )}
      </div>

      <div className="card !p-0">
        {isLoading ? (
          <LoadingSpinner />
        ) : !data || data.deals.length === 0 ? (
          <EmptyState message="No deals match your filters" />
        ) : (
          <>
            <DealTable
              deals={data.deals}
              sortBy={sortBy}
              sortDir={sortDir}
              onSort={handleSort}
            />

            {/* Pagination */}
            {data.total_pages > 1 && (
              <div className="flex items-center justify-between px-4 py-3 border-t border-gray-200">
                <span className="text-sm text-gray-500">
                  Page {data.page} of {data.total_pages}
                </span>
                <div className="flex gap-2">
                  <button
                    onClick={() => handlePageChange(page - 1)}
                    disabled={page <= 1}
                    className="btn-secondary !text-xs disabled:opacity-50"
                  >
                    Previous
                  </button>
                  <button
                    onClick={() => handlePageChange(page + 1)}
                    disabled={page >= data.total_pages}
                    className="btn-secondary !text-xs disabled:opacity-50"
                  >
                    Next
                  </button>
                </div>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  )
}
