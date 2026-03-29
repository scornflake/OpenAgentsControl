# TODO
- Future, tool use:
  - refunds are common, could we do those auto?
  - looking up codes
  - looking up purchase history of customer to see what products they have (and if any sale made recently)
  
- If get subject "Support for iShowU Instant [SWB Alert]" with comments[0] having ====================================
APP AND LICENSING DETAILS
====================================
  - then respond with "more info" (the 'macro')

- Strip ALL PII info from all content used (stage 2)

- Platinum editor (or maybe web ui), add a search function (keywords) so I can look for specific text and try to find tickets with it.
  - reason, do something in web ui, and get dumb result. I want to know if there's a ticket being used for training that mentions it.

- Web UI - ability to type one question and see it in 1/2/3 models at once.

- In answwers.json, the "llm_response" can be dropped from the jsonl if it was parsed ok. I feel like it's a carry over from when we were NOT producing json.
  - in fact; it might be more reasonable to drop the field entirely. If we can't parse a response, that's something that goes into an error log that we look at separately.

- During creation of data in stage 3 (llm scoring and ticket summarization), have the LLM perform summarization in the style of the content being summarised. "be the user" when summarizing their text, and "be the agent" when summarizing the response. 
    - The idea is to reword the request, not describe it from an outsiders persspective
    - The idea is to capture the key questions (in the users request)
    - For the users request, it would be great to identify the product they are using. It should be one of iShowU, iShowU Instant, iShowU v6, iShowU Studio 2, SWB Audio App.
    - Questions relating to SWB Audio Capture are either related to SWB Audio App or iShowu Instant.  

- Strip should be a pipeline that can be called on a single ticket, to produce a NEW ticket all stripped.
  - it should be reusable and used in both stage 2, and also if we get a SINGLE ticket JSON from zendesk.  Then we can use the SAME stripping code so that inference works with same data.

- Train with Llama 6144. 
    - Does it answer better? (compare to the pic I sent john, it had the answer in it)
    - What's it's evaluation, using qwen3.5 as a judge?
    - How does 4096's evaluation compare, if we use gpt4o as a judge?

- Try hash based instead of temporal for Llama-C.
    - temporal will move v6 tickets to validation, and have barely any in training

- How do we deal with longer conversations, in approach A, given token limits?
  
- De dupe data. don't need many answers.jsonl files? or ... 
    - answers.jsonl is dependent upon the model used to make the summaries and choose tickets. That's all. Each data name should reflect that (or put in folder)
- Do I want to set assistant_only_loss=True in SFTConfig? or do I want the prompt as part of training?

# "Features"
- Some tickets are just too long
- A ticket can have multiple questions, which then:
    - implies there may be multiple resolutions in the comments. We DONT handle this right now. Example 109222
- We are not downloading attachments. Would this help training and/or response? See [extract_attachments_info.md](future/extract_attachments_info.md).
- We do not account for when a user discovers their own mistake. Example 109250
