import { useState, useEffect, useRef } from 'react'
import NotificationDropdown from './NotificationDropdown'
import { useUnreadCount } from '@/features/notification/api/useUnreadCount'
import { useSelectedStore } from '@/features/store/model/useSelectedStore'

function NotificationBell() {
  const [isOpen, setIsOpen] = useState(false)
  const ref = useRef(null)
  const { selectedStoreId } = useSelectedStore()

  // 안 읽은 알림 개수 조회
  const { data: unreadCount = 0 } = useUnreadCount(selectedStoreId)

  useEffect(() => {
    const handleClickOutside = (e) => {
      if (ref.current && !ref.current.contains(e.target)) {
        setIsOpen(false)
      }
    }

    if (isOpen) {
      document.addEventListener('mousedown', handleClickOutside)
    }

    return () => {
      document.removeEventListener('mousedown', handleClickOutside)
    }
  }, [isOpen])

  return (
    <div className="notification-bell" ref={ref} onClick={() => setIsOpen(!isOpen)}>
      <i className="fa-solid fa-bell bell-icon"></i>
      {unreadCount > 0 && (
        <span className="notification-badge">
          {unreadCount > 99 ? '99+' : unreadCount}
        </span>
      )}
      {isOpen && <NotificationDropdown onClose={() => setIsOpen(false)} />}
    </div>
  )
}

export default NotificationBell
