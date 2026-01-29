import { useMutation, useQueryClient } from '@tanstack/react-query'
import { readAllAlarms } from './alarmApi'

/**
 * 전체 알림 읽음 처리 Hook
 */
export const useReadAllAlarms = (storeId) => {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: () => readAllAlarms(storeId),
    onSuccess: () => {
      // 알림 목록과 미확인 개수 갱신
      queryClient.invalidateQueries({ queryKey: ['alarmList', storeId] })
      queryClient.invalidateQueries({ queryKey: ['unreadCount', storeId] })
    },
  })
}
