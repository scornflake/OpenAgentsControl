# Rework data model, now that I know more

Current problems:
- Data processing is tied to stage 2 extraction of tickets from zendesk, and the odd piece of code that'll "skip" tickets (I think stage 5? maybe 6?) if there's an empty "gold answer".
- Data preparation is not factored out to its own module/set of classes that can be reused during inference.
- Platinum grading doesn't take the different approach data formats into account properly (one is multi turn, the other summarizations only)

Refactoring Approach:
Provide a more sensible, concise, easier to understand workflow, split into the following logical parts:
1. Ticket filtering and grading
2. Up front usage of platinum store to exclude some tickets and provide human curated gold answers (aka: platinum answers) 
2b. Creation of sft training/test/validation sets that uses the platinum store
3. A final output that can be ingested by either training, or realtime inference, using one codebase

Tasks and Guidance:
Create a new Fitlering and Grading stage (replaces stage 2):
- Split data preparation out to it's own set of classes so that a single ticket (in realtime) can also run through all extraction + filtering + sharegpt preparation, to produce a single sharegpt output.
This stage needs to include:
    - the following filter/normalization should be done for each comment, in this order:
        - for filtering of signatures/indented replies/**follow me** footers/addresses from comments, consider:
            - Mailgun Talon (Python): The gold standard for this. It removes both quoted replies and signatures in one go.
            - email_signature_remover (pairs nicely with the above): Uses email_reply_parser + spaCy/NLTK to catch signatures that Talon misses. Reported >95% accuracy on typical customer emails
        - then, if further filtering is required of the raw zendesk ticket, extraction of key data only (we do this now using zendesk_body_strip.yaml and stage 2 filtering)
            - our output data should include just a subset of what we need to do later stages
            - using comments ONLY to form the entire conversation (don't fall back to ticket description)
        - removal of pii
            - Microsoft Presidio (open-source, recommended): Combines regex + spaCy NER + custom recognizers. Extremely reliable for support tickets. You get an Analyzer → Anonymizer pipeline.
            - Best practice: Redact at ingestion (before storing or training) and replace with consistent placeholders like [EMAIL_1], [ACCOUNT_123]. This keeps context for the LLM without leaking real data.
        - normalization
            - combine subject, and main body (first comment, index 0) into a single message. 
            - remove html (beautifulsoup)
    - hint: references to comment[0] or comment past this line indicate references to filtered, normalized comments
    - selection of the gold comment index
      - the gold comment is the one that marks the ticket as answered. it can be from an agent (more common) or the user.
      - the comment should be taken from the filtered/normalized comments
      - Read /config/prompts/select_answer_system.txt and review so that is concise, accurate for the production of JSON output (given LLM based summarization requirements). Also check to see if it can be simplified and still achieve the same goals (goals in this refactor override what the existing select_answer_system.txt does) 
    - summarization of content using an LLM:
        - The summarization of the user question (comment 0) should take into account the ticket subject line as well as comment[0].  
            - only if approach=summarize
                - in the appropriate voice (user vs agent). 
                - ticket question (comment 0) summarization: 
                    - use the users voice
                    - Use LLMs with structured prompts to identify the customer's main inquiry from comment[0], focusing on phrases seeking information: 
                        - (e.g., "What/How/Can I..."). Output as a clean list or summary. extract only the customer’s core question or issue from the following support ticket text. Remove all greetings, signatures, previous replies, and boilerplate. Output only the cleaned question.
                        - Example prompt: "Extract questions from customer statements only: [transcript]".
            - ticket answer summarization:
                - only if approach=summarize
                - Clearly summarise the solution as a whole, in the agents tone of voice
                - Provide clear and concise steps that a user could follow 
        - grading of the ticket question (comment[0]) quality (by the LLM as part of this stage). This is a new metric. It is intended to provide an idea of the quality of the question, so that we can attempt to train on higher quality questions. 
            - always do this, regardless of approach
            - 3 tiers + confidence (high|med|low + confidence: high|low) to down-weight uncertain highs.
    - remove "product identification" from /config/prompts/select_answer_system.txt - it's not used.
    - We need to have an option to drop tickets whose gold comment is less than 50 chars. In testing I found most of these tickets to hold no real value. This option should be on by default.

Regarding dataset configuration:
Reduce "approaches" to just two, and rename them:
    - Keep C/D, remove A/B
    - MultiTurn. Replaces 'C'. Use keyword 'multi-turn'
    - Summarized. Replaces 'D'. Use keyword 'summarize'
    - The aim is to use sharegpt formatted sft input only. No longer will the codebase support "text blob" based inputs for training.
    - have a configuration.yaml  (instead of answer_selection.yaml). migrate old -> new, delete old.
        - add an 'approach' field here
        - this means "this dataset, produces data intended for consumption, using the specified approach"

Platinum Store:
    - Adjust the platinum store so that there are two stores. One per approach (see below).
    - Each store is responsible for one "approach" type of tickets. 
    - The platinum editor will edit/show one store at a time.
    - This is determined by the approach field in the dataset configuration file 

The output of data filter/preparation stage should produce sharegpt.jsonl directly. No need for an intermediate answers.jsonl.

Thus for the current stage 5 (which might have a different number after this refactor) - it need only perform a split, rather than any formatting/processing. 
- select only tickets allowed by the platinum store (e.g: apply exclusions)
- still keep the options for --answered-only
- add option to pick by 'quality' as well (choose higher quality ticket questions to train on). I guess this means we need an option that lets the user say "train on only 'medium' or above". Default should be "medium".
- use the platinum store to replace gold answers where platinum provides them
- If there is **anything** formatting wise; filtering wise; or anything else that massages or changes data from answers->sft's, this needs to be migrated up to the reusable 'filtering and grading' stage.


When creating the plan:
- Do all of this on a new branch, called ingest-refactor
- Consider if this works needs to be split into multiple plans. It's somewhat involved and I'l like to proceed in nice, tested, working parts.
- No need to keep backward compatibility. We'll delete and retrain everything.
