import { useCallback, useEffect, useMemo, useState } from 'react'
import {
  Activity,
  AlertCircle,
  AlertTriangle,
  ArrowDownToLine,
  ArrowRight,
  CheckCircle2,
  Clock3,
  MapPin,
  Package,
  RefreshCw,
  Truck,
  Users,
} from 'lucide-react'
import { Link } from 'react-router-dom'
import type { LucideIcon } from 'lucide-react'
import {
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
} from 'recharts'

import api from '../../services/api'
import type { DashboardOverview } from './types/dashboard'
import type { DeliveryRiskAssessment } from '../deliveries/types/delivery'

const statusColors: Record<string, string> = {
  Delivered: '#16a36a',
  Pending: '#e7a23b',
  'In transit': '#477ee8',
  Delayed: '#e15b5b',
  Failed: '#858b98',
}

function MetricCard({
  label,
  value,
  icon: Icon,
  color,
  detail,
}: {
  label: string
  value: string | number
  icon: LucideIcon
  color: string
  detail: string
}) {
  return (
    <article className="metric-card">
      <div className="metric-top">
        <span className="metric-label">{label}</span>
        <span className={`metric-icon ${color}`}>
          <Icon size={19} />
        </span>
      </div>
      <div className="metric-value">{value}</div>
      <div className="metric-detail">{detail}</div>
    </article>
  )
}

