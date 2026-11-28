import { Navigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function ProtectedRoute({
  children,
  roles = [],
  department = null
}) {
  const { user, loading, error } = useAuth();

  if (loading) {
    return <div>Loading HFMS...</div>;
  }

  if (error) {
    return (
      <div>
        <h2>Connection Error</h2>
        <p>{error}</p>
        <button onClick={() => window.location.reload()}>
          Try Again
        </button>
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  if (user.role === "Admin") {
    return children;
  }

  if (roles.length > 0 && !roles.includes(user.role)) {
    return <Navigate to="/403" replace />;
  }

  if (
    department &&
    user.role === "Staff" &&
    user.department !== department
  ) {
    return <Navigate to="/403" replace />;
  }

  return children;
}