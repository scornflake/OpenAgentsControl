# TODO

[x]- Remove SUPER long tickets:
    [x] - max token size
    [x] - system information logs (diagnostic logs)

- Strip should be a pipeline that can be called on a single ticket, to produce a NEW ticket all stripped.
  - it should be reusable and used in both stage 2, and also if we get a SINGLE ticket JSON from zendesk.  Then we can use the SAME stripping code so that inference works with same data.


- Train with Llama 6144. 
    - Does it answer better? (compare to the pic I sent john, it had the answer in it)
    - What's it's evaluation, using qwen3.5 as a judge?
    - How does 4096's evaluation compare, if we use gpt4o as a judge?


- Try hash based instead of temporal for Llama-a.
    - temporal will move v6 tickets to validation, and have barely any in training

- How do we deal with longer conversations, in approach A, given token limits?
- De dupe data. don't need many answers.jsonl files? or ... 
    - separate out training experiments from data preparation
    - answers.jsonl is dependent upon the model used to make the summaries and choose tickets. That's all. Each data name should reflect that (or put in folder)
- Strip ALL address info from all content used (stage 2)
- Do I want to set assistant_only_loss=True in SFTConfig? or do I want the prompt as part of training?

# "Features"
- Some tickets are just too long
- A ticket can have multiple questions, which then:
    - implies there may be multiple resolutions in the comments. We DONT handle this right now. Example 109222
- We are not downloading attachments. Would this help training and/or response? See [extract_attachments_info.md](future/extract_attachments_info.md).
- We do not account for when a user discovers their own mistake. Example 109250
- We don't strip PII from the data. Do we need to?
