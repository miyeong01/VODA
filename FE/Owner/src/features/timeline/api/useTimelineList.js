import { useInfiniteQuery } from '@tanstack/react-query'
import { getTimelineList } from './timelineApi'
import { TIMELINE_PAGE_SIZE } from '@/shared/config'

export const useTimelineList = (storeId, { type, size = TIMELINE_PAGE_SIZE } = {}) => {
  return useInfiniteQuery({
    queryKey: ['timelineList', storeId, type],
    queryFn: ({ pageParam }) =>
      getTimelineList(storeId, {
        type,
        lastEventId: pageParam,
        size,
      }),
    initialPageParam: undefined,
    getNextPageParam: (lastPage) => {
      return lastPage.hasNext ? lastPage.nextCursor : undefined
    },
    enabled: !!storeId,
  })
}
