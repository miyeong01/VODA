import { useQuery, keepPreviousData } from '@tanstack/react-query'
import { getRecordsStats } from './recordsApi'

export const useRecordsStats = (storeId, { startDate, endDate } = {}) => {
  return useQuery({
    queryKey: ['recordsStats', storeId, startDate, endDate],
    queryFn: () => getRecordsStats(storeId, { startDate, endDate }),
    // storeId가 있고, 날짜 범위가 완전히 선택되었을 때만 활성화
    enabled: !!storeId && !!startDate && !!endDate,
    // 날짜 범위 선택 중에는 이전 데이터 유지
    placeholderData: keepPreviousData,
    // 탭 전환 시 자동 refetch
    refetchOnWindowFocus: true,
    // 데이터가 30초가 지나면 stale로 간주
    staleTime: 30 * 1000,
  })
}
