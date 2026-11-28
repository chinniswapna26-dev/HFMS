import {
  createContext,
  useContext,
  useEffect,
  useState
} from "react";

import {
  getCurrentUser,
  loginUser,
  logoutUser
} from "../services/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {

  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  async function refreshUser() {

    setLoading(true);
    setError(null);

    try {

      const data = await getCurrentUser();
      setUser(data);

      return data;

    } catch (err) {

      setUser(null);

      if (err.status !== 401 && err.status !== 403) {
        setError("Unable to connect to Django.");
      }

      return null;

    } finally {

      setLoading(false);

    }
  }

  async function login(username, password) {

    setError(null);

    const data = await loginUser(username, password);

    setUser(data.user);

    return data.user;
  }

  async function logout() {

    await logoutUser();

    setUser(null);
    setError(null);
  }

  useEffect(() => {

    refreshUser();

  }, []);

  const value = {

    user,
    loading,
    error,

    login,
    logout,
    refreshUser,

    isAuthenticated: Boolean(user),

    isAdmin: user?.role === "Admin",

    isStaff: user?.role === "Staff",

    isStudent: user?.role === "Student"

  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {

  return useContext(AuthContext);

}