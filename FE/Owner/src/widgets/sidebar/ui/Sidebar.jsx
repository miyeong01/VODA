import { NavLink, useNavigate, useLocation } from 'react-router-dom'
import './Sidebar.css'
import profileImg from '@/assets/profile.png'
import { useLogout, useAuthStore } from '../../../features/auth'

function Sidebar() {
  const navigate = useNavigate()
  const location = useLocation()
  const { mutate: logoutMutate } = useLogout()
  const { user, clearAuth } = useAuthStore()

  const menuItems = [
    { path: '/dashboard', icon: 'fa-solid fa-house', label: '대시보드' },
    { path: '/timeline', icon: 'fa-regular fa-chart-bar', label: '사건 타임라인' },
<<<<<<< HEAD
    { path: '/records', icon: 'fa-regular fa-bell', label: '영상 기록' },
=======
    { path: '/records', icon: 'fa-regular fa-bell', label: '사건 기록' },
>>>>>>> e72cef95 (FEAT[#52] 설정 사이드바 수정)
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
        <button className="customer-call-btn">
          <i className="fa-solid fa-microphone"></i>
          <span>고객 호출</span>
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
