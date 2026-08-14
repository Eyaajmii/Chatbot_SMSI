export function grouperParDate(conversations) {
  const aujourdhui = new Date();
  const hier = new Date();
  hier.setDate(hier.getDate() - 1);

  const memeJour = (d1, d2) =>
    d1.getFullYear() === d2.getFullYear() &&
    d1.getMonth() === d2.getMonth() &&
    d1.getDate() === d2.getDate();

  const groupes = {};

  conversations.forEach((conv) => {
    const d = conv.date_creation ? new Date(conv.date_creation) : aujourdhui;
    let cle;
    if (memeJour(d, aujourdhui)) {
      cle = "AUJOURD'HUI";
    } else if (memeJour(d, hier)) {
      cle = "HIER";
    } else {
      cle = d
        .toLocaleDateString("fr-FR", { day: "2-digit", month: "long" })
        .toUpperCase();
    }
    if (!groupes[cle]) groupes[cle] = [];
    groupes[cle].push(conv);
  });

  return groupes;
}
