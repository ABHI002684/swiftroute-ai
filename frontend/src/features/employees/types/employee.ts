export interface Employee {
  id: number
  employee_code: string
  name: string
  phone: string | null
  city: string
  is_active: boolean
  created_at: string
}

export interface EmployeeCreate {
  employee_code: string
  name: string
  phone?: string | null
  city: string
}

export interface EmployeeUpdate {
  name?: string
  phone?: string | null
  city?: string
  is_active?: boolean
}

export type EmployeeStatusFilter = 'all' | 'active' | 'inactive'
