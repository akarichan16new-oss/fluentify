import { NavLink, Link } from 'react-router-dom'
import { ArrowRight } from 'lucide-react'
import logo from '../assets/fluentify-logo.png'

const NAV_LINKS = [
  { to: '/', label: 'Home', end: true },
  { to: '/humanizer', label: 'Humanizer' },
  { to: '/detector', label: 'Detector' },
  { to: '/chatbot', label: 'Grammar Checker' },
]

const STYLES = `
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700;800&family=DM+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

.ry-nav-outer {
  position: sticky;
  top: 0;
  z-index: 100;
  padding: 14px 20px 0;
  font-family: 'DM Sans', system-ui, -apple-system, sans-serif;
}

.ry-nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  max-width: 1200px;
  margin: 0 auto;
  padding: 10px 10px 10px 20px;
  background: rgba(15, 15, 20, 0.72);
  backdrop-filter: blur(20px) saturate(1.6);
  -webkit-backdrop-filter: blur(20px) saturate(1.6);
  border: 1px solid rgba(255, 255, 255, 0.07);
  border-radius: 999px;
}

.ry-brand {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  text-decoration: none;
  color: #F4F4F5;
  flex-shrink: 0;
}

/* Only changed logo display */
.ry-logo-img {
  width: 30px;
  height: 30px;
  border-radius: 8px;
  object-fit: cover;
  display: block;
}

.ry-brand-mark {
  display: grid;
  place-items: center;
  width: 30px;
  height: 30px;
  border-radius: 8px;
  background: linear-gradient(135deg, #10B981, #059669);
  color: white;
}
.ry-brand-name {
  font-family: 'Outfit', sans-serif;
  font-size: 17px;
  font-weight: 700;
  letter-spacing: -0.02em;
}
.ry-brand-name b {
  background: linear-gradient(135deg, #10B981, #34D399);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  font-weight: 700;
}

.ry-nav-links {
  display: flex;
  align-items: center;
  gap: 4px;
}
.ry-nav-links a {
  padding: 7px 14px;
  font-size: 13.5px;
  font-weight: 500;
  color: rgba(255, 255, 255, 0.55);
  text-decoration: none;
  border-radius: 999px;
  transition: color .2s, background .2s;
}
.ry-nav-links a:hover {
  color: rgba(255, 255, 255, 0.9);
  background: rgba(255, 255, 255, 0.06);
}
.ry-nav-links a.active {
  color: #F4F4F5;
  background: rgba(255, 255, 255, 0.08);
}

.ry-nav-cta {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 18px;
  font-family: inherit;
  font-size: 13px;
  font-weight: 600;
  color: white;
  background: linear-gradient(135deg, #10B981, #059669);
  border: none;
  border-radius: 999px;
  text-decoration: none;
  cursor: pointer;
  transition: all .2s;
  white-space: nowrap;
  box-shadow: 0 0 20px rgba(16, 185, 129, 0.25);
}
.ry-nav-cta:hover {
  box-shadow: 0 0 30px rgba(16, 185, 129, 0.4);
  transform: translateY(-1px);
}

@media (max-width: 768px) {
  .ry-nav-links { display: none; }
  .ry-nav { padding: 8px 8px 8px 16px; }
}
`

export default function Navbar() {
  return (
    <div className="ry-nav-outer">
      <style>{STYLES}</style>
      <nav className="ry-nav" aria-label="Primary">
        <Link to="/" className="ry-brand">
          <img
            src={logo}
            alt="Fluentify logo"
            className="ry-logo-img"
          />
          <span className="ry-brand-name">
            Fluentify
          </span>
        </Link>

        <div className="ry-nav-links">
          {NAV_LINKS.map((item) => (
            <NavLink
              key={item.label}
              to={item.to}
              end={item.end}
              className={({ isActive }) => (isActive ? 'active' : '')}
            >
              {item.label}
            </NavLink>
          ))}
        </div>

        <Link to="/humanizer" className="ry-nav-cta">
          Try Fluentify
          <ArrowRight size={14} />
        </Link>
      </nav>
    </div>
  )
}
