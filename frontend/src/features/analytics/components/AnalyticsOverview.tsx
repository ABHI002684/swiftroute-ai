
import {
  Package,
  CheckCircle2,
  XCircle,
  Users,
} from 'lucide-react'

import type { AnalyticsOverview as OverviewType } from '../types/analytics'

interface Props {
  data: OverviewType
}

function AnalyticsOverview({ data }: Props) {
  const metrics = [
    {
      label: 'Total Deliveries',
      value: data.total_deliveries,
      icon: Package,
      color: 'blue',
    },
    {
      label: 'Delivered',
      value: data.delivered,
      icon: CheckCircle2,
      color: 'green',
    },
    {
      label: 'Failed Deliveries',
      value: data.failed,
      icon: XCircle,
      color: 'red',
    },
    {
      label: 'Active Employees',
      value: data.active_employees,
      icon: Users,
      color: 'teal',
    },
  ]

  return (
    <section className="analytics-metrics-grid">
      {metrics.map(({ label, value, icon: Icon, color }) => (
        <article className="analytics-metric-card" key={label}>
          <div className="analytics-metric-top">
            <span>{label}</span>
            <span className={`analytics-metric-icon ${color}`}>
              <Icon size={19} />
            </span>
          </div>

          <strong>{value.toLocaleString('en-IN')}</strong>
        </article>
      ))}
    </section>
  )
}

export default AnalyticsOverview
