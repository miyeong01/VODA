import { useQuery } from '@tanstack/react-query'
import { getTimelineStats } from './timelineApi'

export const useTimelineStats = (storeId) => {
  return useQuery({
    queryKey: ['timelineStats', storeId],
    queryFn: () => getTimelineStats(storeId),
    enabled: !!storeId,
    // 탭 전환 시 자동 refetch
    refetchOnWindowFocus: true,
    // 데이터가 30초가 지나면 stale로 간주
    staleTime: 30 * 1000,
  })
}
