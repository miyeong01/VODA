import { useRef, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAlarmList } from '@/features/notification/api/useAlarmList'
import { useReadAlarm } from '@/features/notification/api/useReadAlarm'
import { useReadAllAlarms } from '@/features/notification/api/useReadAllAlarms'
import { useSelectedStore } from '@/features/store/model/useSelectedStore'
import { formatAlarmTime, formatAlarmDate } from '@/shared/lib/date'

function NotificationDropdown({ onClose }) {
  const navigate = useNavigate()
  const { selectedStoreId } = useSelectedStore()
  const observerRef = useRef(null)

  // 알림 목록 조회 (무한스크롤)
  const {
    data,
    fetchNextPage,
    hasNextPage,
    isFetchingNextPage,
    isLoading,
  } = useAlarmList(selectedStoreId)

  // 알림 읽음 처리
  const { mutate: markAsRead } = useReadAlarm(selectedStoreId)

  // 전체 알림 읽음 처리
  const { mutate: markAllAsRead, isPending: isMarkingAll } = useReadAllAlarms(selectedStoreId)

  // 무한스크롤 Observer
  const lastItemRef = useCallback(
    (node) => {
      if (isFetchingNextPage) return
      if (observerRef.current) observerRef.current.disconnect()

      observerRef.current = new IntersectionObserver((entries) => {
        if (entries[0].isIntersecting && hasNextPage) {
          fetchNextPage()
        }
      })

      if (node) observerRef.current.observe(node)
    },
    [isFetchingNextPage, hasNextPage, fetchNextPage]
  )

  // 알림 클릭 핸들러 - 읽음 처리 후 사건 상세로 이동
  const handleAlarmClick = (alarm) => {
    markAsRead(alarm.alarmId)
    onClose()
    navigate(`/video-viewer/${alarm.eventId}`)
  }

  // 전체 읽음 처리 핸들러
  const handleMarkAllAsRead = () => {
    markAllAsRead()
  }

  // 알림 목록 평탄화
  const alarms = data?.pages.flatMap((page) => page.alarms) ?? []

  return (
    <div className="notification-modal" onClick={(e) => e.stopPropagation()}>
      {/* 헤더 */}
      <div className="notification-modal-header">
        <span className="notification-modal-title">알림</span>
        <button className="notification-close-btn" onClick={onClose}>
          <i className="fa-solid fa-xmark"></i>
        </button>
      </div>

      {/* 모두 읽음 버튼 */}
      <div className="notification-action-bar">
        <button
          className="notification-delete-all-btn"
          onClick={handleMarkAllAsRead}
          disabled={isMarkingAll || alarms.length === 0}
        >
          {isMarkingAll ? '처리 중...' : '모두 읽음'}
        </button>
      </div>

      {/* 알림 목록 */}
      <div className="notification-list">
        {isLoading ? (
          <div className="notification-empty">로딩 중...</div>
        ) : alarms.length === 0 ? (
          <div className="notification-empty">알림이 없습니다</div>
        ) : (
          alarms.map((alarm, index) => {
            const isLast = index === alarms.length - 1
            return (
              <div
                key={alarm.alarmId}
                ref={isLast ? lastItemRef : null}
                className="notification-item"
                onClick={() => handleAlarmClick(alarm)}
              >
                <span className="notification-time">
                  {formatAlarmTime(alarm.time)}
                </span>
                <span className="notification-message">{alarm.message}</span>
                <span className="notification-date">
                  {formatAlarmDate(alarm.createdAt)}
                </span>
              </div>
            )
          })
        )}

        {/* 추가 로딩 */}
        {isFetchingNextPage && (
          <div className="notification-empty">더 불러오는 중...</div>
        )}
      </div>
    </div>
  )
}

export default NotificationDropdown
