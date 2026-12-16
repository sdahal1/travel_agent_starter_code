# Try live web research

First run `python web.py --practice` after Lesson 6 or 8. A reproducible London itinerary tells you that the team can complete the handoffs. Every lesson checkpoint works offline.

**Live mode sends the question and profile to OpenAI and uses API credit.** Lookups can send search terms, places and dates to other providers. Use an invented traveler and a public destination. Leave out names, contact details and private health information. Live suggestions can change. The lab cannot make bookings.

## 1. Configure the two live settings

1. In the folder containing `web.py`, create a private file named `.env`. If it already exists, keep your other settings.
2. In Codex, select the OpenAI Developers API key skill. Ask it to configure your project key in that file without displaying the key. Confirm the project and destination in the secure prompts.
3. Select a model your project can use with the Responses API, function calling and hosted web search. The template shows one example model.

```dotenv
# Only --live needs a project key. Store it in your private .env.
OPENAI_API_KEY=
# Choose a model your project can access.
OPENAI_MODEL=gpt-5.4-mini
```

Keep keys out of Git, chat, screenshots, browser fields, prompts and the JSON sent to `/api/plan`. The Python server uses them to authenticate with the corresponding services. Never paste a key into the curl example.

If you cloned the starter, check that Git ignores your settings. This prints the file name only.

```sh
# Expect .env. If nothing prints, check the ignore rules before committing.
git check-ignore .env
```

## 2. Choose the lookups you need

You can start with just the two OpenAI settings. Every connected specialist gets web search. Additional lookups depend on the specialist and the settings below. Third-party services may have their own costs or usage limits.

| Specialist | Lookup and purpose | What to set in `.env` |
| --- | --- | --- |
| Restaurants and Activities | Google Places finds matching venues and addresses. Open the Google Maps link and check dated hours separately. | `GOOGLE_PLACES_API_KEY` |
| Restaurants | Your own restaurant catalog checks a venue’s menu and reported table availability for one trip date. | `RESTAURANT_CATALOG_URL` and, if required by that service, `RESTAURANT_CATALOG_API_KEY` |
| Events | Ticketmaster Discovery looks for shows on a local trip date. Prices and availability can be missing. | `TICKETMASTER_API_KEY` |
| Activities | [Open-Meteo](https://open-meteo.com/) checks a near-term forecast for an outdoor visit. A forecast alone cannot establish that a venue is open. | No weather key needed. Connect Activities in Lesson 8. |

Add only the settings for services you intend to use. Save the file and restart the server after a change. The page lists configured services. That list tells you which settings the server found. It does not test credentials or prove that a specialist used a particular service.

<details>
<summary>How to connect your own restaurant catalog</summary>

Use a trusted public HTTPS endpoint that you control or are authorized to use. Provide only the base endpoint, with no query string, fragment or embedded password. If the service requires a bearer token, put it in the separate private setting. Leave both settings out if you have no catalog.

The server sends a read-only `GET` with `city`, `country`, `venue` and `day` (YYYY-MM-DD). Return those four values in a JSON object, plus nonempty `menu` and `availability` strings and a public HTTPS `source` link. A mismatched venue or date is rejected. See [travel_tools.py](../travel_tools.py) for the checks.

</details>

## 3. Research one trip

Stop the offline server with **Ctrl+C**. From the lab folder with the Python environment active, run the following command.

```sh
# Submitting a trip in this mode uses your OpenAI project's API credit.
python web.py --live
```

1. Refresh [the local form](http://127.0.0.1:8000/). Check that the header says **Live web research**.
2. Pick Paris, France or another destination. Use upcoming dates, confirm the place and enter a budget in the local currency. Ask for lunch and a show. After Lesson 8, add a museum visit.
3. Select **Research my trip** once. The planner can make several model and search requests. Wait for the result before submitting again.
4. Follow each specialist back to Planner. Open each **Source** link. Check the city, visit date, price and access details yourself. For dietary requirements, confirm preparation directly with the venue.

## 4. Read the result

[planner.py](../planner.py) builds the team you connected in `workshop.py`. For live runs, [live_research.py](../live_research.py) switches each specialist to research instructions and live tools. Each specialist hands back a report with one suggestion or a gap. The lab checks that the day belongs to the trip and that the specialist’s own lookup returned a source link. A matching URL alone cannot establish that every claim is accurate.

- **What still needs checking** means a specialist could not supply a usable listing. Try a broader question or different dates.
- **Time unconfirmed** or **Price unconfirmed** means the listing left that detail open. A free visit requires explicit evidence.
- **No pound total** is expected when a specialist reports a gap, a price is missing, or a stop uses another currency. The app does not convert exchange rates.
- **No forecast** can mean the date is too far away or the place is ambiguous. Check closer to your trip.

If a run fails, read the form’s message. Check access to the selected model, web search and available credit. Confirm that both directions of each handoff still work in practice mode. Keep raw logs and credentials private. Stop the live server with **Ctrl+C** before switching back.

```sh
# Return to fictional London and York listings without paid requests.
python web.py --practice
```
