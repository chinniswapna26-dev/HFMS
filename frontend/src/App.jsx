import {
  BrowserRouter,
  Routes,
  Route,
  useLocation
} from "react-router-dom";

import {
  AuthProvider,
  useAuth
} from "./context/AuthContext";

import Navbar from "./components/Navbar";
import Sidebar from "./components/Sidebar";
import ProtectedRoute from "./components/ProtectedRoute";
import CookieConsent from "./components/CookieConsent";
import ErrorBoundary from "./components/ErrorBoundary";

import Landing from "./pages/Landing";
import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";
import Department from "./pages/Department";
import Records from "./pages/Records";
import ErrorPage from "./pages/ErrorPage";

import "./App.css";

function AppLayout() {

  const { user } = useAuth();
  const location = useLocation();

  const sidebarPages = [
    "/dashboard",
    "/hostel",
    "/mess",
    "/security",
    "/repairs",
    "/notifications",
    "/privacy-requests",
    "/audit-logs"
  ];

  const showSidebar =
    user && sidebarPages.includes(location.pathname);

  return (
    <>

      <Navbar />

      <div className={showSidebar ? "hfms-layout" : ""}>

        {showSidebar && <Sidebar />}

        <div className="hfms-content">

          <Routes>

            <Route
              path="/"
              element={<Landing />}
            />

            <Route
              path="/welcome"
              element={<Landing />}
            />

            <Route
              path="/login"
              element={<Login />}
            />

            <Route
              path="/dashboard"
              element={
                <ProtectedRoute>
                  <Dashboard />
                </ProtectedRoute>
              }
            />

            <Route
              path="/hostel"
              element={
                <ProtectedRoute
                  roles={["Staff", "Student"]}
                  department="Hostel"
                >
                  <Department
                    key="Hostel"
                    department="Hostel"
                  />
                </ProtectedRoute>
              }
            />

            <Route
              path="/mess"
              element={
                <ProtectedRoute
                  roles={["Staff", "Student"]}
                  department="Mess"
                >
                  <Department
                    key="Mess"
                    department="Mess"
                  />
                </ProtectedRoute>
              }
            />

            <Route
              path="/security"
              element={
                <ProtectedRoute
                  roles={["Staff"]}
                  department="Security"
                >
                  <Department
                    key="Security"
                    department="Security"
                  />
                </ProtectedRoute>
              }
            />

            <Route
              path="/repairs"
              element={
                <ProtectedRoute
                  roles={["Staff", "Student"]}
                  department="Repairs"
                >
                  <Department
                    key="Repairs"
                    department="Repairs"
                  />
                </ProtectedRoute>
              }
            />

            <Route
              path="/notifications"
              element={
                <ProtectedRoute>
                  <Records
                    key="notifications"
                    type="notifications"
                  />
                </ProtectedRoute>
              }
            />

            <Route
              path="/privacy-requests"
              element={
                <ProtectedRoute>
                  <Records
                    key="privacy"
                    type="privacy"
                  />
                </ProtectedRoute>
              }
            />

            <Route
              path="/audit-logs"
              element={
                <ProtectedRoute roles={["Admin"]}>
                  <Records
                    key="audit"
                    type="audit"
                  />
                </ProtectedRoute>
              }
            />

            <Route
              path="/403"
              element={<ErrorPage code={403} />}
            />

            <Route
              path="*"
              element={<ErrorPage code={404} />}
            />

          </Routes>

        </div>

      </div>

      <CookieConsent />

    </>
  );
}

export default function App() {

  return (
    <ErrorBoundary>

      <BrowserRouter basename={import.meta.env.PROD ? "/app" : "/"}>

        <AuthProvider>

          <AppLayout />

        </AuthProvider>

      </BrowserRouter>

    </ErrorBoundary>
  );
}