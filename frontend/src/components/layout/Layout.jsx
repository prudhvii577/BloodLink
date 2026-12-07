import React, { useState } from 'react';
import { Link, NavLink, useNavigate } from 'react-router-dom';
import { FiHeart, FiDroplet, FiLogOut, FiMenu } from 'react-icons/fi';
import { useAuth } from '../../context/AuthContext.jsx';
import { apiFetch, getRefreshToken, clearTokens } from '../../services/api.js';

export function Layout({ children }) {
  const { user, refresh, setUser } = useAuth(), navigate = useNavigate();
  const [menu, setMenu] = useState(false);
  async function signout() {
    try {
      const refreshToken = getRefreshToken();
      if (refreshToken) await apiFetch('/api/users/logout/', { method: 'POST', body: { refresh: refreshToken } });
    } catch (e) {
      console.warn(e.message);
    } finally {
      clearTokens();
      setUser(null);
      await refresh();
      navigate('/login');
    }
  }
  return <>
    <header>
      <div className="navwrap">
        <Link className="brand" to="/requests"><span className="logo">
          <FiDroplet />
        </span>Blood<span>Link</span><small>THE DONOR NETWORK</small></Link>
        <button
          className="mobile"
          onClick={() => setMenu(!menu)}
          aria-label="Menu"
        >
          <FiMenu />
        </button>
        <nav className={menu ? 'expanded' : ''} onClick={() => setMenu(false)}>
          <NavLink to="/requests">Requests</NavLink>
          <NavLink to="/compatibility">Compatibility</NavLink>
          {user?.user_type === 'donor' && <>
            <NavLink to="/pledges" end>My pledges</NavLink>
            <NavLink to="/pledges/history">History</NavLink>
          </>}
          {user?.user_type === 'hospital' && <>
            <NavLink to="/hospital" end>Dashboard</NavLink>
            <NavLink to="/hospital/requests">My requests</NavLink>
            <NavLink to="/hospital/exchange">Blood exchange</NavLink>
          </>}
          {user
            ? <>
              <NavLink to="/profile" className="userchip">

                {user.username}
              </NavLink>
              <button


                className="iconbtn"


                onClick={signout}


                title="Log out"
              >

                <FiLogOut />
              </button>
            </>
            : <>
              <NavLink to="/login">Log in</NavLink>
              <Link className="button" to="/register">Join network</Link>
            </>}
        </nav>
      </div>
    </header>
    <main>
      {children}
    </main>
    <footer>
      <div className="foot">
        <strong><FiHeart /> BloodLink</strong>
        <span>Educational demo • Not a clinical decision tool. All blood donations require professional screening and component-specific compatibility checks.</span>
        <span>Connect. Donate. Save lives.</span>
      </div>
    </footer>
  </>
}
