
import { useCallback, useEffect, useState } from 'react'
import { AlertCircle, RefreshCw } from 'lucide-react'

import AnalyticsOverview from './components/AnalyticsOverview'
import DeliveryStatusChart from './components/DeliveryStatusChart'
import CityPerformanceChart from './components/CityPerformanceChart'
import EmployeePerformanceChart from './components/EmployeePerformanceChart'
import DeliveryTrendsChart from './components/DeliveryTrendsChart'

import { getAnalytics } from './services/analyticsService'
import type {
  AnalyticsPeriod,
  AnalyticsResponse,
} from './types/analytics'

function Analytics() {
  const [period, setPeriod] = useState<AnalyticsPeriod>('30d')
  const [data, setData] = useState<AnalyticsResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [error, setError] = useState('')

  const fetchAnalytics = useCallback(async (refresh = false) => {
    if (refresh) {
      setRefreshing(true)
    } else {
      setLoading(true)
    }

    setError('')

    try {
      const result = await getAnalytics(period)
      setData(result)
    } catch {
      setError('Unable to load analytics. Please try again.')
    } finally {
      setLoading(false)
      setRefreshing(false)
    }
  }, [period])

  useEffect(() => {
  let active = true

  getAnalytics(period)
    .then((result) => {
      if (active) {
        setData(result)
        setError('')
      }
    })
    .catch(() => {
      if (active) {
        setError('Unable to load analytics. Please try again.')
      }
    })
    .finally(() => {
      if (active) {
        setLoading(false)
      }
    })

  return () => {
    active = false
  }
}, [period])

  return (
    <section className="analytics-content">
      <div className="page-heading">
        <div>
          <div className="eyebrow">BUSINESS INTELLIGENCE</div>
          <h1>Analytics</h1>
          <p>Understand delivery performance and operational efficiency.</p>
        </div>

        <div className="analytics-heading-actions">
          <select
            value={period}
            onChange={(event) =>
              setPeriod(event.target.value as AnalyticsPeriod)
            }
          >
            <option value="7d">Last 7 days</option>
            <option value="30d">Last 30 days</option>
            <option value="90d">Last 90 days</option>
            <option value="all">All time</option>
          </select>

          <button
            className="refresh-button"
            onClick={() => void fetchAnalytics(true)}
            disabled={loading || refreshing}
          >
            <RefreshCw
              size={16}
              className={refreshing ? 'spin' : ''}
            />
            {refreshing ? 'Refreshing...' : 'Refresh'}
          </button>
        </div>
      </div>

      {error && (
        <div className="error-banner" role="alert">
          <AlertCircle size={19} />
          <span>{error}</span>
          <button onClick={() => void fetchAnalytics()}>
            Try again
          </button>
        </div>
      )}

      {loading && !data ? (
        <div className="loading-panel">
          <RefreshCw className="spin" size={25} />
          <span>Loading analytics...</span>
        </div>
      ) : data ? (
        <>
          <AnalyticsOverview data={data.overview} />

          <div className="analytics-chart-grid">
            <DeliveryStatusChart data={data.status_distribution} />
            <CityPerformanceChart data={data.city_performance} />
          </div>

          <DeliveryTrendsChart data={data.delivery_trends} />

          <EmployeePerformanceChart data={data.employee_performance} />
        </>
      ) : (
        <div className="empty-state">
          <h2>No analytics data</h2>
          <p>Refresh to try loading analytics again.</p>
        </div>
      )}
    </section>
  )
}

export default Analytics
