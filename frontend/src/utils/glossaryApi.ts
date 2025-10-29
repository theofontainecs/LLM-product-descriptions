const VITE_API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "";

export async function fetchGlossary(language: string) {
  const res = await fetch(`${VITE_API_BASE_URL}/api/glossary/${language}`);
  if (!res.ok) throw new Error("Erreur lors du chargement du glossaire");
  return res.json();
}

export async function fetchGlossaryCategory(language: string, category: string) {
  const res = await fetch(`${VITE_API_BASE_URL}/api/glossary/${language}/${category}`);
  if (!res.ok) throw new Error("Erreur lors du chargement de la catégorie");
  return res.json();
}

export async function addGlossaryEntry(language: string, category: string, english_version: string, target_version: string) {
  const url = `${VITE_API_BASE_URL}/api/glossary/${language}/${category}?english_version=${encodeURIComponent(english_version)}&target_version=${encodeURIComponent(target_version)}`;
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
  });
  if (!res.ok) {
    const errorData = await res.json().catch(() => ({}));
    const errorMessage = errorData.detail || "Erreur lors de l'ajout";
    throw new Error(errorMessage);
  }
  return res.json();
}

export async function updateGlossaryEntry(language: string, category: string, old_english_version: string, new_english_version?: string, new_target_version?: string) {
  const res = await fetch(`${VITE_API_BASE_URL}/api/glossary/${language}/${category}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ old_english_version, new_english_version, new_target_version }),
  });
  if (!res.ok) throw new Error("Erreur lors de la modification");
  return res.json();
}

export async function patchGlossaryEntryStatus(language: string, category: string, english_version: string, new_status: 'pending' | 'approved' | 'rejected') {
  const url = `${VITE_API_BASE_URL}/api/glossary/${language}/${category}/${english_version}/status`;
  const res = await fetch(url, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ new_status })
  });
  if (!res.ok) throw new Error('Erreur lors de la mise à jour du status');
  return res.json();
}

export async function deleteGlossaryEntry(language: string, category: string, english_version: string) {
  const url = `${VITE_API_BASE_URL}/api/glossary/${language}/${category}?english_version=${encodeURIComponent(english_version)}`;
  const res = await fetch(url, { method: "DELETE" });
  if (!res.ok) throw new Error("Erreur lors de la suppression");
  return res.json();
}
