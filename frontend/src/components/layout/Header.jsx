import { Link, useLocation } from 'react-router-dom'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { getPipelineStatus, triggerPipeline } from '../../api/client'
import { useState } from 'react'

export default function Header() {
  const location = useLocation()
  const queryClient = useQueryClient()
  const [refreshing, setRefreshing] = useState(false)

  const { data: status } = useQuery({
    queryKey: ['pipeline-status'],
    queryFn: getPipelineStatus,
    refetchInterval: 60_000,
  })

  const handleRefresh = async () => {
    setRefreshing(true)
    try {
      await triggerPipeline()
      queryClient.invalidateQueries()
    } finally {
      setRefreshing(false)
    }
  }

  const navItems = [
    { path: '/', label: 'Dashboard' },
    { path: '/deals', label: 'Deals' },
  ]

  return (
    <header className="bg-navy-800 text-white shadow-lg">
      <div className="max-w-screen-2xl mx-auto px-6 py-3 flex items-center justify-between">
        <div className="flex items-center gap-8">
          <Link to="/" className="text-xl font-bold tracking-tight">
            PE Deal Tracker
          </Link>
          <span className="text-navy-200 text-xs font-medium bg-navy-700 px-2 py-0.5 rounded">
            LMM $10M–$500M
          </span>
          <nav className="flex gap-1">
            {navItems.map(item => (
              <Link
                key={item.path}
                to={item.path}
                className={`px-3 py-1.5 rounded text-sm font-medium transition-colors ${
                  location.pathname === item.path
                    ? 'bg-navy-600 text-white'
                    : 'text-gray-300 hover:text-white hover:bg-navy-700'
                }`}
              >
                {item.label}
              </Link>
            ))}
          </nav>
        </div>
        <div className="flex items-center gap-4 text-sm">
          {status && (
            <span className="text-gray-400">
              {status.total_deals} deals tracked
            </span>
          )}
          <button
            onClick={handleRefresh}
            disabled={refreshing}
            className="btn-secondary !text-xs !px-3 !py-1.5 !bg-navy-700 !text-gray-200 !border-navy-600 hover:!bg-navy-600"
          >
            {refreshing ? 'Fetching...' : 'Refresh Feed'}
          </button>
        </div>
      </div>
    </header>
  )
}
