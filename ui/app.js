// Keep references to the form and the parts of the page we update.
const trip = document.querySelector("#trip");
const submit = trip.querySelector("button");
const mode = document.querySelector("#mode");
const state = document.querySelector("#state");
const answer = document.querySelector("#answer");
const inspection = document.querySelector("#inspection");
const route = document.querySelector("#route");
const handoffs = document.querySelector("#handoffs");
const plan = document.querySelector("#plan");
const stops = document.querySelector("#stops");
const total = document.querySelector("#total");
const research = document.querySelector("#research");
const gaps = document.querySelector("#gaps");
const missing = document.querySelector("#missing");

// Only the live server searches the web and uses API credit.
let live = false;
const labels = {
  fixture: "Example data — not live results.",
  inspect: "Inspect the planner · View the trip input without making a model call.",
  practice: "Offline practice. Try fictional listings in York or London.",
  live: "Live web research · Choose any destination. OpenAI requests use API credit.",
};

// Use the traveler's local calendar day, even near midnight. A date input
// expects a year, month and day in the form 2027-05-07.
function futureDate(days) {
  const date = new Date();
  date.setDate(date.getDate() + days);
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return date.getFullYear() + "-" + month + "-" + day;
}
const start = trip.elements.start_date;
const end = trip.elements.end_date;
start.value = futureDate(14);
end.value = futureDate(16);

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
    live = data.mode === "live";
    if (live) {
      document.querySelector("#live-note").hidden = false;
      // Offline exercises can still use the exact dates in the guide.
      start.min = futureDate(0);
      end.min = start.value;
      start.addEventListener("input", () => { end.min = start.value || start.min; });
      if (data.integrations?.length) {
        const tools = document.querySelector("#integrations");
        tools.textContent = "Connected services · " + data.integrations.join(", ");
        tools.hidden = false;
        if (data.integrations.some((name) => /open[ -]?meteo/i.test(name))) {
          document.querySelector("#weather-credit").hidden = false;
        }
      }
    }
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

// Lesson 1 stops just before the first model call. Indent the JSON so
// each form field is easy to find, without changing what Python received.
function showInput(data) {
  state.textContent = "Planner created · No model calls or handoffs.";
  document.querySelector("#planner").textContent = data.planner;
  document.querySelector("#instructions").textContent = data.instructions;
  const input = document.querySelector("#input");
  try {
    input.textContent = JSON.stringify(JSON.parse(data.input), null, 2);
  } catch {
    // Plain-text prompts still belong on screen if a learner changes the code.
    input.textContent = data.input;
  }
  inspection.hidden = false;
}

// Treat links from research as untrusted input. Keep only secure web
// addresses and show the real site name instead of model-written link text.
function sourceLinks(stop) {
  const links = new Set();
  for (const address of [stop.source, ...(stop.sources || [])]) {
    try {
      const url = new URL(address);
      if (url.protocol !== "https:" || url.username || url.password) continue;
      if (url.hostname.endsWith(".example")) continue;
      links.add(url.href);
    } catch {
      // A missing or malformed address should not hide other sources.
    }
  }
  return [...links];
}

// Keep the price, source and uncertainty with the suggestion they describe.
function showStop(stop, links) {
  const card = document.createElement("li");
  const schedule = add(card, "div", "");
  schedule.className = "heading";
  add(schedule, "span", stop.specialist);
  add(schedule, "span", displayDate(stop.day) + " · " + (stop.time || "Time unconfirmed"));
  const title = add(card, "div", "");
  title.className = "heading";
  add(title, "h4", stop.title);
  // Practice prices are numbers in pounds. A live price can be in any currency.
  const price = links ? stop.price || "Price unconfirmed" :
    stop.cost_gbp === 0 ? "Free" : "£" + stop.cost_gbp;
  add(title, "strong", price);
  add(card, "p", stop.caveat);
  if (links) {
    const sources = add(card, "div", "");
    sources.className = "sources";
    for (const address of links) {
      const url = new URL(address);
      const maps = url.hostname === "maps.google.com" ||
        (["google.com", "www.google.com"].includes(url.hostname) && url.pathname.startsWith("/maps"));
      const site = maps ? "Google Maps" : url.hostname;
      const link = add(sources, "a", "Source · " + site + " ↗");
      link.href = address;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      link.title = address;
    }
  } else {
    // The offline catalog uses fictional addresses. Keep them as plain text.
    add(card, "small", "Source · " + stop.source);
  }
  stops.append(card);
}

// A specialist can finish without finding enough evidence for a suggestion.
function showGap(specialist, reason) {
  const item = document.createElement("li");
  add(item, "strong", specialist);
  add(item, "p", reason);
  missing.append(item);
  gaps.hidden = false;
}

function showResearch(data) {
  for (const gap of data.gaps || []) showGap(gap.specialist, gap.reason);
  for (const stop of data.stops) {
    const links = sourceLinks(stop);
    if (links.length) showStop(stop, links);
    else showGap(stop.specialist, "No usable source link was returned for this suggestion.");
  }

  // A suggested stop must have a source. Never fill an empty trip with practice data.
  const count = stops.children.length;
  if (!count) {
    answer.textContent = "";
    state.textContent = "No suggestions with sources found. Try a nearby area, different dates or a broader question.";
    return;
  }
  state.textContent = count + (count === 1 ? " sourced suggestion." : " sourced suggestions.") +
    " Check current prices and availability with each venue. No bookings made.";
  plan.hidden = false;

  // Only show a total when every price is known and uses the same currency.
  // A missing total is different from a trip that costs zero pounds.
  const allPounds = data.stops.every((stop) => /^(Free|£[\d,]+(?:\.\d{1,2})?)$/i.test(stop.price));
  if (gaps.hidden && allPounds && Number.isFinite(data.total_gbp)) {
    total.textContent = "£" + data.total_gbp + " total";
  }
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
  research.hidden = !live;
  state.textContent = live
    ? "Researching " + profile.area + " for your dates. Checking web sources can take a few minutes."
    : "Checking your trip…";
  state.classList.remove("error");
  answer.textContent = "";
  inspection.hidden = true;
  route.hidden = true;
  plan.hidden = true;
  gaps.hidden = true;
  total.textContent = "";
  missing.replaceChildren();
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
    if (data.mode === "inspect") {
      showInput(data);
      return;
    }

    // Both planner modes return the actual handoffs and dated stops.
    showRoute(data.route);
    document.querySelector("#destination").textContent = "Your trip to " + profile.area;
    if (data.mode === "live") {
      showResearch(data);
      return;
    }

    // The offline catalog always has a price in pounds for each stop.
    const count = data.stops.length;
    state.textContent = `Fictional itinerary · ${count} ${count === 1 ? "specialist" : "specialists"} · No bookings made.`;
    total.textContent = "£" + data.total_gbp + " total";
    for (const stop of data.stops) showStop(stop);
    plan.hidden = false;
  } catch {
    state.classList.add("error");
    state.textContent = live
      ? "Research was interrupted. Check your connection and the live server in your terminal, then try again."
      : "Could not read the reply. Check that web.py is running and try again.";
  } finally {
    // Let the traveler try again, including after a failed request.
    research.hidden = true;
    submit.disabled = false;
    // The extra cards make the page taller. Keep the heading above them in view.
    if (document.activeElement === heading && heading.getBoundingClientRect().top > window.innerHeight / 3) {
      heading.scrollIntoView({ block: "start" });
    }
  }
});
