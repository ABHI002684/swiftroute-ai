
import { Pencil, UserCheck, UserX } from 'lucide-react'

import type { Employee } from '../types/employee'

interface Props {
  employees: Employee[]
  onEdit: (employee: Employee) => void
  onToggleActive: (employee: Employee) => void
}

function EmployeeTable({
  employees,
  onEdit,
  onToggleActive,
}: Props) {
  if (employees.length === 0) {
    return (
      <div className="employee-empty">
        No employees found for the selected filters.
      </div>
    )
  }

  return (
    <div className="employee-table-wrapper">
      <table className="employee-table">
        <thead>
          <tr>
            <th>Employee</th>
            <th>Employee code</th>
            <th>Phone</th>
            <th>City</th>
            <th>Status</th>
            <th>Actions</th>
          </tr>
        </thead>

        <tbody>
          {employees.map((employee) => (
            <tr key={employee.id}>
              <td>
                <strong>{employee.name}</strong>
              </td>
              <td>{employee.employee_code}</td>
              <td>{employee.phone || 'Not provided'}</td>
              <td>{employee.city}</td>
              <td>
                <span
                  className={`employee-status ${
                    employee.is_active ? 'active' : 'inactive'
                  }`}
                >
                  {employee.is_active ? 'Active' : 'Inactive'}
                </span>
              </td>
              <td>
                <div className="employee-actions">
                  <button
                    type="button"
                    title="Edit employee"
                    onClick={() => onEdit(employee)}
                  >
                    <Pencil size={16} />
                  </button>

                  <button
                    type="button"
                    title={
                      employee.is_active
                        ? 'Deactivate employee'
                        : 'Activate employee'
                    }
                    onClick={() => onToggleActive(employee)}
                  >
                    {employee.is_active ? (
                      <UserX size={16} />
                    ) : (
                      <UserCheck size={16} />
                    )}
                  </button>
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export default EmployeeTable
