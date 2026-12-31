window.appState = {
  activeProfile: null,
  recommendations: [],
  chatHistory: [],
};

function renderProfileStatus(profile) {
  const statusEl = document.getElementById("profile-status");
  if (!statusEl) return;
  if (profile.is_cold_start) {
    statusEl.textContent = `Aktywny profil: ${profile.display_name} (nowy profil – brak zapisanych preferencji, wymagany onboarding).`;
    return;
  }
  const budgetText = profile.budget ? `${profile.budget} PLN` : "brak";
  const airportText = profile.departure_airport || "brak";
  statusEl.textContent = `Aktywny profil: ${profile.display_name} | Budżet: ${budgetText} | Lotnisko: ${airportText} | Wyjazdy: ${profile.trips.length} | Wyszukiwania: ${profile.searches.length}`;
}

async function refreshAppForProfile(profileId) {
  const statusEl = document.getElementById("profile-status");
  window.appState.recommendations = [];
  window.appState.chatHistory = [];
  if (statusEl) statusEl.textContent = "Ładowanie danych profilu...";
  try {
    const response = await fetch(`/api/profiles/${profileId}`);
    if (!response.ok) throw new Error("Nie udało się pobrać szczegółów profilu");
    const profile = await response.json();
    window.appState.activeProfile = profile;
    renderProfileStatus(profile);
    window.dispatchEvent(new CustomEvent("app:profileLoaded", { detail: { profile } }));
  } catch (error) {
    window.appState.activeProfile = null;
    if (statusEl) statusEl.textContent = "Błąd ładowania danych profilu.";
    console.error(error);
  }
}

window.addEventListener("profile:changed", (event) => {
  refreshAppForProfile(event.detail.profileId);
});
