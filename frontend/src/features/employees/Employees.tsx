
import { useEffect, useMemo, useState } from 'react'
import { Plus, RefreshCw, Users } from 'lucide-react'

import {
  createEmployee,
  deactivateEmployee,
  getEmployees,
  updateEmployee,
} from './services/employeeService'

import type {
  Employee,
  EmployeeCreate,
  EmployeeStatusFilter,
  EmployeeUpdate,
} from './types/employee'

import EmployeeFilters from './components/EmployeeFilters'
import EmployeeTable from './components/EmployeeTable'
import EmployeeModal from './components/EmployeeModal'

function Employees() {
  const [employees, setEmployees] = useState<Employee[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const [city, setCity] = useState('all')
  const [status, setStatus] = useState<EmployeeStatusFilter>('all')
  const [modalOpen, setModalOpen] = useState(false)
  const [selected, setSelected] = useState<Employee | null>(null)

  const loadEmployees = async () => {
    setLoading(true)
    setError('')

    try {
      const data = await getEmployees()
      setEmployees(data)
    } catch {
      setError('Unable to load employees. Check that the backend is running.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    let active = true

    getEmployees()
      .then((data) => {
        if (active) setEmployees(data)
      })
      .catch(() => {
        if (active) {
          setError('Unable to load employees. Check that the backend is running.')
        }
      })
      .finally(() => {
        if (active) setLoading(false)
      })

    return () => {
      active = false
    }
  }, [])

  const cities = useMemo(
    () => [...new Set(employees.map((employee) => employee.city))].sort(),
    [employees],
  )

  const filteredEmployees = useMemo(() => {
    const normalizedSearch = search.trim().toLowerCase()

    return employees.filter((employee) => {
      const matchesSearch =
        employee.name.toLowerCase().includes(normalizedSearch) ||
        employee.employee_code.toLowerCase().includes(normalizedSearch)

      const matchesCity = city === 'all' || employee.city === city

      const matchesStatus =
        status === 'all' ||
        (status === 'active' && employee.is_active) ||
        (status === 'inactive' && !employee.is_active)

      return matchesSearch && matchesCity && matchesStatus
    })
  }, [employees, search, city, status])

  const handleSave = async (
    data: EmployeeCreate | EmployeeUpdate,
  ) => {
    if (selected) {
      await updateEmployee(selected.id, data as EmployeeUpdate)
    } else {
      await createEmployee(data as EmployeeCreate)
    }

    setModalOpen(false)
    setSelected(null)
    await loadEmployees()
  }

  const handleEdit = (employee: Employee) => {
    setSelected(employee)
    setModalOpen(true)
  }

  const handleToggleActive = async (employee: Employee) => {
    const action = employee.is_active ? 'deactivate' : 'activate'

    if (!window.confirm(`${action} employee ${employee.name}?`)) {
      return
    }

    try {
      if (employee.is_active) {
        await deactivateEmployee(employee.id)
      } else {
        await updateEmployee(employee.id, { is_active: true })
      }

      await loadEmployees()
    } catch {
      setError(`Unable to ${action} employee.`)
    }
  }

  const openCreate = () => {
    setSelected(null)
    setModalOpen(true)
  }

  const activeCount = employees.filter(
    (employee) => employee.is_active,
  ).length

  const inactiveCount = employees.length - activeCount

  return (
    <section className="dashboard-content">
      <div className="page-heading">
        <div>
          <div className="eyebrow">WORKFORCE MANAGEMENT</div>
          <h1>Employees</h1>
          <p>Manage delivery employees and their availability.</p>
        </div>

        <div className="delivery-heading-actions">
          <button
            className="refresh-button"
            onClick={() => void loadEmployees()}
            disabled={loading}
          >
            <RefreshCw size={16} />
            Refresh
          </button>

          <button
            className="delivery-create-button"
            onClick={openCreate}
          >
            <Plus size={17} />
            Add employee
          </button>
        </div>
      </div>

      {error && <div className="error-banner">{error}</div>}

      <div className="employee-summary-grid">
        <div className="employee-summary-card">
          <Users size={21} />
          <div>
            <span>Total employees</span>
            <strong>{employees.length}</strong>
          </div>
        </div>

        <div className="employee-summary-card">
          <Users size={21} />
          <div>
            <span>Active employees</span>
            <strong>{activeCount}</strong>
          </div>
        </div>

        <div className="employee-summary-card">
          <Users size={21} />
          <div>
            <span>Inactive employees</span>
            <strong>{inactiveCount}</strong>
          </div>
        </div>
      </div>

      <div className="panel employee-list-panel">
        <div className="delivery-list-heading">
          <div>
            <h2>Employee directory</h2>
            <p>{filteredEmployees.length} employees found</p>
          </div>
        </div>

        <EmployeeFilters
          search={search}
          city={city}
          status={status}
          cities={cities}
          onSearchChange={setSearch}
          onCityChange={setCity}
          onStatusChange={setStatus}
        />

        {loading ? (
          <div className="loading-panel">
            <RefreshCw className="spin" size={22} />
            Loading employees...
          </div>
        ) : (
          <EmployeeTable
            employees={filteredEmployees}
            onEdit={handleEdit}
            onToggleActive={handleToggleActive}
          />
        )}
      </div>

      {modalOpen && (
        <EmployeeModal
          key={selected?.id ?? 'new'}
          employee={selected}
          onClose={() => {
            setModalOpen(false)
            setSelected(null)
          }}
          onSubmit={handleSave}
        />
      )}
    </section>
  )
}

export default Employees
