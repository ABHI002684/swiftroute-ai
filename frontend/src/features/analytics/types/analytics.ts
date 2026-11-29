
export type AnalyticsPeriod = '7d' | '30d' | '90d' | 'all'

export interface AnalyticsOverview {
  total_deliveries: number
  delivered: number
  failed: number
  cancelled: number
  completion_rate: number
  active_employees: number
}

export interface StatusDistribution {
  status: string
  count: number
}

export interface CityPerformance {
  city: string
  total_deliveries: number
  delivered: number
  completion_rate: number
}

export interface EmployeePerformance {
  employee_id: number
  employee_code: string
  name: string
  city: string
  assigned_deliveries: number
  delivered: number
  completion_rate: number
}

export interface DeliveryTrend {
  period: string
  created: number
  delivered: number
}

export interface AnalyticsResponse {
  period: AnalyticsPeriod
  overview: AnalyticsOverview
  status_distribution: StatusDistribution[]
  city_performance: CityPerformance[]
  employee_performance: EmployeePerformance[]
  delivery_trends: DeliveryTrend[]
}
