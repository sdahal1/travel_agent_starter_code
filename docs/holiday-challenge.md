# Can we visit the Dunlin Paper Museum on Lantern Day?

A traveler will be in Dunlin from 4 to 5 June 2027. They ask, “Can we visit the paper museum at 11 am on the first day?” You have two notices from the museum. The town, museum, holiday and notices are fictional.

| Source | What the museum published |
| --- | --- |
| A · Regular timetable | “Friday and Saturday galleries are open from 10 am to 4 pm. We announce holiday changes separately.” |
| B · Lantern Day notice | “The galleries will close all day on Friday 4 June 2027 for Lantern Day. On Saturday 5 June they will reopen at noon and close at 3 pm.” |

Work from the lab folder with the Python environment active. You can do the whole exercise offline. Write down your answers before opening the key.

1. **Identify a tool call.** Run `python sdk_lab.py` with the supplied tour example. Record the tool name, date arguments and returned value from the run. Which part of the output shows that the SDK actually called Python? What could that calculation establish for the Dunlin trip, and what would still require a museum notice?
2. **Choose the applicable source.** Answer the traveler's 11 am question in one sentence. Include the visit date and source letter. Explain why the two notices lead to different expectations.
3. **Remove one piece of evidence.** Cover up Source B and keep it covered. Write the exact reply you would now show the traveler. You still have a source for regular hours. Which claim about the holiday can you support?
4. **Follow the conversation.** The traveler asks, “What about the next day?” Before running `python sdk_lab.py --history`, predict what a fresh run will know. Inspect the printed input lists. Using that pattern, write the list of messages you would send for the Dunlin follow-up. Include your exact reply from step 3. Which earlier message identifies the date meant by “the next day”? What could Source A alone tell the traveler about opening at 11 am that day?

Check your work against the [answer key and four completion checks](holiday-answer-key.md).
