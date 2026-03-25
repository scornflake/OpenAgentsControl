- Strip HTML from all content used (stage 5? earlier?)
- Strip ALL address info from all content used (stage 2)
- Remove duplicated system message from all training data?

- How do we deal with longer conversations, in approach A, given token limits?
- De dupe data. don't need many answers.jsonl? or ... 
    - separate out training experiments from data preparation

- A ticket can have multiple questions, which then:
    - implies there may be multiple resolutions in the comments. We DONT handle this right now. Example 109222

- We are not downloading attachments. Would this help training and/or response.

- We do not account for when a user discovers their own mistake. Example 109250
- We don't strip PII from the data. Do we need to?

- Need a better chat interface to test with
