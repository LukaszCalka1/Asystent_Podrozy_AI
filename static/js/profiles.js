const PROFILE_STORAGE_KEY = "profile_id";

function getSavedProfileId() {
  return localStorage.getItem(PROFILE_STORAGE_KEY);
}

function saveProfileId(profileId) {
  localStorage.setItem(PROFILE_STORAGE_KEY, String(profileId));
}

async function initProfileSelector() {
  const select = document.getElementById("profile-select");
  if (!select) return;
  try {
    const response = await fetch("/api/profiles");
    if (!response.ok) throw new Error("Błąd pobierania profili");
    const profiles = await response.json();
    select.innerHTML = "";
    if (!profiles.length) {
      select.innerHTML = '<option value="">Brak profili</option>';
      return;
    }
    for (const profile of profiles) {
      const option = document.createElement("option");
      option.value = String(profile.id);
      option.textContent = profile.display_name;
      select.appendChild(option);
    }
    const savedId = getSavedProfileId();
    const exists = profiles.some((p) => String(p.id) === savedId);
    const activeId = exists ? savedId : String(profiles[0].id);
    select.value = activeId;
    saveProfileId(activeId);
    window.dispatchEvent(new CustomEvent("profile:changed", { detail: { profileId: Number(activeId) } }));
    select.addEventListener("change", () => {
      saveProfileId(select.value);
      window.dispatchEvent(new CustomEvent("profile:changed", { detail: { profileId: Number(select.value) } }));
    });
  } catch (error) {
    select.innerHTML = '<option value="">Nie udało się załadować profili</option>';
    console.error(error);
  }
}

document.addEventListener("DOMContentLoaded", initProfileSelector);
