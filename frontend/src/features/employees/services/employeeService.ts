
import api from '../../../services/api'

import type {
  Employee,
  EmployeeCreate,
  EmployeeUpdate,
} from '../types/employee'

export async function getEmployees(): Promise<Employee[]> {
  const response = await api.get<Employee[]>('/employees', {
    params: { skip: 0, limit: 100 },
  })

  return response.data
}

export async function createEmployee(
  data: EmployeeCreate,
): Promise<Employee> {
  const response = await api.post<Employee>('/employees', data)
  return response.data
}

export async function updateEmployee(
  id: number,
  data: EmployeeUpdate,
): Promise<Employee> {
  const response = await api.patch<Employee>(`/employees/${id}`, data)
  return response.data
}

export async function deactivateEmployee(id: number): Promise<void> {
  await api.delete(`/employees/${id}`)
}
