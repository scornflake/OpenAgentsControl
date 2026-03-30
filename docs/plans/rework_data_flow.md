# Rework data model, now that I know more

Current problems:
- Data processing is tied to stage 2 extraction of tickets from zendesk, and the odd piece of code that'll "skip" tickets (I think stage 5? maybe 6?) if there's an empty "gold answer".
- Data preparation is not factored out to its own module/set of classes that can be reused during inference.

Goals:
- Split data preparation out to it's own set of classes so that all extraction from a ticket (original zendesk ticket) can be done. This needs to include:
    - removal of pii
        - Microsoft Presidio (open-source, recommended): Combines regex + spaCy NER + custom recognizers. Extremely reliable for support tickets. You get an Analyzer → Anonymizer pipeline.
        - Best practice: Redact at ingestion (before storing or training) and replace with consistent placeholders like [EMAIL_1], [ACCOUNT_123]. This keeps context for the LLM without leaking real data.
    - filtering of signatures/indented replies/**follow me** footers/addresses from comments
        - Mailgun Talon (Python): The gold standard for this. It removes both quoted replies and signatures in one go.
        - email_signature_remover (pairs nicely with the above): Uses email_reply_parser + spaCy/NLTK to catch signatures that Talon misses. Reported >95% accuracy on typical customer emails
    
    - extraction of key data only (we do this now using zendesk_body_strip.yaml and stage 2 filtering)
        - our output data should include just a subset of what we need
        - using comments ONLY to form the entire conversaion (don't fall back to ticket description)
    - selection of the gold comment index
    - summarization of content using an LLM, in the appropriate voice (user vs agent)
    
- Reduce "approaches" to just two, and rename them:
    - Keep C/D, remove A/B
    - MultiTurn. Replaces 'C'. Use keyword 'multi-turn'
    - Summarized. Replaces 'D'. Use keyword 'summarize'
    - The aim is to use sharegpt formatted sft input only. No longer will the codebase support
