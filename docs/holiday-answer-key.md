# Check your Dunlin museum answers

Use these examples after attempting the [holiday challenge](holiday-challenge.md). Your answers can use different wording.

**1. An observed tool call.** The scripted model requests `check_tour_date` with `event_date=2027-05-12`, `start=2027-05-10` and `end=2027-05-12`. The SDK runs the Python function, which returns true because the trip includes its last day. Your evidence is the *call with its arguments* and the *returned value*. Seeing a tool in an agent's list tells you it was available. Applied to Dunlin, the same calculation could show that 4 June falls inside the trip. The museum notices supply the opening hours.

**2. A supported answer.** “The galleries are closed at 11 am on Friday 4 June 2027. The museum's Lantern Day notice says they close all day (B).” Source A gives the regular Friday schedule. Source B explicitly covers this holiday.

**3. An honest answer with less evidence.** “The regular Friday timetable lists 10 am to 4 pm (A). I couldn't verify whether the museum will open at 11 am on Lantern Day, 4 June.” A citation to A still supports the regular timetable. Checking whether that citation covers the holiday takes a reader looking at the actual notice.

**4. A follow-up with context.** With just “What about the next day?”, a fresh run needs the earlier place and date. Here is an example of the messages for the Dunlin follow-up. Use *your* displayed reply in the third row.

| Role | Content |
| --- | --- |
| user | My trip is to Dunlin from 4 to 5 June 2027. |
| user | Can we visit the Dunlin Paper Museum at 11 am on the first day? |
| assistant | The regular Friday timetable lists 10 am to 4 pm (A). I couldn't verify whether the museum will open at 11 am on Lantern Day, 4 June. |
| user | What about the next day? |

The profile anchors “first day” to 4 June. The first question supplies the museum and time. Together they make the follow-up about Saturday 5 June at 11 am. With only A, the usual Saturday timetable includes 11 am. You would still need the dated notice to confirm that weekend's hours. If you reopen B, you can now tell the traveler that the galleries reopen at noon.

## Four completion checks

Give yourself one check for each action you can demonstrate independently. Revisit any row you missed and try again with the key closed.

| Can you show it? | If you got stuck |
| --- | --- |
| Point to the name, arguments and result of one executed tool call. | Rerun the tour example and follow the request into the Python result. |
| Give the holiday answer and point to the line covering the exact visit date. | Underline the date in B and compare it with the weekday in A. |
| Revise the answer when B disappears and name the remaining uncertainty. | Identify precisely what a link to A would support. |
| Reconstruct the follow-up input, including the displayed uncertain reply, and explain the fresh run. | In the history exercise, compare the roles and contents passed to the two runs. |
