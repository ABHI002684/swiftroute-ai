
import api from '../../../services/api'

import type {
  Delivery,
  DeliveryCreate,
  DeliveryUpdate,
  Employee,
  DeliveryFilters,
  DeliveryEvent,
  DeliveryRiskAssessment,
} from '../types/delivery'

export async function getDeliveries(
  filters: DeliveryFilters = {},
): Promise<Delivery[]> {
  const response = await api.get<Delivery[]>('/deliveries', {
    params: filters,
  })

  return response.data
}

export async function getDelivery(id: number): Promise<Delivery> {
  const response = await api.get<Delivery>(`/deliveries/${id}`)
  return response.data
}

export async function createDelivery(
  data: DeliveryCreate,
): Promise<Delivery> {
  const response = await api.post<Delivery>('/deliveries', data)
  return response.data
}

export async function updateDelivery(
  id: number,
  data: DeliveryUpdate,
): Promise<Delivery> {
  const response = await api.patch<Delivery>(
    `/deliveries/${id}`,
    data,
  )

  return response.data
}

export async function cancelDelivery(id: number): Promise<void> {
  await api.delete(`/deliveries/${id}`)
}

export async function getEmployees(): Promise<Employee[]> {
  const response = await api.get<Employee[]>('/employees')
  return response.data
}

export async function getDeliveryEvents(deliveryId: number): Promise<DeliveryEvent[]> {
  const response = await api.get<DeliveryEvent[]>(`/deliveries/${deliveryId}/events`)
  return response.data
}

export async function getDeliveryHistory(
  id: number,
): Promise<DeliveryEvent[]> {
  const response = await api.get<DeliveryEvent[]>(
    `/deliveries/${id}/history`,
  )

  return response.data
}

export async function getDeliveryRiskAssessments(): Promise<DeliveryRiskAssessment[]> {
  const response = await api.get<DeliveryRiskAssessment[]>(
    '/deliveries/risk-assessment',
  )

  return response.data
}