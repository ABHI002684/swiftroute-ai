
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import type { DeliveryTrend } from '../types/analytics'

interface Props {
  data: DeliveryTrend[]
}

function DeliveryTrendsChart({ data }: Props) {
  return (
    <article className="panel analytics-chart-panel">
      <div className="panel-heading">
        <div>
          <h2>Delivery Trends</h2>
          <p>Deliveries created and completed over time</p>
        </div>
      </div>

      {data.length === 0 ? (
        <div className="empty-chart">No trend data available.</div>
      ) : (
        <div className="analytics-line-chart">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={data}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="period" />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Line
                type="monotone"
                dataKey="created"
                name="Created"
                stroke="#477ee8"
                strokeWidth={2}
              />
              <Line
                type="monotone"
                dataKey="delivered"
                name="Delivered"
                stroke="#16a36a"
                strokeWidth={2}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}
    </article>
  )
}

export default DeliveryTrendsChart
