
import type { EmployeePerformance } from '../types/analytics'

interface Props {
  data: EmployeePerformance[]
}

function EmployeePerformanceChart({ data }: Props) {
  return (
    <article className="panel analytics-chart-panel">
      <div className="panel-heading">
        <div>
          <h2>Employee Performance</h2>
          <p>Delivery completion by employee</p>
        </div>
      </div>

      {data.length === 0 ? (
        <div className="empty-chart">No employee data available.</div>
      ) : (
        <div className="analytics-table-wrapper">
          <table className="analytics-table">
            <thead>
              <tr>
                <th>Employee</th>
                <th>City</th>
                <th>Assigned</th>
                <th>Delivered</th>
                <th>Completion</th>
              </tr>
            </thead>

            <tbody>
              {data.map((employee) => (
                <tr key={employee.employee_id}>
                  <td>
                    <strong>{employee.name}</strong>
                    <small>{employee.employee_code}</small>
                  </td>
                  <td>{employee.city}</td>
                  <td>{employee.assigned_deliveries}</td>
                  <td>{employee.delivered}</td>
                  <td>{employee.completion_rate}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </article>
  )
}

export default EmployeePerformanceChart
