const trip = document.querySelector("#trip");
const state = document.querySelector("#state");
const answer = document.querySelector("#answer");
const sources = document.querySelector("#sources");
const mode = document.querySelector("#mode");
const submit = trip.querySelector("button");

const futureDate = (days) => {
  const date = new Date();
  date.setUTCDate(date.getUTCDate() + days);
  return date.toISOString().slice(0, 10);
};
trip.elements.start_date.value = futureDate(14);
trip.elements.end_date.value = futureDate(17);

for (const field of ["area", "country"]) {
  trip.elements[field].addEventListener("input", () => {
    trip.elements.location_confirmed.checked = false;
  });
}

fetch("/health").then((response) => response.json()).then((data) => {
  mode.textContent = data.mode === "fixture" ? "Example data — not live results." : "Live OpenAI research.";
}).catch(() => { mode.textContent = "Unable to reach the backend."; });

trip.addEventListener("submit", async (event) => {
  event.preventDefault();
  const { question, interests, dietary_needs, ...fields } = Object.fromEntries(new FormData(trip));
  const list = (value) => value.split(",").map((item) => item.trim()).filter(Boolean);
  const profile = {
    ...fields, interests: list(interests), dietary_needs: list(dietary_needs),
    location_confirmed: trip.elements.location_confirmed.checked,
  };
  submit.disabled = true;
  state.textContent = "Checking your trip…";
  answer.textContent = "";
  sources.replaceChildren();
  try {
    const response = await fetch("/api/plan", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, profile }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "The request failed.");
    state.textContent = data.mode === "fixture" ? "Example data — not live results."
      : data.observed_on ? "Sources observed " + data.observed_on : "Live response has no verified source.";
    answer.textContent = data.answer;
    for (const source of data.sources) {
      const url = new URL(source.url);
      if (!["http:", "https:"].includes(url.protocol)) continue;
      const row = document.createElement("li");
      const link = document.createElement("a");
      link.href = url.href;
      link.textContent = source.title;
      row.append(link);
      sources.append(row);
    }
  } catch (error) {
    state.textContent = error.message || "Could not reach the backend. Try again.";
  } finally {
    submit.disabled = false;
  }
});
