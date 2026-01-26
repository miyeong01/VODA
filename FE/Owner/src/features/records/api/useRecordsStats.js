import { useQuery } from '@tanstack/react-query'
import { getRecordsStats } from './recordsApi'

export const useRecordsStats = (storeId, { startDate, endDate } = {}) => {
  return useQuery({
    queryKey: ['recordsStats', storeId, startDate, endDate],
    queryFn: () => getRecordsStats(storeId, { startDate, endDate }),
    // storeId가 있고, 날짜 범위가 완전히 선택되었을 때만 활성화
    enabled: !!storeId && !!startDate && !!endDate,
  })
}
