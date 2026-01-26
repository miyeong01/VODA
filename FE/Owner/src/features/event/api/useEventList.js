import { useInfiniteQuery } from '@tanstack/react-query'
import { getEventList } from './eventApi'
import { EVENT_PAGE_SIZE } from '@/shared/config'

export const useEventList = (storeId, { type, startDate, endDate, size = EVENT_PAGE_SIZE } = {}) => {
  return useInfiniteQuery({
    queryKey: ['eventList', storeId, type, startDate, endDate],
    queryFn: ({ pageParam }) =>
      getEventList(storeId, {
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
