import { Link } from 'react-router-dom'
import NotificationBell from './NotificationBell'
import StoreSelector from './StoreSelector'
import vodaLogo from '../../../assets/voda-logo.png'
import './Header.css'

function Header() {
  return (
    <header className="header">
      <Link to="/dashboard" className="header-logo">
        <img src={vodaLogo} alt="VODA" className="logo-image" />
      </Link>

      <div className="header-right">
        <StoreSelector />
        <NotificationBell />
      </div>
    </header>
  )
}

export default Header
