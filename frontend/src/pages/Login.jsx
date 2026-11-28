import { BACKEND_URL } from "../config";

import { useState } from "react";
import { Link, Navigate, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Login() {

  const { user, loading, login } = useAuth();

  const navigate = useNavigate();

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(event) {

    event.preventDefault();

    setError("");
    setSubmitting(true);

    try {

      await login(username, password);

      navigate("/dashboard", { replace: true });

    } catch (err) {

      setError(
        err.status
          ? err.message
          : "Unable to connect to the server. Please try again."
      );

    } finally {

      setSubmitting(false);

    }
  }

  if (loading) {
    return <p>Checking authentication...</p>;
  }

  if (user) {
    return <Navigate to="/dashboard" replace />;
  }

  return (
    <main className="login-page">

      <div className="login-card">

        <h1>HFMS</h1>

        <h2>Welcome Back</h2>

        <p>
          Sign in to your Hostel and Campus Facility
          Management System account.
        </p>

        {error && (
          <p className="error-message" role="alert">
            {error}
          </p>
        )}

        <form onSubmit={handleSubmit}>

          <div style={{
            textAlign: "left",
            marginBottom: "18px"
          }}>

            <label htmlFor="username">
              <strong>Username</strong>
            </label>

            <input
              id="username"
              type="text"
              placeholder="Enter your username"
              value={username}
              onChange={event =>
                setUsername(event.target.value)
              }
              autoComplete="username"
              required
              disabled={submitting}
              style={{
                width: "100%",
                marginTop: "8px"
              }}
            />

          </div>

          <div style={{
            textAlign: "left",
            marginBottom: "18px"
          }}>

            <label htmlFor="password">
              <strong>Password</strong>
            </label>

            <input
              id="password"
              type={showPassword ? "text" : "password"}
              placeholder="Enter your password"
              value={password}
              onChange={event =>
                setPassword(event.target.value)
              }
              autoComplete="current-password"
              required
              disabled={submitting}
              style={{
                width: "100%",
                marginTop: "8px"
              }}
            />

          </div>

          <label style={{
            display: "flex",
            alignItems: "center",
            gap: "8px",
            marginBottom: "15px",
            fontSize: "14px"
          }}>

            <input
              type="checkbox"
              checked={showPassword}
              onChange={event =>
                setShowPassword(event.target.checked)
              }
            />

            Show Password

          </label>

          <button
            type="submit"
            className="primary-button"
            disabled={submitting}
          >

            {submitting ? "Signing In..." : "Sign In"}

          </button>

        </form>

        <div className="login-links">

          <a href={`${BACKEND_URL}/forgot-password/`}>
            Forgot Password?
          </a>

          <Link to="/">
            Back to Home
          </Link>

        </div>

        <p style={{
          fontSize: "13px",
          marginTop: "25px"
        }}>
          Authorized access for Admin, Staff and Students.
        </p>

      </div>

    </main>
  );
}