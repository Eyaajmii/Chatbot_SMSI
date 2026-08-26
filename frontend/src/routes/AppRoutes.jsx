import { Routes, Route, Navigate } from "react-router-dom";

import Chat from "../pages/chat";
import AllDocs from "../pages/alldocs";
import Dashboard from "../pages/dashboard";
import NewDoc from "../pages/newdoc";
import AdminRoute from "./AdminRoute";

export default function AppRoutes() {
  return (
    <Routes>
      {/* Chat accessible à tout utilisateur connecté */}
      <Route path="/chat" element={<Chat />} />
      <Route path="/chat/:conversationId" element={<Chat />} />

      {/* Pages réservées aux administrateurs */}
      <Route element={<AdminRoute />}>
        <Route path="/documents" element={<AllDocs />} />
        <Route path="/documents/new" element={<NewDoc />} />
        <Route path="/dashboard" element={<Dashboard />} />
      </Route>

      {/* Redirection par défaut */}
      <Route path="/" element={<Navigate to="/chat" replace />} />
      <Route path="*" element={<Navigate to="/chat" replace />} />
    </Routes>
  );
}