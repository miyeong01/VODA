import { useQuery } from '@tanstack/react-query'
import { getTimelineStats } from './timelineApi'

export const useTimelineStats = (storeId) => {
  return useQuery({
    queryKey: ['timelineStats', storeId],
    queryFn: () => getTimelineStats(storeId),
    enabled: !!storeId,
  })
}
