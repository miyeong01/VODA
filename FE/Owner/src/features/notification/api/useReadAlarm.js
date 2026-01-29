import { useMutation, useQueryClient } from '@tanstack/react-query'
import { readAlarm } from './alarmApi'

/**
 * 개별 알림 읽음 처리 Hook
 */
export const useReadAlarm = (storeId) => {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (alarmId) => readAlarm(alarmId),
    onSuccess: () => {
      // 알림 목록과 미확인 개수 갱신
      queryClient.invalidateQueries({ queryKey: ['alarmList', storeId] })
      queryClient.invalidateQueries({ queryKey: ['unreadCount', storeId] })
    },
  })
}
