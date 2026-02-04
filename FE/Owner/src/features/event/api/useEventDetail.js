import { useQuery } from '@tanstack/react-query'
import { getEventDetail } from './eventApi'

export const useEventDetail = (eventId) => {
  return useQuery({
    queryKey: ['eventDetail', eventId],
    queryFn: () => getEventDetail(eventId),
    enabled: !!eventId,
    refetchOnMount: 'always',  // 페이지 마운트 시 항상 최신 데이터 가져오기
    staleTime: 0,  // 캐시를 즉시 stale로 간주
  })
}