// Keep references to the form and the parts of the page we update.
const trip = document.querySelector("#trip");
const submit = trip.querySelector("button");
const mode = document.querySelector("#mode");
const state = document.querySelector("#state");
const answer = document.querySelector("#answer");
const route = document.querySelector("#route");
const handoffs = document.querySelector("#handoffs");
const plan = document.querySelector("#plan");
const stops = document.querySelector("#stops");

// The model may run in live mode, but every venue in this lab is fictional.
const labels = {
  fixture: "Example data — not live results.",
  practice: "Offline practice. Try fictional listings in York or London.",
  live: "Live OpenAI requests use API credit. Listings in York and London are fictional.",
};

// Fill in a three-day trip. Date inputs expect dates like 2027-05-07.
function futureDate(days) {
  const date = new Date();
  date.setUTCDate(date.getUTCDate() + days);
  return date.toISOString().slice(0, 10);
}
trip.elements.start_date.value = futureDate(14);
trip.elements.end_date.value = futureDate(16);

// Require a fresh confirmation when the traveler changes the destination.
for (const field of ["area", "country"]) {
  trip.elements[field].addEventListener("input", () => {
    trip.elements.location_confirmed.checked = false;
  });
}

// Check the mode before enabling a request that might cost API credit.
async function checkMode() {
  try {
    const response = await fetch("/health");
    const data = await response.json();
    if (!response.ok || !Object.hasOwn(labels, data.mode)) throw new Error();
    mode.textContent = labels[data.mode];
    submit.disabled = false;
  } catch {
    mode.textContent = "Start web.py in the lab folder, then reload this page.";
  }
}
checkMode();

// A comma in the form separates two choices in the Python list.
function list(value) {
  return value.split(",").map((item) => item.trim()).filter(Boolean);
}

// Write data as plain text so the browser never treats a reply as HTML.
function add(parent, tag, text) {
  const element = document.createElement(tag);
  element.textContent = text;
  parent.append(element);
  return element;
}

// Each round trip shares its last Planner with the next round trip.
// For example, Planner → Restaurants → Planner → Events → Planner has two rows.
function showRoute(agents) {
  for (let i = 0; i + 2 < agents.length; i += 2) {
    const row = document.createElement("li");
    add(row, "span", agents[i]);
    add(row, "span", "→");
    add(row, "strong", agents[i + 1]);
    add(row, "span", "→");
    add(row, "span", agents[i + 2]);
    handoffs.append(row);
  }
  route.hidden = handoffs.children.length === 0;
}

// A date from the server has no time zone. Preserve the day the traveler chose.
function displayDate(day) {
  return new Date(day + "T00:00:00").toLocaleDateString("en-GB", {
    day: "numeric", month: "short", year: "numeric",
  });
}

// Keep the price, source and uncertainty with the suggestion they describe.
function showStop(stop) {
  const card = document.createElement("li");
  const schedule = add(card, "div", "");
  schedule.className = "heading";
  add(schedule, "span", stop.specialist);
  add(schedule, "span", displayDate(stop.day) + " · " + stop.time);
  const title = add(card, "div", "");
  title.className = "heading";
  add(title, "h4", stop.title);
  add(title, "strong", stop.cost_gbp === 0 ? "Free" : "£" + stop.cost_gbp);
  add(card, "p", stop.caveat);
  // These are sample addresses, so they are text rather than clickable links.
  add(card, "small", "Source · " + stop.source);
  stops.append(card);
}

trip.addEventListener("submit", async (event) => {
  // Keep this page open while the browser sends the form to Python.
  event.preventDefault();
  const fields = Object.fromEntries(new FormData(trip));
  const { question, interests, dietary_needs, ...details } = fields;
  const profile = {
    ...details,
    interests: list(interests),
    dietary_needs: list(dietary_needs),
    location_confirmed: trip.elements.location_confirmed.checked,
  };

  // A new request should never leave an old result or price on screen.
  submit.disabled = true;
  state.textContent = "Checking your trip…";
  state.classList.remove("error");
  answer.textContent = "";
  route.hidden = true;
  plan.hidden = true;
  handoffs.replaceChildren();
  stops.replaceChildren();
  // Move to the reply area, which sits below the form on a phone.
  const heading = document.querySelector("#answer-title");
  heading.focus({ preventScroll: true });
  heading.scrollIntoView({ block: "nearest" });

  try {
    // JSON.stringify puts the question and profile into one JSON message.
    const response = await fetch("/api/plan", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, profile }),
    });
    const data = await response.json();
    if (!response.ok) {
      state.classList.add("error");
      state.textContent = data.error || "Check the trip details and try again.";
      return;
    }

    // The starter's fixed café reply has no planner, handoffs or stops.
    mode.textContent = labels[data.mode];
    answer.textContent = data.answer;
    if (data.mode === "fixture") {
      state.textContent = labels.fixture;
      return;
    }

    // Use the route and total from Python. Adding a specialist changes this view automatically.
    const count = data.stops.length;
    state.textContent = `Fictional itinerary · ${count} ${count === 1 ? "specialist" : "specialists"} · No bookings made.`;
    showRoute(data.route);
    document.querySelector("#destination").textContent = "Your trip to " + profile.area;
    document.querySelector("#total").textContent = "£" + data.total_gbp + " total";
    for (const stop of data.stops) showStop(stop);
    plan.hidden = false;
  } catch {
    state.classList.add("error");
    state.textContent = "Could not read the reply. Check that web.py is running and try again.";
  } finally {
    // Let the traveler try again, including after a failed request.
    submit.disabled = false;
    // The extra cards make the page taller. Keep the heading above them in view.
    if (document.activeElement === heading && heading.getBoundingClientRect().top > window.innerHeight / 3) {
      heading.scrollIntoView({ block: "start" });
    }
  }
});
