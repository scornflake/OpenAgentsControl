- Sanitize naming during stage 3
    - currently when an experiment is run first time, config/answer_selection.yaml is copied to the experiment folder as some other name
    - find all the copies, of files, to the experiment folder and what the source / destination file names are
    - put together a plan to make this more consistent (don't change the destination names!)
- Reorganise data:
    - answers.jsonl is 'select-answers' specific (stage 3). Make separate folder for this. this means 'experiments' needs to be split into two.
        - 1) 'processed/<model name>' e.g: processed/qwen3.5. answers.jsonl should live in there. current config.yaml to make this work, plus other associated files of stage 3 should also go in there.
        - 2) 'experiments/<name>' e.g: 
        - implies that stage 4 should read from there
        - stage 5 should take data from one of these 'processed/<model name>' folders and split it in place, into same folder
        - stage 6 is training on that data, but using a *difrerent base model*. So stage 6 configuration and data should be in /data/experiments/<experiment name>.
            - it should continue to output artifacts, sft etc into the experiment folder
            - but it needs to read SOURCE data from some 'processed/<model name>'.
            - this means the experiment config.yaml needs:
                - processed/<model name> to use
                - actual model name to base the experiment on (e.g: meta-llama/Llama-3.1-8B-Instruct, qwen/qwen3.59b, etc)
                - other training params. epoch? precision? 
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
