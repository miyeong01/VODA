import { useInfiniteQuery } from '@tanstack/react-query'
import { getTimelineList } from './timelineApi'
import { TIMELINE_PAGE_SIZE } from '@/shared/config'

export const useTimelineList = (storeId, { type, startDate, endDate, size = TIMELINE_PAGE_SIZE } = {}) => {
  return useInfiniteQuery({
    queryKey: ['timelineList', storeId, type, startDate, endDate],
    queryFn: ({ pageParam }) =>
      getTimelineList(storeId, {
        type,
        startDate,
        endDate,
        lastEventId: pageParam,
        size,
      }),
    initialPageParam: undefined,
    getNextPageParam: (lastPage) => {
      if (!lastPage.hasNext) return undefined
      const events = lastPage.events
      if (events.length === 0) return undefined
      return events[events.length - 1].eventId
    },
    enabled: !!storeId,
  })
}
