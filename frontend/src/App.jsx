import { useEffect } from "react";
import { BrowserRouter as Router, Routes, Route, Navigate } from "react-router-dom";

import Login from "./pages/login";
import Sidebar from "./components/layout/sidebar";
import AppRoutes from "./routes/AppRoutes";
import api from "./api";

import "./App.css";

function App() {
  const token = localStorage.getItem("token");
  const isAuth = token && token !== "null" && token !== "";

  useEffect(() => {
    // Si l'utilisateur n'est pas connecté à l'allumage, on ne lance rien
    const initialToken = localStorage.getItem("token");
    if (!initialToken || initialToken === "null") return;

    const checkSessionActive = async () => {
      try {
        if (localStorage.getItem("token")) {
          await api.get("/auth/me");
        }
      } catch (err) {
        // L'intercepteur dans axios.js s'occupe de la déconnexion automatique en cas de 401
      }
    };

    // Micro-ping discret toutes les 15 secondes
    const sessionInterval = setInterval(checkSessionActive, 15000);

    return () => clearInterval(sessionInterval);
  }, []);

  return (
    <Router>
      {!isAuth ? (
        // CAS NON CONNECTÉ
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="*" element={<Navigate to="/login" replace />} />
        </Routes>
      ) : (
        // CAS CONNECTÉ
        <div style={{ display: "flex", minHeight: "100vh", background: "#f7f6f4" }}>
          <Sidebar />
          <main style={{ flex: 1, minWidth: 0, overflowY: "auto" }}>
            <AppRoutes />
          </main>
        </div>
      )}
    </Router>
  );
}

export default App;