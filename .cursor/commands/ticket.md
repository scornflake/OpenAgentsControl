# ticket

Assume the command payload is the users question.
Use experiment: baseline-qwen35-s.
tickets.ndjson: /Users/neil/development/ai/support-trainer/server/data/processed/tickets.ndjson
Use rule 00-ticket-data-knowledge-base.md to create a draft response answer to the question. 

Use the generated response to forumlate a draft response to the user.
The draft response should not reference any existing ticket IDs. 
The response should sound like I created it manually, in response to their question.

- The response should be polite.
- Do not "appologize" for the users problem at the beginning of your response. 
- Speak to the point. Don't elaborate on non related issues unless you can prove the issue is related to the users question.
- Do not make anything up. 
- Only use the output of 00-ticket-data-knowledge-base.md, don't invent or inject any guess.
- Never guess.
- Never reference existing ticket IDs in the draft response
- If you're not sure, your response should be: "Unable to generate an accurate response"

Always provide a draft response (even if it is "Unable to generate an accurate response", as mentioned above)

