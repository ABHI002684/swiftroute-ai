
import { Eye, Pencil, XCircle } from 'lucide-react'

import type {
  Delivery,
  DeliveryRiskAssessment,
} from '../types/delivery'

interface Props {
  deliveries: Delivery[]
  riskAssessments: DeliveryRiskAssessment[]
  onView: (delivery: Delivery) => void
  onEdit: (delivery: Delivery) => void
  onCancel: (delivery: Delivery) => void
}

const formatStatus = (status: string) =>
  status.replaceAll('_', ' ')

function DeliveryTable({
  deliveries,
  riskAssessments,
  onView,
  onEdit,
  onCancel,
}: Props) {
  if (deliveries.length === 0) {
    return (
      <div className="delivery-empty">
        No deliveries found for the selected filters.
      </div>
    )
  }

  const riskByDeliveryId = new Map(
    riskAssessments.map((assessment) => [
      assessment.delivery.id,
      assessment,
    ]),
  )

  return (
    <div className="delivery-table-wrapper">
      <table className="delivery-table">
        <thead>
          <tr>
            <th>Tracking number</th>
            <th>Customer</th>
            <th>City</th>
            <th>Priority</th>
            <th>Status</th>
            <th>Risk</th>
            <th>Scheduled delivery</th>
            <th>Actions</th>
          </tr>
        </thead>

        <tbody>
          {deliveries.map((delivery) => {
            const terminal = ['delivered', 'cancelled'].includes(
              delivery.status,
            )

            const assessment = riskByDeliveryId.get(delivery.id)

            return (
              <tr key={delivery.id}>
                <td>
                  <strong>{delivery.tracking_number}</strong>
                </td>

                <td>{delivery.customer_name}</td>
                <td>{delivery.city}</td>

                <td>
                  <span className={`priority-badge ${delivery.priority}`}>
                    {delivery.priority}
                  </span>
                </td>

                <td>
                  <span className={`delivery-status ${delivery.status}`}>
                    {formatStatus(delivery.status)}
                  </span>
                </td>

                <td>
                  {assessment ? (
                    <span
                      className={`risk-badge ${assessment.risk_level}`}
                      title={[
                        ...assessment.risk_reasons,
                        `Recommended action: ${assessment.recommended_action}`,
                      ].join('\n')}
                    >
                      {assessment.risk_level.toUpperCase()} ·{' '}
                      {assessment.risk_score}
                    </span>
                  ) : (
                    <span className="risk-unavailable">N/A</span>
                  )}
                </td>

                <td>
                  {delivery.scheduled_delivery
                    ? new Date(
                        delivery.scheduled_delivery,
                      ).toLocaleString('en-IN')
                    : 'Not scheduled'}
                </td>

                <td>
                  <div className="delivery-actions">
                    <button
                      title="View delivery"
                      onClick={() => onView(delivery)}
                    >
                      <Eye size={16} />
                    </button>

                    {!terminal && (
                      <>
                        <button
                          title="Edit delivery"
                          onClick={() => onEdit(delivery)}
                        >
                          <Pencil size={16} />
                        </button>

                        <button
                          title="Cancel delivery"
                          onClick={() => onCancel(delivery)}
                        >
                          <XCircle size={16} />
                        </button>
                      </>
                    )}
                  </div>
                </td>
              </tr>
            )
          })}
        </tbody>
      </table>
    </div>
  )
}

export default DeliveryTable