function Dashboard() {
  const [overview, setOverview] = useState<DashboardOverview | null>(null)
  const [riskAssessments, setRiskAssessments] = useState<
  DeliveryRiskAssessment[]
>([])
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [error, setError] = useState('')

  const fetchOverview = useCallback(async (isRefresh = false) => {
    if (isRefresh) {
      setRefreshing(true)
    } else {
      setLoading(true)
    }

    setError('')

    try {
      const [overviewResponse, riskResponse] = await Promise.all([
  api.get<DashboardOverview>('/dashboard/overview'),
  api.get<DeliveryRiskAssessment[]>('/deliveries/risk-assessment'),
])

setOverview(overviewResponse.data)
setRiskAssessments(riskResponse.data)
    } catch {
      setError(
        'Unable to load dashboard data. Check that the backend is running and try again.',
      )
    } finally {
      setLoading(false)
      setRefreshing(false)
    }
  }, [])

  useEffect(() => {
  const controller = new AbortController()

  Promise.all([
    api.get<DashboardOverview>('/dashboard/overview', {
      signal: controller.signal,
    }),
    api.get<DeliveryRiskAssessment[]>('/deliveries/risk-assessment', {
      signal: controller.signal,
    }),
  ])
    .then(([overviewResponse, riskResponse]) => {
      if (controller.signal.aborted) return

      setOverview(overviewResponse.data)
      setRiskAssessments(riskResponse.data)
    })
    .catch(() => {
      if (!controller.signal.aborted) {
        setError(
          'Unable to load dashboard data. Check that the backend is running and try again.',
        )
      }
    })
    .finally(() => {
      if (!controller.signal.aborted) {
        setLoading(false)
      }
    })

  return () => controller.abort()
}, [])

const statusData = useMemo(() => {
  if (!overview) return []

  return [
    { name: 'Delivered', value: overview.delivered },
    { name: 'Pending', value: overview.pending },
    { name: 'In transit', value: overview.in_transit },
    { name: 'Delayed', value: overview.delayed },
    { name: 'Failed', value: overview.failed },
  ]
}, [overview])

  const visibleStatusTotal = statusData.reduce(
  (total, item) => total + item.value,
  0,
  )

const riskSummary = useMemo(
  () => ({
    high: riskAssessments.filter(
      (item) => item.risk_level === 'high',
    ).length,
    medium: riskAssessments.filter(
      (item) => item.risk_level === 'medium',
    ).length,
    low: riskAssessments.filter(
      (item) => item.risk_level === 'low',
    ).length,
  }),
  [riskAssessments],
)

const topRiskDeliveries = useMemo(
  () =>
    [...riskAssessments]
      .sort((a, b) => b.risk_score - a.risk_score)
      .slice(0, 5),
  [riskAssessments],
)

  return (
        <section className="dashboard-content">
          <div className="page-heading">
            <div>
              <div className="eyebrow">OPERATIONS OVERVIEW</div>
              <h1>Good day, Operations Team</h1>
              <p>Monitor deliveries and track your logistics performance.</p>
            </div>
            <button
              className="refresh-button"
              onClick={() => void fetchOverview(true)}
              disabled={loading || refreshing}
            >
              <RefreshCw
                size={16}
                className={refreshing ? 'spin' : ''}
              />
              {refreshing ? 'Refreshing...' : 'Refresh data'}
            </button>
          </div>

          {error && (
            <div className="error-banner" role="alert">
              <AlertCircle size={19} />
              <span>{error}</span>
              <button onClick={() => void fetchOverview()}>
                Try again
              </button>
            </div>
          )}

          {loading && !overview ? (
            <div className="loading-panel">
              <RefreshCw className="spin" size={25} />
              <span>Loading your operations overview...</span>
            </div>
          ) : overview ? (
            <>
              <section className="metrics-grid">
                <MetricCard
                  label="Total deliveries"
                  value={overview.total_deliveries.toLocaleString('en-IN')}
                  icon={Package}
                  color="blue"
                  detail="All recorded shipments"
                />
                <MetricCard
                  label="Delivered"
                  value={overview.delivered.toLocaleString('en-IN')}
                  icon={CheckCircle2}
                  color="green"
                  detail={`${overview.completion_rate}% completion rate`}
                />
                <MetricCard
                  label="In transit"
                  value={overview.in_transit.toLocaleString('en-IN')}
                  icon={Truck}
                  color="purple"
                  detail="Currently on the move"
                />
                <MetricCard
                  label="Pending"
                  value={overview.pending.toLocaleString('en-IN')}
                  icon={Clock3}
                  color="orange"
                  detail="Awaiting next action"
                />
                <MetricCard
                  label="Delayed"
                  value={overview.delayed.toLocaleString('en-IN')}
                  icon={AlertTriangle}
                  color="red"
                  detail="Marked as delayed"
                />
                <MetricCard
                  label="Active employees"
                  value={overview.active_employees.toLocaleString('en-IN')}
                  icon={Users}
                  color="teal"
                  detail="Available workforce"
                />
              </section>

              <section className="risk-monitoring">
  <div className="risk-monitoring-heading">
    <div>
      <div className="eyebrow">DELIVERY INTELLIGENCE</div>
      <h2>Risk monitoring</h2>
      <p>Identify deliveries that may require operational intervention.</p>
    </div>

    <Link to="/deliveries" className="risk-view-all">
      View all deliveries <ArrowRight size={15} />
    </Link>
  </div>

  <div className="risk-metrics">
    <article className="risk-metric high">
      <span>High risk</span>
      <strong>{riskSummary.high}</strong>
    </article>

    <article className="risk-metric medium">
      <span>Medium risk</span>
      <strong>{riskSummary.medium}</strong>
    </article>

    <article className="risk-metric low">
      <span>Low risk</span>
      <strong>{riskSummary.low}</strong>
    </article>
  </div>

  <div className="risk-delivery-list">
    <h3>Highest-risk deliveries</h3>

    {topRiskDeliveries.length === 0 ? (
      <div className="empty-chart">
        No active delivery risks found.
      </div>
    ) : (
      topRiskDeliveries.map((item) => (
        <article
          className="risk-delivery-item"
          key={item.delivery.id}
        >
          <div className="risk-delivery-main">
            <div>
              <strong>{item.delivery.tracking_number}</strong>
              <small>
                {item.delivery.customer_name} · {item.delivery.city}
              </small>
            </div>

            <span className={`risk-badge ${item.risk_level}`}>
              {item.risk_level.toUpperCase()} · {item.risk_score}
            </span>
          </div>

          <div className="risk-reasons">
            {item.risk_reasons.map((reason) => (
              <span key={reason}>{reason}</span>
            ))}
          </div>

          <p className="risk-recommendation">
            <strong>Recommended action:</strong>{' '}
            {item.recommended_action}
          </p>
        </article>
      ))
    )}
  </div>
</section>

              <section className="insight-grid">
                <article className="panel chart-panel">
                  <div className="panel-heading">
                    <div>
                      <h2>Delivery status</h2>
                      <p>Breakdown of key delivery statuses</p>
                    </div>
                    <span className="panel-icon">
                      <Activity size={18} />
                    </span>
                  </div>

                  {visibleStatusTotal === 0 ? (
                    <div className="empty-chart">No delivery data available.</div>
                  ) : (
                    <div className="chart-content">
                      <div className="donut-chart">
                        <ResponsiveContainer width="100%" height="100%">
                          <PieChart>
                            <Pie
                              data={statusData}
                              dataKey="value"
                              nameKey="name"
                              innerRadius="66%"
                              outerRadius="90%"
                              paddingAngle={3}
                              stroke="none"
                            >
                              {statusData.map((item) => (
                                <Cell
                                  key={item.name}
                                  fill={statusColors[item.name]}
                                />
                              ))}
                            </Pie>
                            <Tooltip />
                          </PieChart>
                        </ResponsiveContainer>
                        <div className="chart-center">
                          <strong>{visibleStatusTotal}</strong>
                          <span>Shown statuses</span>
                        </div>
                      </div>

                      <div className="chart-legend">
                        {statusData.map((item) => (
                          <div className="legend-row" key={item.name}>
                            <span
                              className="legend-dot"
                              style={{ background: statusColors[item.name] }}
                            />
                            <span className="legend-name">{item.name}</span>
                            <strong>{item.value}</strong>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </article>

                <article className="panel attention-panel">
                  <div className="panel-heading">
                    <div>
                      <h2>Needs attention</h2>
                      <p>Deliveries requiring operational action</p>
                    </div>
                    <span className="panel-icon warning-icon">
                      <AlertTriangle size={18} />
                    </span>
                  </div>

                  <div className="attention-total">
                    {overview.deliveries_requiring_attention}
                    <span>deliveries</span>
                  </div>

                  <div className="attention-item">
                    <div className="attention-icon red">
                      <AlertCircle size={17} />
                    </div>
                    <div>
                      <strong>Overdue deliveries</strong>
                      <small>Past their scheduled delivery time</small>
                    </div>
                    <b>{overview.overdue_deliveries}</b>
                  </div>

                  <div className="attention-item">
                    <div className="attention-icon orange">
                      <AlertTriangle size={17} />
                    </div>
                    <div>
                      <strong>Delayed deliveries</strong>
                      <small>Currently marked as delayed</small>
                    </div>
                    <b>{overview.delayed}</b>
                  </div>

                  <div className="attention-note">
                    <MapPin size={15} />
                    Review these deliveries to prevent further delays.
                  </div>
                </article>
              </section>

              <section className="panel performance-panel">
                <div className="panel-heading">
                  <div>
                    <h2>Delivery performance</h2>
                    <p>Overall completion progress</p>
                  </div>
                  <span className="completion-value">
                    {overview.completion_rate}%
                  </span>
                </div>
                <div
                  className="progress-track"
                  role="progressbar"
                  aria-label="Delivery completion rate"
                  aria-valuenow={overview.completion_rate}
                  aria-valuemin={0}
                  aria-valuemax={100}
                >
                  <div
                    className="progress-fill"
                    style={{
                      width: `${Math.min(100, Math.max(0, overview.completion_rate))}%`,
                    }}
                  />
                </div>
                <div className="progress-caption">
                  <span>{overview.delivered} completed</span>
                  <span>{overview.total_deliveries} total deliveries</span>
                </div>
              </section>

              <footer className="dashboard-footer">
                <span>SwiftRoute AI · Logistics Operations</span>
                <span>
                  Live data from backend <ArrowRight size={13} />
                </span>
              </footer>
            </>
          ) : (
            <div className="empty-state">
              <ArrowDownToLine size={28} />
              <h2>No dashboard data</h2>
              <p>Refresh to try loading your operations data again.</p>
              <button
                className="refresh-button"
                onClick={() => void fetchOverview()}
              >
                <RefreshCw size={16} />
                Retry
              </button>
            </div>
                    )}
  </section>
)
}

export default Dashboard
