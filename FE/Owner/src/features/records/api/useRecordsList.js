import { useInfiniteQuery, keepPreviousData } from '@tanstack/react-query'
import { getRecordsList } from './recordsApi'
import { RECORDS_PAGE_SIZE } from '@/shared/config'

export const useRecordsList = (storeId, { type, startDate, endDate, size = RECORDS_PAGE_SIZE } = {}) => {
  return useInfiniteQuery({
    queryKey: ['recordsList', storeId, type, startDate, endDate],
    queryFn: ({ pageParam }) =>
      getRecordsList(storeId, {
        type,
        startDate,
        endDate,
        lastVideoId: pageParam,
        size,
      }),
    initialPageParam: undefined,
    getNextPageParam: (lastPage) => {
      // 백엔드에서 제공하는 nextCursor 사용 (커서 기반 페이지네이션)
      return lastPage.hasNext ? lastPage.nextCursor : undefined
    },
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
