- should I just find best answer, agent or otherwise (see 67207)
  - if a customer answeres their own question, go with it, and also provide a summary
  - maybe *always* use a summary of the resolution (including steps to resolve)
- assumption at stage5, if the answer (from stage 3) is not actually correct, all bets are off
- lots of shit in messages, e.g: 67207. "Get Outlook for Android", "Andy Huth\nDigital Multimedia Instructor\nHFM Career & Tech Center"
- find a way to dump what is being sent to LLM. e.g: 60752. Check tokens are right.

- For approach B/D, "platinum" doesn't make sense, because the inputs and outputs *are different*.
    - Need two different platinum stores (raw, summarised)

- Filter out "I have refunded your SWB Audio App" tickets automatically
- Filter out ALL answers < N (50? 80?) characters. They provide no real value.
    - Find out what percentage of the current used training set meets this criteria

Approach E
- Turn this into a reusable pipeline (inference is going to need it)

- Look at:
    - Mailgun Talon (Python): The gold standard for this. It removes both quoted replies and signatures in one go.
    - email_signature_remover (pairs nicely with the above): Uses email_reply_parser + spaCy/NLTK to catch signatures that Talon misses. Reported >95% accuracy on typical customer emails
    

- remove pii
    - Microsoft Presidio (open-source, recommended): Combines regex + spaCy NER + custom recognizers. Extremely reliable for support tickets. You get an Analyzer → Anonymizer pipeline.
    - Best practice: Redact at ingestion (before storing or training) and replace with consistent placeholders like [EMAIL_1], [ACCOUNT_123]. This keeps context for the LLM without leaking real data.

- drop stopwords
- combine subject + body

- english only
- use the plain text only (no html)
- Prioritize quality scoring: label tickets as high/medium/low before training, *using top ones only*. 
    - don't score the comment pick, score the question itself

- Use LLMs with structured prompts to identify the customer's main inquiry from the full ticket, focusing on phrases seeking information 
    - (e.g., "What/How/Can I..."). Output as a clean list or summary, filtering confirmations or agent replies.
    - Example prompt: "Extract questions from customer statements only: [transcript]".

- Summarise the question
    - Date/Time
    - Operating system, if known
    - Users problem, clearly stated
    - Users want, clearly stated
    - from grok: “Extract only the customer’s core question or issue from the following support ticket text. Remove all greetings, signatures, previous replies, and boilerplate. Output only the cleaned question:”"
    - NORMALIZATION: 
        - Strip extra whitespace: re.sub(r'\s+', ' ', text).strip()
        - Fix encoding, remove HTML remnants (BeautifulSoup if needed).
        - Lowercase only if your downstream model wants it.

- Find the solultion to the ticket. 
    - Clearly summarise the soloution as a whole, in the agents tone of voice
    - Provide clear and concise steps that a user could follow 



    