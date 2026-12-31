function renderRecommendations(recommendations) {
  const statusEl = document.getElementById("recommendations-status");
  const listEl = document.getElementById("recommendations-list");
  window.appState.recommendations = recommendations;

  if (listEl) listEl.innerHTML = "";

  if (!recommendations.length) {
    if (statusEl) {
      statusEl.textContent = "Preferencje są zapisane. Silnik rekomendacji zostanie podłączony w kolejnym etapie, więc lista jest na razie pusta.";
    }
    return;
  }

  if (statusEl) {
    statusEl.textContent = `Znaleziono ${recommendations.length} propozycji.`;
  }
  if (!listEl) return;
  for (const item of recommendations) {
    const li = document.createElement("li");
    li.textContent = `${item.name}: ${item.justification}`;
    listEl.appendChild(li);
  }
}

async function loadRecommendations(profileId) {
  const statusEl = document.getElementById("recommendations-status");
  if (statusEl) statusEl.textContent = "Ładowanie rekomendacji...";

  const response = await fetch("/api/recommendations", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ profile_id: profileId }),
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.detail || "Nie udało się pobrać rekomendacji.");
  }
  renderRecommendations(data.recommendations || []);
}
