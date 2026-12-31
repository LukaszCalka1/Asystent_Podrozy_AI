const ONBOARDING_FIELDS = [
  "budget",
  "departure_airport",
  "max_transfers",
  "popularity_pref",
  "trip_goal",
  "accommodation_pref",
  "climate_pref",
];

function getOnboardingPanel() {
  return document.getElementById("onboarding-panel");
}

function getOnboardingForm() {
  return document.getElementById("onboarding-form");
}

function hasProfileValue(value) {
  return value !== null && value !== undefined && value !== "";
}

function fillOnboardingForm(profile) {
  const form = getOnboardingForm();
  if (!form) return;
  form.reset();
  if (!profile) return;

  for (const fieldName of ONBOARDING_FIELDS) {
    const field = form.elements[fieldName];
    if (!field || !hasProfileValue(profile[fieldName])) continue;
    field.value = String(profile[fieldName]);
  }
}

function setFieldError(fieldName, message) {
  const field = document.getElementById(fieldName);
  const errorEl = document.querySelector(`[data-error-for="${fieldName}"]`);
  if (field) field.classList.toggle("invalid", Boolean(message));
  if (errorEl) errorEl.textContent = message || "";
}

function clearOnboardingMessages() {
  const errorBox = document.getElementById("onboarding-form-error");
  const successBox = document.getElementById("onboarding-form-success");
  if (errorBox) {
    errorBox.hidden = true;
    errorBox.textContent = "";
  }
  if (successBox) {
    successBox.hidden = true;
    successBox.textContent = "";
  }
  for (const fieldName of ONBOARDING_FIELDS) {
    setFieldError(fieldName, "");
  }
}

function validateOnboardingForm(form) {
  const values = {
    budget: form.budget.value.trim(),
    departure_airport: form.departure_airport.value,
    max_transfers: form.max_transfers.value,
    popularity_pref: form.popularity_pref.value,
    trip_goal: form.trip_goal.value,
    accommodation_pref: form.accommodation_pref.value,
    climate_pref: form.climate_pref.value,
  };
  const errors = {};

  if (!values.budget) {
    errors.budget = "Podaj orientacyjny budżet.";
  } else {
    const budget = Number(values.budget);
    if (!Number.isInteger(budget) || budget < 500 || budget > 20000) {
      errors.budget = "Budżet musi być liczbą całkowitą od 500 do 20000 PLN.";
    }
  }

  if (!values.departure_airport) errors.departure_airport = "Wybierz lotnisko wylotu.";
  if (values.max_transfers === "") errors.max_transfers = "Wybierz akceptowalną liczbę przesiadek.";
  if (!values.popularity_pref) errors.popularity_pref = "Wybierz popularność kierunku.";
  if (!values.trip_goal) errors.trip_goal = "Wybierz cel podróży.";
  if (!values.accommodation_pref) errors.accommodation_pref = "Wybierz preferowany nocleg.";
  if (!values.climate_pref) errors.climate_pref = "Wybierz preferowany klimat.";

  for (const fieldName of ONBOARDING_FIELDS) {
    setFieldError(fieldName, errors[fieldName] || "");
  }

  return {
    isValid: Object.keys(errors).length === 0,
    payload: {
      budget: Number(values.budget),
      departure_airport: values.departure_airport,
      max_transfers: Number(values.max_transfers),
      popularity_pref: values.popularity_pref,
      trip_goal: values.trip_goal,
      accommodation_pref: values.accommodation_pref,
      climate_pref: values.climate_pref,
    },
  };
}

function profileNeedsOnboarding(profile) {
  if (!profile) return false;
  if (profile.is_cold_start) return true;
  return ONBOARDING_FIELDS.some((fieldName) => profile[fieldName] === null || profile[fieldName] === undefined || profile[fieldName] === "");
}

function showOnboardingForm() {
  const panel = getOnboardingPanel();
  if (panel) panel.hidden = false;
}

function hideOnboardingForm() {
  const panel = getOnboardingPanel();
  if (panel) panel.hidden = true;
}

function showRecommendationsView() {
  const view = document.getElementById("recommendations-view");
  if (view) view.hidden = false;
}

function hideRecommendationsView() {
  const view = document.getElementById("recommendations-view");
  if (view) view.hidden = true;
}

function updateMainView(profile) {
  if (profileNeedsOnboarding(profile)) {
    hideRecommendationsView();
    showOnboardingForm();
    return;
  }
  hideOnboardingForm();
  if (profile) showRecommendationsView();
  else hideRecommendationsView();
}

async function submitOnboardingForm(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const errorBox = document.getElementById("onboarding-form-error");
  const successBox = document.getElementById("onboarding-form-success");
  clearOnboardingMessages();

  const profile = window.appState?.activeProfile;
  if (!profile) {
    if (errorBox) {
      errorBox.hidden = false;
      errorBox.textContent = "Najpierw wybierz profil.";
    }
    return;
  }

  const { isValid, payload } = validateOnboardingForm(form);
  if (!isValid) {
    if (errorBox) {
      errorBox.hidden = false;
      errorBox.textContent = "Uzupełnij wszystkie wymagane pola formularza.";
    }
    return;
  }

  try {
    const response = await fetch("/api/onboarding", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ profile_id: profile.id, ...payload }),
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      throw new Error(data.detail || "Nie udało się zapisać preferencji.");
    }
    window.appState.activeProfile = { ...profile, ...data, trips: profile.trips, searches: profile.searches };
    if (typeof renderProfileStatus === "function") {
      renderProfileStatus(window.appState.activeProfile);
    }
    updateMainView(window.appState.activeProfile);
    try {
      await loadRecommendations(window.appState.activeProfile.id);
    } catch (error) {
      const statusEl = document.getElementById("recommendations-status");
      if (statusEl) statusEl.textContent = error.message;
    }
  } catch (error) {
    if (errorBox) {
      errorBox.hidden = false;
      errorBox.textContent = error.message;
    }
  }
}

function initOnboardingForm() {
  const form = getOnboardingForm();
  if (!form) return;
  form.addEventListener("submit", submitOnboardingForm);
  hideOnboardingForm();
  hideRecommendationsView();
}

document.addEventListener("DOMContentLoaded", initOnboardingForm);
window.addEventListener("app:profileLoaded", async (event) => {
  clearOnboardingMessages();
  fillOnboardingForm(event.detail.profile);
  updateMainView(event.detail.profile);
  if (event.detail?.profile && !profileNeedsOnboarding(event.detail.profile)) {
    try {
      await loadRecommendations(event.detail.profile.id);
    } catch (error) {
      const statusEl = document.getElementById("recommendations-status");
      if (statusEl) statusEl.textContent = error.message;
    }
  }
});
