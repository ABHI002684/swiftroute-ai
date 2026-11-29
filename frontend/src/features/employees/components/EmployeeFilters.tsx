
import type { EmployeeStatusFilter } from '../types/employee'

interface Props {
  search: string
  city: string
  status: EmployeeStatusFilter
  cities: string[]
  onSearchChange: (value: string) => void
  onCityChange: (value: string) => void
  onStatusChange: (value: EmployeeStatusFilter) => void
}

function EmployeeFilters({
  search,
  city,
  status,
  cities,
  onSearchChange,
  onCityChange,
  onStatusChange,
}: Props) {
  return (
    <div className="employee-filters">
      <input
        type="search"
        placeholder="Search name or employee code..."
        value={search}
        onChange={(event) => onSearchChange(event.target.value)}
      />

      <select
        value={city}
        onChange={(event) => onCityChange(event.target.value)}
      >
        <option value="all">All cities</option>
        {cities.map((item) => (
          <option key={item} value={item}>
            {item}
          </option>
        ))}
      </select>

      <select
        value={status}
        onChange={(event) =>
          onStatusChange(event.target.value as EmployeeStatusFilter)
        }
      >
        <option value="all">All employees</option>
        <option value="active">Active</option>
        <option value="inactive">Inactive</option>
      </select>
    </div>
  )
}

export default EmployeeFilters
