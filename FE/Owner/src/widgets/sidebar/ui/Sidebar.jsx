import { NavLink, useNavigate, useLocation } from 'react-router-dom'
import { useEffect } from 'react'
import './Sidebar.css'
import profileImg from '@/assets/profile.png'
import { useLogout, useAuthStore } from '../../../features/auth'
import { useAudioPublish, useCallStore } from '../../../features/voice-call'

function Sidebar() {
  const navigate = useNavigate()
  const location = useLocation()
  const { mutate: logoutMutate } = useLogout()
  const { user, clearAuth } = useAuthStore()

  // 음성 통화 관련
  const { connect, disconnect, startTalking, stopTalking } = useAudioPublish()
  const { connectionState, isPushing } = useCallStore()

  const menuItems = [
    { path: '/dashboard', icon: 'fa-solid fa-house', label: '대시보드' },
    { path: '/timeline', icon: 'fa-regular fa-chart-bar', label: '사건 타임라인' },
    { path: '/records', icon: 'fa-regular fa-bell', label: '영상 기록' },
    {
      path: '/settings',
      icon: 'fa-solid fa-gear',
      label: '설정',
      subItems: [
        { path: '/settings/general', label: '일반' },
        { path: '/settings/camera', label: '카메라' },
      ]
    },
  ]

  const isSettingsActive = location.pathname.startsWith('/settings')

  // 🔥 자동 연결 제거: 양방향 통화와 충돌 방지
  // OpenVidu 연결은 handleToggleCall에서 필요할 때만 수행
  // useEffect(() => {
  //   const initConnection = async () => {
  //     try {
  //       await connect('kiosk-session-1', 'OWNER')
  //       console.log('[Sidebar] OpenVidu 연결 완료')
  //     } catch (error) {
  //       console.error('[Sidebar] OpenVidu 연결 실패:', error)
  //     }
  //   }

  //   initConnection()

  //   return () => {
  //     disconnect()
  //   }
  // }, [connect, disconnect])

  // Toggle 방식 핸들러
  const handleToggleCall = async () => {
    try {
      // 연결이 안되어있으면 먼저 연결
      if (connectionState === 'idle' || connectionState === 'failed') {
        console.log('[Sidebar] 수동 연결 시작...')
        await connect('kiosk-session-1', 'OWNER')
      }

      // 현재 발행 중이면 중지, 아니면 시작
      if (isPushing) {
        await stopTalking()
      } else {
        await startTalking()
      }
    } catch (error) {
      console.error('[Sidebar] 통화 토글 실패:', error)
    }
  }

  const handleLogout = () => {
    // useAuthStore에서 user.email 가져오기
    const email = user?.email

    if (!email) {
      // 이메일이 없으면 그냥 로컬 정리만
      clearAuth()
      navigate('/login')
      return
    }

    logoutMutate(email, {
      onSuccess: () => {
        // 서버 측 로그아웃 성공 -> 로컬 스토리지 및 상태 초기화
        clearAuth()
        navigate('/login')
      },
      onError: (error) => {
        // 에러가 발생해도 로컬 정리는 수행
        if (error.code === 401) {
          // 토큰이 이미 만료됨 -> 그냥 로컬 정리만
          clearAuth()
          navigate('/login')
        } else {
          // 다른 에러의 경우에도 로그아웃 처리
          console.error('로그아웃 에러:', error)
          clearAuth()
          navigate('/login')
        }
      }
    })
  }

  return (
    <aside className="sidebar">
      <div className="sidebar-profile">
        <div className="profile-avatar">
          <img src={profileImg} alt="프로필" />
        </div>
        <div className="profile-info">
          <span className="profile-name">{user?.name || '사용자'}</span>
          <span className="profile-email">{user?.email || ''}</span>
        </div>
      </div>

      <nav className="sidebar-nav">
        {menuItems.map((item) => (
          item.subItems ? (
            <div key={item.path} className="sidebar-nav-group">
              <NavLink
                to={item.subItems[0].path}
                className={`sidebar-nav-item ${isSettingsActive ? 'active' : ''}`}
              >
                <i className={item.icon}></i>
                <span>{item.label}</span>
              </NavLink>
              {isSettingsActive && (
                <div className="sidebar-sub-nav">
                  {item.subItems.map((subItem) => (
                    <NavLink
                      key={subItem.path}
                      to={subItem.path}
                      className={({ isActive }) =>
                        `sidebar-sub-nav-item ${isActive ? 'active' : ''}`
                      }
                    >
                      <span>{subItem.label}</span>
                    </NavLink>
                  ))}
                </div>
              )}
            </div>
          ) : (
            <NavLink
              key={item.path}
              to={item.path}
              className={({ isActive }) =>
                `sidebar-nav-item ${isActive ? 'active' : ''}`
              }
            >
              <i className={item.icon}></i>
              <span>{item.label}</span>
            </NavLink>
          )
        ))}
      </nav>

      <div className="sidebar-footer">
        <button
          className={`customer-call-btn ${isPushing ? 'pushing' : ''} ${connectionState === 'connecting' ? 'connecting' : ''}`}
          onClick={handleToggleCall}
          disabled={connectionState === 'connecting'}
        >
          <i className={`fa-solid ${isPushing ? 'fa-stop' : 'fa-microphone'} ${isPushing ? 'fa-beat' : ''}`}></i>
          <span>
            {connectionState === 'connecting' ? '연결 중...' : isPushing ? '중단' : '고객 호출'}
          </span>
        </button>

        <button className="logout-btn" onClick={handleLogout}>
          <i className="fa-solid fa-arrow-right-from-bracket"></i>
          <span>로그아웃</span>
        </button>
      </div>
    </aside>
  )
}

export default Sidebar
