import { useInfiniteQuery } from '@tanstack/react-query'
import { getAlarmList } from './alarmApi'

const ALARM_PAGE_SIZE = 10

/**
 * 알림 목록 조회 Hook (무한스크롤)
 */
export const useAlarmList = (storeId, { size = ALARM_PAGE_SIZE } = {}) => {
  return useInfiniteQuery({
    queryKey: ['alarmList', storeId],
    queryFn: ({ pageParam }) =>
      getAlarmList(storeId, {
        lastAlarmId: pageParam,
        size,
      }),
    initialPageParam: undefined,
    getNextPageParam: (lastPage) => {
      if (!lastPage.hasNext) return undefined
      const alarms = lastPage.alarms
      if (alarms.length === 0) return undefined
      return alarms[alarms.length - 1].alarmId
    },
    enabled: !!storeId,
  })
}
