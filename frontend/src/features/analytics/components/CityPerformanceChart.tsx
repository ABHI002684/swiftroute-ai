
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import type { CityPerformance } from '../types/analytics'

interface Props {
  data: CityPerformance[]
}

function CityPerformanceChart({ data }: Props) {
  return (
    <article className="panel analytics-chart-panel">
      <div className="panel-heading">
        <div>
          <h2>City Performance</h2>
          <p>Delivery volume by city</p>
        </div>
      </div>

      {data.length === 0 ? (
        <div className="empty-chart">No city data available.</div>
      ) : (
        <div className="analytics-bar-chart">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="city" />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Bar
                dataKey="total_deliveries"
                name="Total deliveries"
                fill="#477ee8"
                radius={[5, 5, 0, 0]}
              />
              <Bar
                dataKey="delivered"
                name="Delivered"
                fill="#16a36a"
                radius={[5, 5, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </article>
  )
}

export default CityPerformanceChart
