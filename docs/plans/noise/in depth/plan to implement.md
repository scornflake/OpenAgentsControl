write a new plan the begins to add support for each of the types identified, such that this new stripping code can be added to stage 3

Each category will be handled differently:

# canned_cancel
these tickets should be ignored, entirely. They are just confirmations that a subscription was cancelled.

# bing_translate
the 'post' part contains **a lot** of noise that isn't being caught by the regex. Example of "post" that should also be included in the match: 

```
 ![]() x

English

Arabic Hebrew Polish
Bulgarian Hindi Portuguese
Catalan Hmong Daw Romanian
Chinese Simplified Hungarian Russian
Chinese Traditional Indonesian Slovak
Czech Italian Slovenian
Danish Japanese Spanish
Dutch Klingon Swedish
English Korean Thaiw
Estonian Latvian Turkish
Finnish Lithuanian Ukrainian
French Malay Urdu
German Maltese Vietnamese
Greek Norwegian Welsh
Haitian Creole Persian

 ![]()

  ![]() ![]() ![]()

TRANSLATE with ![]()

 COPY THE URL BELOW

  ![]()

  ![]() Back

EMBED THE SNIPPET BELOW IN YOUR SITE ![]()

Enable collaborative features and customize widget: Bing Webmaster Portal

Back
```
- conv_id: needs smarter handling. The actual payload is in between. e.g: for 100287, the actual payload is

```
Sarah Robbins
Yesterday 17:46


Hi thank you, upon reentering i still get this issue?
Thank you x




--
Buyer email: sezphoenix@gmail.com
Order number: 840836 
Product name:iShowU Instant


--

John
```

For 105471 the actual payload is:
```
Hi, I purchased this software to use on my macbook... when I updated it today, it just quits and I can no longer use. Is there a way to fix this or may I receive a refund if there is no fix?
Thanks


Buyer email: butterflyfromvenus@gmail.com
Order number: 53437918
Product name: iShowU Instant


Kind regards, 


Michelle
````

matching conv_id probably requires a multi phase approach. You can use the current matching to identify that this is a conv_id.
But you then need something based on the payload to extract the actual conversation. There may also be many parts.
Ticket 107687 has **three** separate conversations:

    - **Jliburd**Yesterday 04:25
    - **Jliburd** Feb 14 03:31
    - **Jliburd** Feb 11 09:40

# paddle_forward 

regarding the matches being used:
- "Paddle.com abides by" is almost always used when talking about a refund request. In this case the 'pre' is important because it's likely part of the users conversation.
- "Paddle acts as a reseller" is paddles way of saying "we dont know what is going on, lets ask someone that does". The 'pre' part contains Paddle appologizing to the user, typical corporate blah blah blah pointless speak. My gut feel is to drop it, even though examples like 60955 show it has **one** line of useful info (in this case: "I have checked on your order and it appears there has been a successful activation of your **iShowU Instant Advanced Features** license on 2020-03-26 22:35:09 with the email address cdawg80@yahoo.com. I understand you're getting an error code asking for a valid license.")

The processing requires further steps to get to the actual question from the user (which appears in post).

- Notes on ticket 60622:
  - The identified 'pre' is part of the paddle response. It's not picked up by the current regex for paddle_forward.
  - Prefixed with: "- Customer Email: <email here>" and "- Order Number: <order number here> | <url>"
  - The "forward part" begins with "* * *"
  - All of the actual forwarded payload appears to have leading and trailing "_" characters.
    - If those were stripped, the payload would begin after: "**Customer's message:**"
    - Similarly to conv_id processing, turns in that payload have prefixes like "**steve clark **Yesterday 17:48", and here is another example: "**steve clark **Yesterday 17:50"
  - The forward appears to end after: "![](https://paddle.s3.amazonaws.com/vendors/<further ticket specific path here>"
    - Also note: there is a trailing "* * *", followed by a signature, and:

      ````
      Paddle Support | London, UK | Paddle.net
    
      ----------------------------------------------
      ````

  - Then. **finally** follows the actual users question (payload) that we want. 

- Notes on ticket 60632:
    - Has the same pattern re pre, "* * *" surrounding the forwarded text, paddle trailer signature.
    - As with 60622 the users real quesiton is at the bottom of the payload. 
- Ticket 60662:
    - Same again. 'pre' is useless.
    - It's almost as if a solution could be to do a further match on the post for the forwarded content and paddle signature, then take the content after the "----------------------------------------------" as the users question.

the problem is the 'pre' part. 
In many cases it is pointless. In the cases where it is not, it contains paddles previous conversation with both the user, paddle and also the agent (shinywhitebox).

In the cases where 'pre' is short, I think the best strategy will be to log and drop the pre part and leave **just the users question**
In the cases where the 'pre' isn't short, it might be more sensible to drop the entire ticket from training, because it's clearly a complex ticket and there's no easy way to split out the turns into proper chatml at the filter stage.
Short would be the pre like in tickets: 60622, 60632, 61780.

# eol_boilerplate

All of these tickets can be dropped.

# paddle_footer

These appear to have overlap with paddle_forward.
Ticket 60744, 60807 and more.

It's a highly ineffective filter.
It strips out "This email is a service from Paddle.". 
- it does no processing on 'pre'. The processing requirs is duplicated/exactly the same as what is mentioned for paddle_forward. 
- 'post' contains just some kind of code (e.g: [Q5KDEX-G4M4]) which has no value in training.

It might be that this becomes totally irrelevant after paddle_forward is refactored.

# zendesk_merge

Current matching looks to be on:
- "was closed and merged into this request"

It needs to match more (both in pre and post). 
Examples:

- ticket 60657: 
  - pre: Request #60658 "The page that mentions iOS recor..."
  - post: 
````
. Last comment in request #60658:

This is a follow-up to your previous request #60341 "Question about iShowU Instant
````
- ticket 60856:
  - pre: Request #60857 "ST200031626 : Unable to Activate..."
  - post: 
```
. Last comment in request #60857:
```
- ticket 61031:
  - pre: Request #61034 "SWB-A1D4-C638-5583-6123-38F7-C23..." 
  - post: 
```
. Last comment in request #61034:
```

# swb_aleret

all of these tickets can be dropped.

# stripe_notif

All of these tickets can be dropped.

# crash_trace

All of these tickets can be dropped.

# paddle_bot

All of these tickets can be dropped.

# paddle_order_fwd

All of these tickets can be dropped.






