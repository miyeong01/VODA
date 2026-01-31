import { Link } from 'react-router-dom'
import NotificationBell from './NotificationBell'
import StoreSelector from './StoreSelector'
import './Header.css'

function Header() {
  return (
    <header className="header">
      <Link to="/dashboard" className="header-logo">
        {/* TODO: 로고 이미지 넣어야 함  */}
        <span className="logo-icon"></span>
        <span className="logo-text">VODA</span>
      </Link>

      <div className="header-right">
        <StoreSelector />
        <NotificationBell />
      </div>
    </header>
  )
}

export default Header
