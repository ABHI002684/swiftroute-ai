import { useState } from 'react'
import type {
  Delivery,
  DeliveryStatus,
  DeliveryPriority,
  DeliveryUpdate,
  Employee,
} from '../types/delivery'
import DeliveryTimeline from './DeliveryTimeline'


interface Props {
  delivery: Delivery
  employees: Employee[]
  readOnly?: boolean
  onClose: () => void
  onSubmit: (data: DeliveryUpdate) => Promise<void>
}


const transitions: Record<DeliveryStatus, DeliveryStatus[]> = {
  pending: ['assigned', 'cancelled'],
  assigned: ['picked_up', 'cancelled'],
  picked_up: ['in_transit', 'delayed', 'failed', 'cancelled'],
  in_transit: ['delivered', 'delayed', 'failed', 'cancelled'],
  delayed: ['in_transit', 'delivered', 'failed', 'cancelled'],
  failed: ['assigned', 'cancelled'],
  delivered: [],
  cancelled: [],
}

function UpdateDeliveryModal({
  delivery,
  employees,
  readOnly = false,
  onClose,
  onSubmit,
}: Props) {
  const [status, setStatus] = useState(delivery.status)
  const [priority, setPriority] = useState(delivery.priority)
  const [employeeId, setEmployeeId] = useState(
    delivery.assigned_employee_id?.toString() ?? '',
  )
  const [scheduled, setScheduled] = useState(
    delivery.scheduled_delivery
      ? delivery.scheduled_delivery.slice(0, 16)
      : '',
  )
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  const eligibleEmployees = employees.filter(
    (employee) =>
      employee.is_active &&
      employee.city.toLowerCase() === delivery.city.toLowerCase(),
  )

  const submit = async (event: React.FormEvent<HTMLFormElement>) => {
  event.preventDefault()

  const updates: DeliveryUpdate = {}

  if (status !== delivery.status) {
    updates.status = status
  }

  if (priority !== delivery.priority) {
    updates.priority = priority
  }

  const originalEmployeeId =
    delivery.assigned_employee_id?.toString() ?? ''

  if (employeeId !== originalEmployeeId) {
    updates.assigned_employee_id = employeeId
      ? Number(employeeId)
      : null
  }

  const originalScheduled = delivery.scheduled_delivery
    ? new Date(delivery.scheduled_delivery).toISOString()
    : null

  const nextScheduled = scheduled
    ? new Date(scheduled).toISOString()
    : null

  if (nextScheduled !== originalScheduled) {
    updates.scheduled_delivery = nextScheduled
  }

  if (Object.keys(updates).length === 0) {
    setError('No changes to save.')
    return
  }

  setSubmitting(true)
  setError('')

  try {
    await onSubmit(updates)
    onClose()
  } catch {
    setError('Unable to update delivery. Check the selected changes.')
  } finally {
    setSubmitting(false)
  }
}

  const terminal = ['delivered', 'cancelled'].includes(delivery.status)

  return (
    <div className="delivery-modal-backdrop">
      <form className="delivery-modal" onSubmit={submit}>
        <div className="delivery-modal-heading">
          <h2>{readOnly ? 'Delivery details' : 'Update delivery'}</h2>
          <button type="button" onClick={onClose}>×</button>
        </div>

        <p><strong>{delivery.tracking_number}</strong></p>

        {readOnly && (
  <DeliveryTimeline deliveryId={delivery.id} />
)}
        <label>
          Status
          <select
            value={status}
            disabled={readOnly || terminal}
            onChange={(event) =>
              setStatus(event.target.value as DeliveryStatus)
            }
          >
            <option value={delivery.status}>
              {delivery.status.replaceAll('_', ' ')} (Current)
            </option>
            {!readOnly &&
              transitions[delivery.status].map((next) => (
                <option key={next} value={next}>
                  {next.replaceAll('_', ' ')}
                </option>
              ))}
          </select>
        </label>

        <label>
          Priority
          <select
            value={priority}
            disabled={readOnly || terminal}
            onChange={(event) =>
              setPriority(event.target.value as DeliveryPriority)
            }
          >
            <option value="low">Low</option>
            <option value="normal">Normal</option>
            <option value="high">High</option>
            <option value="urgent">Urgent</option>
          </select>
        </label>

        <label>
          Assigned employee
          <select
            value={employeeId}
            disabled={readOnly || terminal}
            onChange={(event) => setEmployeeId(event.target.value)}
          >
            <option value="">Unassigned</option>
            {eligibleEmployees.map((employee) => (
              <option key={employee.id} value={employee.id}>
                {employee.name} ({employee.employee_code})
              </option>
            ))}
          </select>
        </label>

        <label>
          Scheduled delivery
          <input
            type="datetime-local"
            value={scheduled}
            disabled={readOnly || terminal}
            onChange={(event) => setScheduled(event.target.value)}
          />
        </label>

        {error && <p className="delivery-form-error">{error}</p>}

        <div className="delivery-modal-actions">
          <button type="button" onClick={onClose}>Close</button>
          {!readOnly && !terminal && (
            <button type="submit" disabled={submitting}>
              {submitting ? 'Saving...' : 'Save changes'}
            </button>
          )}
        </div>
      </form>
    </div>
  )
}

export default UpdateDeliveryModal
