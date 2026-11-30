
import {
  Activity,
  Bot,
  Clock3,
  LayoutDashboard,
  Package,
  Truck,
  Users,
} from 'lucide-react'
import { NavLink, Outlet, useLocation } from 'react-router-dom'

const pageNames: Record<string, string> = {
  '/': 'Dashboard',
  '/deliveries': 'Deliveries',
  '/employees': 'Employees',
  '/analytics': 'Analytics',
  '/assistant': 'AI Assistant',
}

function AppLayout() {
  const location = useLocation()

  const formattedDate = new Intl.DateTimeFormat('en-IN', {
    weekday: 'short',
    day: '2-digit',
    month: 'short',
    year: 'numeric',
  }).format(new Date())

  const currentPage = pageNames[location.pathname] ?? 'Dashboard'

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">
            <Truck size={23} />
          </div>
          <div>
            <div className="brand-name">SwiftRoute</div>
            <div className="brand-subtitle">INTELLIGENT LOGISTICS</div>
          </div>
        </div>

        <div className="nav-section-label">WORKSPACE</div>

        <nav className="sidebar-nav">
          <NavLink to="/" end className={({ isActive }) =>
            isActive ? 'nav-link active' : 'nav-link'
          }>
            <LayoutDashboard size={18} />
            <span>Dashboard</span>
          </NavLink>

          <NavLink to="/deliveries" className={({ isActive }) =>
            isActive ? 'nav-link active' : 'nav-link'
          }>
            <Package size={18} />
            <span>Deliveries</span>
          </NavLink>

          <NavLink to="/employees" className={({ isActive }) =>
            isActive ? 'nav-link active' : 'nav-link'
          }>
            <Users size={18} />
            <span>Employees</span>
          </NavLink>

          <NavLink to="/analytics" className={({ isActive }) =>
            isActive ? 'nav-link active' : 'nav-link'
          }>
            <Activity size={18} />
            <span>Analytics</span>
          </NavLink>

          <NavLink to="/assistant" className={({ isActive }) =>
            isActive ? 'nav-link active' : 'nav-link'
          }>
            <Bot size={18} />
            <span>AI Assistant</span>
          </NavLink>
        </nav>

        <div className="sidebar-bottom">
          <div className="system-status">
            <span className="status-dot" />
            <div>
              <strong>Operations system</strong>
              <small>Dashboard workspace</small>
            </div>
          </div>
          <div className="sidebar-version">SWIFTROUTE AI · DEMO</div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="breadcrumb">
            Workspace <span>/</span> <strong>{currentPage}</strong>
          </div>

          <div className="topbar-right">
            <span className="date-label">
              <Clock3 size={15} />
              {formattedDate}
            </span>
            <div className="avatar">SR</div>
          </div>
        </header>

        <Outlet />
      </main>
    </div>
  )
}

export default AppLayout
