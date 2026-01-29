import { useQuery } from '@tanstack/react-query'
import { getUnreadCount } from './alarmApi'

/**
 * 안 읽은 알림 개수 조회 Hook
 * 30초마다 자동 refetch하여 실시간성 확보
 */
export const useUnreadCount = (storeId) => {
  return useQuery({
    queryKey: ['unreadCount', storeId],
    queryFn: () => getUnreadCount(storeId),
    enabled: !!storeId,
    refetchInterval: 30000, // 30초마다 폴링
    staleTime: 10000, // 10초간 캐시 유지
  })
}
