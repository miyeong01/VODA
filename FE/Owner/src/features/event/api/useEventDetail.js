import { useQuery } from '@tanstack/react-query'
import { getEventDetail } from './eventApi'

export const useEventDetail = (eventId) => {
  return useQuery({
    queryKey: ['eventDetail', eventId],
    queryFn: () => getEventDetail(eventId),
    enabled: !!eventId,
  })
}