import { lazy, Suspense } from "react";
import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
} from "react-router-dom";
import { Toaster } from "react-hot-toast";
import { LoaderCircle } from "lucide-react";

import Auth from "./pages/Auth";
import DashboardLayout from "./layouts/DashboardLayout";

const Dashboard = lazy(() => import("./pages/Dashboard"));
const Goals = lazy(() => import("./pages/Goals"));
const Tasks = lazy(() => import("./pages/Tasks"));
const Analytics = lazy(() => import("./pages/Analytics"));
const Reflection = lazy(() => import("./pages/Reflection"));
const Calendar = lazy(() => import("./pages/Calendar"));

function ProtectedRoute({ children }) {
  return localStorage.getItem("aura_token")
    ? children
    : <Navigate to="/login" replace />;
}

function LoadingScreen() {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-[#080c16]">
      <LoaderCircle
        size={42}
        className="animate-spin text-violet-400"
      />
      <p className="text-slate-400 mt-4">
        Loading AURA Workspace...
      </p>
    </div>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <Toaster
        position="top-right"
        toastOptions={{
          style: {
            background: "#1e293b",
            color: "#ffffff",
            border: "1px solid #334155",
          },
        }}
      />

      <Suspense fallback={<LoadingScreen />}>
        <Routes>
          <Route
            path="/login"
            element={<Auth key="login" />}
          />

          <Route
            path="/signup"
            element={<Auth key="signup" signup />}
          />

          <Route
            element={
              <ProtectedRoute>
                <DashboardLayout />
              </ProtectedRoute>
            }
          >
            <Route
              index
              element={<Navigate to="/dashboard" replace />}
            />

            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/goals" element={<Goals />} />
            <Route path="/tasks" element={<Tasks />} />
            <Route path="/analytics" element={<Analytics />} />
            <Route path="/reflection" element={<Reflection />} />
            <Route path="/calendar" element={<Calendar />} />
          </Route>

          <Route
            path="*"
            element={<Navigate to="/dashboard" replace />}
          />
        </Routes>
      </Suspense>
    </BrowserRouter>
  );
}