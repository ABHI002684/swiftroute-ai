
export type DeliveryStatus =
  | 'pending'
  | 'assigned'
  | 'picked_up'
  | 'in_transit'
  | 'delivered'
  | 'delayed'
  | 'failed'
  | 'cancelled'

export type DeliveryPriority =
  | 'low'
  | 'normal'
  | 'high'
  | 'urgent'

export interface Delivery {
  id: number
  tracking_number: string
  customer_name: string
  customer_phone: string | null
  city: string
  pickup_address: string
  delivery_address: string
  status: DeliveryStatus
  priority: DeliveryPriority
  assigned_employee_id: number | null
  scheduled_delivery: string | null
  delivered_at: string | null
  created_at: string
  updated_at: string
}

export interface DeliveryCreate {
  tracking_number: string
  customer_name: string
  customer_phone?: string | null
  city: string
  pickup_address: string
  delivery_address: string
  priority?: DeliveryPriority
  assigned_employee_id?: number | null
  scheduled_delivery?: string | null
}

export interface DeliveryUpdate {
  status?: DeliveryStatus
  priority?: DeliveryPriority
  assigned_employee_id?: number | null
  scheduled_delivery?: string | null
}

export interface Employee {
  id: number
  employee_code: string
  name: string
  phone: string | null
  city: string
  is_active: boolean
  created_at: string
}

export interface DeliveryFilters {
  city?: string
  status?: DeliveryStatus
  priority?: DeliveryPriority
  skip?: number
  limit?: number
}

export interface DeliveryEvent {
  id: number
  delivery_id: number
  event_type: string
  description: string
  old_status: DeliveryStatus | null
  new_status: DeliveryStatus | null
  employee_id: number | null
  employee_name: string | null
  created_at: string
}

export interface DeliveryRiskAssessment {
  delivery: Delivery
  risk_score: number
  risk_level: 'low' | 'medium' | 'high'
  risk_reasons: string[]
  recommended_action: string
}