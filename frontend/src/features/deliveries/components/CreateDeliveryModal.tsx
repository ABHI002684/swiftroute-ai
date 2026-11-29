import { useState } from 'react'

import type {
  DeliveryCreate,
  DeliveryPriority,
  Employee,
} from '../types/delivery'

interface Props {
  employees: Employee[]
  onClose: () => void
  onSubmit: (data: DeliveryCreate) => Promise<void>
}

function CreateDeliveryModal({
  employees,
  onClose,
  onSubmit,
}: Props) {
  const [form, setForm] = useState({
    tracking_number: '',
    customer_name: '',
    customer_phone: '',
    city: 'Delhi',
    pickup_address: '',
    delivery_address: '',
    priority: 'normal' as DeliveryPriority,
    assigned_employee_id: '',
    scheduled_delivery: '',
  })

  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  const eligibleEmployees = employees.filter(
    (employee) =>
      employee.is_active &&
      employee.city.toLowerCase() === form.city.toLowerCase(),
  )



  const submit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setSubmitting(true)
    setError('')

    try {
      await onSubmit({
        tracking_number: form.tracking_number.trim(),
        customer_name: form.customer_name.trim(),
        customer_phone: form.customer_phone.trim() || null,
        city: form.city,
        pickup_address: form.pickup_address.trim(),
        delivery_address: form.delivery_address.trim(),
        priority: form.priority,
        assigned_employee_id: form.assigned_employee_id
          ? Number(form.assigned_employee_id)
          : null,
        scheduled_delivery: form.scheduled_delivery
          ? new Date(form.scheduled_delivery).toISOString()
          : null,
      })

      onClose()
    } catch {
      setError('Unable to create delivery. Please check the details.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="delivery-modal-backdrop">
      <form className="delivery-modal" onSubmit={submit}>
        <div className="delivery-modal-heading">
          <h2>Create delivery</h2>
          <button type="button" onClick={onClose}>×</button>
        </div>

        {error && <p className="delivery-form-error">{error}</p>}

        <div className="delivery-form-grid">
          <label>
            Tracking number *
            <input
              required
              minLength={2}
              maxLength={50}
              value={form.tracking_number}
              onChange={(event) =>
                setForm({ ...form, tracking_number: event.target.value })
              }
            />
          </label>

          <label>
            Customer name *
            <input
              required
              minLength={2}
              maxLength={100}
              value={form.customer_name}
              onChange={(event) =>
                setForm({ ...form, customer_name: event.target.value })
              }
            />
          </label>

          <label>
            Customer phone
            <input
              maxLength={20}
              value={form.customer_phone}
              onChange={(event) =>
                setForm({ ...form, customer_phone: event.target.value })
              }
            />
          </label>

          <label>
            City *
            <select
              value={form.city}
              onChange={(event) =>
                setForm({ ...form, city: event.target.value })
              }
            >
              <option>Delhi</option>
              <option>Mumbai</option>
              <option>Bengaluru</option>
            </select>
          </label>

          <label>
            Pickup address *
            <input
              required
              minLength={3}
              maxLength={255}
              value={form.pickup_address}
              onChange={(event) =>
                setForm({ ...form, pickup_address: event.target.value })
              }
            />
          </label>

          <label>
            Delivery address *
            <input
              required
              minLength={3}
              maxLength={255}
              value={form.delivery_address}
              onChange={(event) =>
                setForm({ ...form, delivery_address: event.target.value })
              }
            />
          </label>

          <label>
            Priority
            <select
              value={form.priority}
              onChange={(event) =>
                setForm({
                  ...form,
                  priority: event.target.value as DeliveryPriority,
                })
              }
            >
              <option value="low">Low</option>
              <option value="normal">Normal</option>
              <option value="high">High</option>
              <option value="urgent">Urgent</option>
            </select>
          </label>

          <label>
            Assign employee
            <select
              value={form.assigned_employee_id}
              onChange={(event) =>
                setForm({
                  ...form,
                  assigned_employee_id: event.target.value,
                })
              }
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
              value={form.scheduled_delivery}
              onChange={(event) =>
                setForm({
                  ...form,
                  scheduled_delivery: event.target.value,
                })
              }
            />
          </label>
        </div>

        <div className="delivery-modal-actions">
          <button type="button" onClick={onClose}>Cancel</button>
          <button type="submit" disabled={submitting}>
            {submitting ? 'Creating...' : 'Create delivery'}
          </button>
        </div>
      </form>
    </div>
  )
}

export default CreateDeliveryModal
