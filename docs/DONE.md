# Completed (from TODO)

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
    - [x] use those in stage 3 to configure the openapi class/service. Adjust the associated stage 3 config files (in /data/processed/<model name>)
    - [x] use those in stage 10 as well, so that there's one common place to grab openai compatible servers from

~~- Remove duplicated system message from all training data?~~

- [x] - How do I specify a model to train on top of? i.e. something OTHER than meta-llama/Llama-3.1-8B-Instruct (A: --model)
- [x] - Strip HTML from all content used (stage 5? earlier?)

### "Features"

- [x] - Need a better chat interface to test with
