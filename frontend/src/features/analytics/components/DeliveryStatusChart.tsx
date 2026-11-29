
import {
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
} from 'recharts'

import type { StatusDistribution } from '../types/analytics'

interface Props {
  data: StatusDistribution[]
}

const colors: Record<string, string> = {
  pending: '#e7a23b',
  assigned: '#9270db',
  picked_up: '#477ee8',
  in_transit: '#3182ce',
  delivered: '#16a36a',
  delayed: '#e15b5b',
  failed: '#858b98',
  cancelled: '#64748b',
}

function DeliveryStatusChart({ data }: Props) {
  const visibleData = data.filter((item) => item.count > 0)

  return (
    <article className="panel analytics-chart-panel">
      <div className="panel-heading">
        <div>
          <h2>Delivery Status Distribution</h2>
          <p>Breakdown of delivery statuses</p>
        </div>
      </div>

      {visibleData.length === 0 ? (
        <div className="empty-chart">No delivery data available.</div>
      ) : (
        <div className="analytics-donut">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie
                data={visibleData}
                dataKey="count"
                nameKey="status"
                innerRadius="58%"
                outerRadius="85%"
                paddingAngle={3}
              >
                {visibleData.map((item) => (
                  <Cell
                    key={item.status}
                    fill={colors[item.status] ?? '#858b98'}
                  />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>
      )}

      <div className="analytics-legend">
        {data.map((item) => (
          <div className="analytics-legend-row" key={item.status}>
            <span
              className="analytics-legend-dot"
              style={{ background: colors[item.status] ?? '#858b98' }}
            />
            <span>{item.status.replaceAll('_', ' ')}</span>
            <strong>{item.count}</strong>
          </div>
        ))}
      </div>
    </article>
  )
}

export default DeliveryStatusChart
