- Remove SUPER long tickets:
    - max token size
    [x] - crash logs
    - system information logs (diagnostic logs)
    - sharegpt: https://unsloth.ai/docs/get-started/fine-tuning-llms-guide/datasets-guide

- Strip should be a pipeline that can be called on a single ticket, to produce a NEW ticket all stripped.
  - it should be reusable and used in both stage 2, and also if we get a SINGLE ticket JSON from zendesk.  Then we can use the SAME stripping code so that inference works with same data.

[x] - Idea of creating conversation, read originally @ unsloth while reading about multiple turn training
  [x] - make "pairs". [user] ticket desc -> [assist] comment 1. [user] comment 2 -> [assist] comment 3.
  [x] - how to make them dependent on the ticket number tho, so there's something about context chain?

[x] - need to create sft's with answer=true only (stage 5... --split termporal --approach A --answered-only)
- Train with Llama 6144. 
    - Does it answer better? (compare to the pic I sent john, it had the answer in it)
    - What's it's evaluation, using qwen3.5 as a judge?
    - How does 4096's evaluation compare, if we use gpt4o as a judge?


- Try hash based instead of temporal for Llama-a.
    - temporal will move v6 tickets to validation, and have barely any in training

- [x] Factor out all OpenAI compatible LLM endpoints to a single file
    - [x] named endpoints, e.g: windows-qwen3.5-9
    - [x] use those in stage 3 to configure the openapi class/service. Adjust the associated stage 3 config files (in /data/processed/<model name>)
    - [x] use those in stage 10 as well, so that there's one common place to grab openai compatible servers from

~~- Remove duplicated system message from all training data?~~
- How do we deal with longer conversations, in approach A, given token limits?
- De dupe data. don't need many answers.jsonl files? or ... 
    - separate out training experiments from data preparation
    - answers.jsonl is dependent upon the model used to make the summaries and choose tickets. That's all. Each data name should reflect that (or put in folder)
[x] - How do I specify a model to train on top of? i.e. something OTHER than meta-llama/Llama-3.1-8B-Instruct (A: --model)
[x] - Strip HTML from all content used (stage 5? earlier?)
- Strip ALL address info from all content used (stage 2)
- Do I want to set assistant_only_loss=True in SFTConfig? or do I want the prompt as part of training?

# "Features"
- Some tickets are just too long
- A ticket can have multiple questions, which then:
    - implies there may be multiple resolutions in the comments. We DONT handle this right now. Example 109222
- We are not downloading attachments. Would this help training and/or response? See [extract_attachments_info.md](future/extract_attachments_info.md).
- We do not account for when a user discovers their own mistake. Example 109250
- We don't strip PII from the data. Do we need to?
[x] - Need a better chat interface to test with
