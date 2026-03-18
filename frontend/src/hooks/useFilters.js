import { useSearchParams } from 'react-router-dom'
import { useMemo, useCallback } from 'react'

export function useFilters() {
  const [searchParams, setSearchParams] = useSearchParams()

  const filters = useMemo(() => ({
    sector: searchParams.get('sector') || '',
    geography: searchParams.get('geography') || '',
    min_value: searchParams.get('min_value') || '',
    max_value: searchParams.get('max_value') || '',
    date_from: searchParams.get('date_from') || '',
    date_to: searchParams.get('date_to') || '',
    search: searchParams.get('search') || '',
  }), [searchParams])

  const setFilter = useCallback((key, value) => {
    setSearchParams(prev => {
      const next = new URLSearchParams(prev)
      if (value) {
        next.set(key, value)
      } else {
        next.delete(key)
      }
      // Reset to page 1 when filters change
      next.delete('page')
      return next
    })
  }, [setSearchParams])

  const clearFilters = useCallback(() => {
    setSearchParams({})
  }, [setSearchParams])

  // Build params object for API calls (omit empty values)
  const apiParams = useMemo(() => {
    const params = {}
    for (const [key, value] of Object.entries(filters)) {
      if (value) params[key] = value
    }
    return params
  }, [filters])

  const hasActiveFilters = useMemo(
    () => Object.values(filters).some(v => v !== ''),
    [filters]
  )

  return { filters, setFilter, clearFilters, apiParams, hasActiveFilters }
}
