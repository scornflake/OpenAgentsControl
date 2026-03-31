# Completed (from TODO)

## 01/04/2026

[x] - Strip ALL PII info from all content used (stage 2)

[x] - During creation of data in stage 3 (llm scoring and ticket summarization), have the LLM perform summarization in the style of the content being summarised. "be the user" when summarizing their text, and "be the agent" when summarizing the response. 
    [x] - The idea is to reword the request, not describe it from an outsiders persspective
    [x] - The idea is to capture the key questions (in the users request)
    [x] ~~- For the users request, it would be great to identify the product they are using. It should be one of iShowU, iShowU Instant, iShowU v6, iShowU Studio 2, SWB Audio App.~~
    [x] - Questions relating to SWB Audio Capture are either related to SWB Audio App or iShowu Instant.  

[x] - Strip should be a pipeline that can be called on a single ticket, to produce a NEW ticket all stripped.
  [x] - it should be reusable and used in both stage 2, and also if we get a SINGLE ticket JSON from zendesk.  Then we can use the SAME stripping code so that inference works with same data.

## 29/03/2026

[x]- Remove SUPER long tickets:
    [x] - max token size
    [x] - system information logs (diagnostic logs)

    [x] - separate out training experiments from data preparation

## 28/03/2026

- Remove SUPER long tickets:
    - [x] - crash logs

- Idea of creating conversation, read originally @ unsloth while reading about multiple turn training
  - [x] - make "pairs". [user] ticket desc -> [assist] comment 1. [user] comment 2 -> [assist] comment 3.
  - [x] - how to make them dependent on the ticket number tho, so there's something about context chain?

- [x] - need to create sft's with answer=true only (stage 5... --split termporal --approach A --answered-only)

- [x] Factor out all OpenAI compatible LLM endpoints to a single file
    - [x] named endpoints, e.g: windows-qwen3.5-9
    - [x] use those in stage 3 to configure the openapi class/service. Adjust the associated stage 3 config files (in /data/datasets/<model name>)
    - [x] use those in stage 10 as well, so that there's one common place to grab openai compatible servers from

~~- Remove duplicated system message from all training data?~~

- [x] - How do I specify a model to train on top of? i.e. something OTHER than meta-llama/Llama-3.1-8B-Instruct (A: --model)
- [x] - Strip HTML from all content used (stage 5? earlier?)

### "Features"

- [x] - Need a better chat interface to test with
