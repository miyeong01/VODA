import { useQuery } from '@tanstack/react-query'
import { getEventStats } from './eventApi'

export const useEventStats = (storeId, { startDate, endDate } = {}) => {
  return useQuery({
    queryKey: ['eventStats', storeId, startDate, endDate],
    queryFn: () => getEventStats(storeId, { startDate, endDate }),
    enabled: !!storeId,
  })
}
