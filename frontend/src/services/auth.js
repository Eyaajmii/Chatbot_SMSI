import api from "../api";

export const login = (nom_utilisateur, service, est_admin) =>
  api.post("/auth/login", { nom_utilisateur, service, est_admin });

export const getMe = () => aoi.get("/auth/me");
