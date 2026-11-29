import api from '../../../services/api'
import type {
  AnalyticsPeriod,
  AnalyticsResponse,
} from '../types/analytics'

export const getAnalytics = async (
  period: AnalyticsPeriod,
): Promise<AnalyticsResponse> => {
  const response = await api.get<AnalyticsResponse>(
    '/analytics/overview',
    {
      params: { period },
    },
  )

  return response.data
}
