This is a follow on from changes made during the processing of 'plan to implement.md'
It follows on the results in: o4_noise_traction_change_1.md.

The goal is to update the extract noise script, tweak it, so that it's more accurate (without loosing/breaking existing functionality)


# conv_id

still requires work.

The extracted payload contains things like:
- Ticket 100287:
````
Subject: Tech support for iShowU Instant Order #840836

Hi Support team,


We have received a support request from one of your buyers, please can you assist them with query described below


Buyer query:
````
- Ticket 105471:
the extracted payload is **only**:
```
Michelle
```

this is wrong.
The match contains:

```
Subject: Tech issue iShowU Instant Order #53437918

Hi Support team,


We have received a support request from one of your buyers, please can you assist them with query described below


Buyer query:
````

but **also containers** the actual customer response of:
````
Buyer email: butterflyfromvenus@gmail.com
Order number: 53437918
Product name: iShowU Instant


Kind regards, 


Michelle
 
````

Rework this logic so that:
- match on: 
  - Subject: *
  - "We have received a support request from one of your buyers" appearing after that
  - "Buyer query:" following that.
- extract:
  - everything after "Buyer query:"
  - ignoring: Conversation ID: <guid thing here>

# paddle_forward

good, but the users question does not need to include the "----------------------------------------------
" part

There is additional processing required.
- Tickets with: "Paddle Bot: Hi, I'm Kino, your virtual assistant" - these should **all be dropped**. They are not going to be useful for training.

Anything hitting the "FALLBACK" state during processing of paddle_forward, should be dropped.
In the next report, we need to know exactly how many hit this state and all of their ticket numbers.




