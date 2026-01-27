import { useQuery } from '@tanstack/react-query'
import { getVideoDetail } from './recordsApi'

export const useVideoDetail = (videoId) => {
  return useQuery({
    queryKey: ['videoDetail', videoId],
    queryFn: () => getVideoDetail(videoId),
    enabled: !!videoId,
  })
}
