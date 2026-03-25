
- Remove duplicated system message from all training data?
- How do we deal with longer conversations, in approach A, given token limits?
- De dupe data. don't need many answers.jsonl files? or ... 
    - separate out training experiments from data preparation
    - answers.jsonl is dependent upon the model used to make the summaries and choose tickets. That's all. Each data name should reflect that (or put in folder)
- How do I specify a model to train on top of? i.e. something OTHER than meta-llama/Llama-3.1-8B-Instruct (A: --model)
- Strip HTML from all content used (stage 5? earlier?)
- Strip ALL address info from all content used (stage 2)
- Do I want to set assistant_only_loss=True in SFTConfig? or do I want the prompt as part of training?

# Features
- A ticket can have multiple questions, which then:
    - implies there may be multiple resolutions in the comments. We DONT handle this right now. Example 109222

- We are not downloading attachments. Would this help training and/or response.

- We do not account for when a user discovers their own mistake. Example 109250
- We don't strip PII from the data. Do we need to?

- Need a better chat interface to test with
