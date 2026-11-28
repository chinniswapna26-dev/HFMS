import { BACKEND_URL } from "../config";

import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Navbar() {

  const { user, logout } = useAuth();

  const navigate = useNavigate();

  const [loggingOut, setLoggingOut] = useState(false);

  async function handleLogout() {

    setLoggingOut(true);

    try {

      await logout();

      navigate("/login", { replace: true });

    } catch (error) {

      alert("Unable to logout. Please try again.");

    } finally {

      setLoggingOut(false);

    }
  }

  return (
    <nav className="navbar">

      <Link to="/" className="brand">
        HFMS
      </Link>

      <div className="nav-links">

        <Link to="/">Home</Link>

        {user ? (

          <>

            <Link to="/dashboard">
              Dashboard
            </Link>

            <Link to="/notifications">
              Notifications
            </Link>

            <a href={`${BACKEND_URL}/profile/`}>
              Profile
            </a>

            <span className="user-info">
              {user.username} | {user.role}
            </span>

            <button
              onClick={handleLogout}
              disabled={loggingOut}
              style={{
                background: "#dc2626",
                color: "white",
                border: "none",
                padding: "10px 18px",
                borderRadius: "8px"
              }}
            >

              {loggingOut ? "Logging Out..." : "Logout"}

            </button>

          </>

        ) : (

          <Link to="/login">
            Login
          </Link>

        )}

      </div>

    </nav>
  );
}