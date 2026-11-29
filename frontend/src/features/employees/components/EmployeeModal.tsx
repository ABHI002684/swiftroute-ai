
import { useState, type FormEvent } from 'react'

import type {
  Employee,
  EmployeeCreate,
  EmployeeUpdate,
} from '../types/employee'

interface Props {
  employee: Employee | null
  onClose: () => void
  onSubmit: (data: EmployeeCreate | EmployeeUpdate) => Promise<void>
}

function EmployeeModal({ employee, onClose, onSubmit }: Props) {
  const [employeeCode, setEmployeeCode] = useState(
    employee?.employee_code ?? '',
  )
  const [name, setName] = useState(employee?.name ?? '')
  const [phone, setPhone] = useState(employee?.phone ?? '')
  const [city, setCity] = useState(employee?.city ?? '')
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setSubmitting(true)
    setError('')

    try {
      if (employee) {
        const updates: EmployeeUpdate = {}

        if (name !== employee.name) updates.name = name
        if (phone !== (employee.phone ?? '')) {
          updates.phone = phone || null
        }
        if (city !== employee.city) updates.city = city

        if (Object.keys(updates).length === 0) {
          setError('No changes to save.')
          return
        }

        await onSubmit(updates)
      } else {
        const data: EmployeeCreate = {
          employee_code: employeeCode.trim(),
          name: name.trim(),
          phone: phone.trim() || null,
          city: city.trim(),
        }

        await onSubmit(data)
      }

      onClose()
    } catch {
      setError(
        'Unable to save employee. Check the employee code and entered details.',
      )
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="delivery-modal-backdrop">
      <form className="delivery-modal" onSubmit={submit}>
        <div className="delivery-modal-heading">
          <h2>{employee ? 'Edit employee' : 'Add employee'}</h2>
          <button type="button" onClick={onClose}>
            ×
          </button>
        </div>

        {!employee && (
          <label>
            Employee code
            <input
              value={employeeCode}
              onChange={(event) => setEmployeeCode(event.target.value)}
              minLength={2}
              maxLength={30}
              required
            />
          </label>
        )}

        <label>
          Employee name
          <input
            value={name}
            onChange={(event) => setName(event.target.value)}
            minLength={2}
            maxLength={100}
            required
          />
        </label>

        <label>
          Phone
          <input
            value={phone}
            onChange={(event) => setPhone(event.target.value)}
            maxLength={20}
          />
        </label>

        <label>
          City
          <input
            value={city}
            onChange={(event) => setCity(event.target.value)}
            minLength={2}
            maxLength={50}
            required
          />
        </label>

        {error && <p className="delivery-form-error">{error}</p>}

        <div className="delivery-modal-actions">
          <button type="button" onClick={onClose}>
            Close
          </button>
          <button type="submit" disabled={submitting}>
            {submitting ? 'Saving...' : 'Save employee'}
          </button>
        </div>
      </form>
    </div>
  )
}

export default EmployeeModal
