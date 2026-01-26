import { useQuery } from '@tanstack/react-query'
import { getTimelineStats } from './timelineApi'

export const useTimelineStats = (storeId, { startDate, endDate } = {}) => {
  return useQuery({
    queryKey: ['timelineStats', storeId, startDate, endDate],
    queryFn: () => getTimelineStats(storeId, { startDate, endDate }),
    enabled: !!storeId,
  })
}
