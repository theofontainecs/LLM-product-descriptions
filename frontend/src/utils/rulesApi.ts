const VITE_API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "";

export async function updateLanguageRules(language: string, rules: string) {
  const res = await fetch(`${VITE_API_BASE_URL}/api/rules/${language}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ rules }),
  });
  if (!res.ok) throw new Error("Erreur lors de la sauvegarde des règles");
  return res.json();
}
