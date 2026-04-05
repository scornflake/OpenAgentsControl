# Noise Analysis (Resolved with Payloads): openai-4o/chatml.jsonl
## Summary
Scanned 3635 rows for large text blocks that don't contribute to conversation quality.
| Category | Count | Notes |
|---|---|---|
| Paddle Reseller Emails | 99 | Forwarded buyer inquiries with boilerplate |
| SWB Alert + Machine Info | 29 | System report dumps from apps |
| Crash Exception Traces | 15 | User-pasted crash dialogs |
| Paddle Bot Conversations | 12 | Reseller chatbot transcripts |

Total noise instances: **~155** (some rows have multiple categories)
---
## Category 1: Paddle Reseller Email Forwards
**Count: 99 rows** (27% of dataset)
### Pattern
```
Subject: Request regarding order NNNNNNN

Hi [Name],

Thank you for your inquiry.

Paddle acts as a reseller of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will follow up shortly.
...
```
### Why Noise
- Contains Paddle's boilerplate forwarding text
- Includes full chatbot transcripts (Paddle Bot: ...)
- Customer email/order info already in ticket metadata
- Adds no value to model training

### Resolved Instances with Payloads

#### ticket_id=60622, comment_idx=2
**Role:** user
**Preview (first 1200 chars):**
```
Jill Cuaresma, Jan 14, 20:40 GMT

Hi Steve,

Thanks for keeping in touch. Sorry to hear you've run into this issue.

Paddle acts as a reseller and payment gateway of this product so for your concern/question, please allow me to refer you directly to the seller (bcc'd) for further assistance. We have forwarded your e-mail to the seller and their support team will be delighted to help you! They will follow up shortly.

Just a quick note for the developer - Please assist Steve with the issue described below.

- Customer Email: steveclarkswfc@hotmail.com
- Order Number: 10119319 | https://vendors.paddle.com/orders/detail/10119319

* * *
_**Customer's message:**_

_**steve clark **Yesterday 17:48_
_This is a follow-up to your previous request #414197 "Re: Your iShowU Instant Pad..."_

_Hi the app seems to be recording my voice but won't play any sound on the play back?_
_the app is also no longer showing in my App Store purchases?_
_not sure what has happened can you look into it for me please_
_I purchased app in November_

_licence key below_
_A2D576FE-F6ADEA2D-26E34F07-D37354CC-DD68E6C4_

_best regards_
_Steve Clark_

_**steve clark **Yesterday 17:50_
_Hi this was my order_

_App no 
```
---

#### ticket_id=60662, comment_idx=6
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant Paddle.com Order

Charleen Gecoso, Jan 28, 20:11 GMT

Dear Victor,

Thanks for getting in touch. Apologies for any inconvenience caused.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the seller (bcc'd). We have forwarded your e-mail to the seller and their support team will be delighted to help you! They will follow up shortly.

Just a quick note for the developer - Please assist Victor with the issue described below.

- Customer Email: victorfrailing@gmail.com
- Order Number: 10834842

* * *
_Original Email:_

I seem to be having trouble with the camera on my imac since I installed Ishowu.
Vic

* * *

Charleen

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Victor Frailing, Jan 27, 18:41 GMT

I seem to be having trouble with the camera on my imac since I installed Ishowu.
Vic
```
---

#### ticket_id=60667, comment_idx=2
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant Paddle.com Order

Noel Bryan Sison, Jan 29, 12:39 GMT

Hi James,

Thank you for your email.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the seller (bcc'd). We have forwarded your e-mail to the seller and their support team will be delighted to help you! They will follow up shortly.

Just a quick note for the developer - Please assist James with the issue described below.

- Customer Email: james@vargaimaging.com
- Order Number: 11435811


* * *
_Original Email:_
_**James Higgins**Yesterday 21:37_
_I am having trouble with the screen capture size.  I am selecting area, confirming with show area, and the program continues to record the entire screen.  I have checked settings numerous times. _


_I owned the IshowU version for years without issues. _

* * *

Kind Regards,
Bryan

Paddle Support | London, UK | Paddle.net

----------------------------------------------

James Higgins, Jan 28, 21:37 GMT

I am having trouble with the screen capture size.  I am selecting area, confirming with show area, and the program continues to record the entire screen.  I have checked settings numerous times.
```
---

#### ticket_id=60744, comment_idx=2
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant Paddle.com Order

Ma Alyzza Mesia, Feb 18, 13:56 GMT

Hi Nigel,

Thank you for your email.

We're sorry to hear that some features are not woking.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the seller (bcc'd). I have forwarded your e-mail to their support team who will be better able to address this concern. They should follow up shortly.

Just a quick note for the developer - Please assist Nigel with the issue described below.

- Customer Email: info@whitedoor.co.nz
- Order Number: 11824150


* * *
_**Original Email:**_

**White Door**Today 04:47
Hi,
I have purchased the product - but the trial overlay continues to be on all the videos.
Can you please advise a fix.
Cheers,

Nigel.


* * *

Kind regards,
Lyzza

Paddle Support | London, UK | Paddle.net

----------------------------------------------

White Door, Feb 18, 04:47 GMT

Hi,


I have purchased the product - but the trial overlay continues to be on all the videos.



Can you please advise a fix.



Cheers,



Nigel.





 ![](https://help.paddle.com/attachments/token/BtrCLImGE6KYhhdqKY5acRxTH/?name=whitedoor_email5.jpg)


Nigel K
```
---

#### ticket_id=60771, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant Paddle.com Order

Ma Alyzza Mesia, Feb 25, 13:43 GMT

Hi there,

Thank you for your email.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the seller (bcc'd). I have forwarded your e-mail to their support team who will be better able to address this concern. They should follow up shortly.

Just a quick note for the developer - Please assist Portrait with the issue described below.

- Customer Email: portraittunes@gmail.com
- Order Number: 11924646


* * *
_**Original Email:**_

**Portrait XO**Yesterday 12:44
I'm having trouble unlocking this app...please help

 ![](https://help.paddle.com/attachments/token/w6d5fG78zsQ4TNTVoucbEQC1U/?name=Screenshot 2020-02-24 at 1.43.56 PM.png)


* * *

Lyzza

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Portrait XO, Feb 24, 12:44 GMT

I'm having trouble unlocking this app...please help
```
---

#### ticket_id=60807, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Contact form - Wondering how you're getting on with SDK 4.0.3

Camille Jean Jacobo, Mar 11, 00:05 GMT

Dearest Neil,

Thank you for your email.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the seller (bcc'd). I have forwarded your e-mail to their support team who will be better able to address this concern. They should follow up shortly.

Just a quick note for the developer - Please assist Neil with the issue described below.

- Customer Email: neil@shinywhitebox.com
- Order Number: 11702900

* * *
_**Original Email:**_

_**Neil Clayton **Yesterday 17:32_

_Hi all!_
_I've an outstandanding message in my dashboard (shinywhitebox ltd) that hasn't been answered in a few days... just wondering if I might please get an update on the state of SDK4 and upgrade of feature licenses? thank you!_

* * *
Have a marvelous day!

Sincerely,
Camille

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Neil Clayton, Mar 10, 17:32 GMT

Hi all!

I've an outstandanding message in my dashboard (shinywhitebox ltd) that hasn't been answered in a few days... just wondering if I might please get an u
```
---

#### ticket_id=60824, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant Paddle.com Order

Tom Gesim, Mar 17, 01:36 GMT

Hi Ryan,

Thank you for your email and we apologize if you have issues with the software.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the seller (bcc'd). I have forwarded your e-mail to their support team who will be better able to address this concern. They should follow up shortly.

Just a quick note for the developer - Please assist Ryan with the issue described below.

- Customer Email: ryan.devir@gmail.com
- Order Number: 12222187


* * *
_**Original Email:**_

**Ryan Devir **Friday 19:19
**_Hi,_**


**_I just purchased ishowu and I also downloaded the audio capture plug-in so that I can record in app audio/internal audio. I've installed it twice now and restarted my computer twice, but still when I open up ishowu it won't allow me to record that audio. Is there a way to fix this issue? Thank you for your time._**

**_Best,_**
**_Ryan_**


* * *


Regards,
Tom

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Ryan Devir, Mar 13, 19:19 GMT

Hi,


I just purchased ishowu and I also downloaded the a
```
---

#### ticket_id=60917, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant Paddle.com Order

Grace Mayo, Mar 27, 10:41 GMT

Hi Dr. Miguel,

Thanks for reaching out.

Sorry to know that you haven't received your activation email.

It also looks like the email doesn't have the download link.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the seller (Bcc'd).

I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Dr. Miguel with the issue described below.

- Customer Email: studiorechichisegreteria@gmail.com
- Order Number: 13393182

* * *
**Original Email:**

**Miguel Rechichi **Wednesday 17:09

I did not have code for activation of advanced function after purchase.

Could you send it to me?

regards

Studio Oculistico Dr. Miguel Rechichi

* * *


Kind Regards,
Grace

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Miguel Rechichi, Mar 25, 17:09 GMT



 ![](https://help.paddle.com/attachments/token/VOpNmDFzGZgJL0roYShriUVe3/?name=logostudio.jpg)







I did not have code for activation of advanced fu
```
---

#### ticket_id=60955, comment_idx=5
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant Advanced Features Paddle.com Order

Jill Cuaresma, Mar 30, 20:53 BST

Hi Charlie,

Thanks for getting in touch. I'm sorry to hear you've run into this issue.

I have checked on your order and it appears there has been a successful activation of your **iShowU Instant Advanced Features** license on 2020-03-26 22:35:09 with the email address cdawg80@yahoo.com. I understand you're getting an error code asking for a valid license.

Paddle acts as a reseller and payment gateway of this product so for this concern, please allow me to refer you directly to the seller (bcc'd). I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Charlie with the issue described below.

- Customer Email: cdawg80@yahoo.com
- Order Number: 13435661


* * *
_**Original Email:**_

_**Charlie Ray **Friday 03:09_
_Hi I keep getting a error stating a valid license code is required. I had a version of IShowU instant on my new Mac but it would not capture from the screen. I would give me a gray matte over the area that I was trying to capture. So I purchased
```
---

#### ticket_id=61046, comment_idx=2
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Finish your iShowU Instant (+ Advanced Features) and iShowU Studio 2 purchase...

Gemma De Mesa, Apr 7, 14:05 BST

Hi Russell,

Thank you for your email.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the seller who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Russell with the issue described below.

- Customer Email: 1russellanderson@gmail.com
- Order Number:


* * *
_**Original Email:**_

**Russell Anderson**Saturday 20:58
I have over a terabyte of space on my Mac And have done all of the updates but it tops out with the Sierra operating system. Can mine system run the full ‘package’ that you offer? That was the only reason I backed out...


Russell Anderson
803-387-9451
1russellanderson@gmail.com
SCillusions.com

Kind Regards,
Gemma

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Russell Anderson, Apr 4, 20:58 BST

I have over a terabyte of space on my Mac And have done all of the updates but it tops out with the Sie
```
---

#### ticket_id=61144, comment_idx=10
**Role:** user
**Preview (first 1200 chars):**
```
Subject: download app

Daryl Novela, Apr 17, 11:25 BST

Hi Gennaro,

Thank you for your email.

Sorry to hear about this. Upon checking here, the licenses have been activated on 15th Apr 2020. I have resent to your email the download link with the license key for your reference.

Paddle acts as a reseller of this product so for your questions, please allow me to refer you directly to the seller who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Gennaro with the issue described below.

- Customer Email: accordionacademy@talktalk.net
- Order Number: 13853269 and 13909358

* * *
_**Original Email:**_
_**Gennaro FiondellaYesterday 17:00**_
_**Dear Gemma,**_


_**Thank you for email I am just a little puzzled Have both I have ‘ I show U’ and I show you instant are they both the same App software program if so I show U is not working and I paid $28 and $ 18 doe ‘I show U instant please  could you send me another Download for ‘ I shoe you’ as I cannot activate it to put in the pass work I have now macOS Catalina. Thank you I look forward to 
```
---

#### ticket_id=61275, comment_idx=0
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant Paddle.com Order

Noel Bryan Sison, Apr 30, 04:07 BST

Hi AJ,

Thank you for your email.

Sorry to hear that you had a hard time using the software.

Paddle acts as a reseller of this product so for this matter, please allow me to refer you directly to the seller who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist AJ with the issue described below.

- Customer Email: ajjenkinsmusic@gmail.com
- Order Number: 14267032


* * *
_**Original Email:**_
**AJ Jenkins**Yesterday 06:37
Your software does not work for me. Tried many YouTube videos and even instructions on your site. The software would not pick up audio from the software. I like a refund please.

* * *

Bryan

Paddle Support | London, UK | Paddle.net

----------------------------------------------

AJ Jenkins, Apr 29, 06:37 BST

Your software does not work for me. Tried many YouTube videos and even instructions on your site. The software would not pick up audio from the software. I like a refund please.
```
---

#### ticket_id=61432, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: RE: Your Instant + Advanced Features Paddle.com Order POR233007-2 / PON2927822

Noel Bryan Sison, May 22, 2020, 5:13:37 AM GMT 1

Hi there,

Thank you for your email.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the seller who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist the customer with the issue described below.

- Customer Email: enterprise.accounts@qbsd.co.uk


* * *
_**Original Email:**_
**QBSD Enterprise Accounts**Yesterday 14:41
Hi Team
Is there anything to renew or upgrade on this license? Customer is asking for a quote
Many thanks,
Evelina

![](https://help.paddle.com/attachments/token/TFfMFSPS9mqvXwd8V8yfUzNrh/?name=image001.png)

**Evelina Plonyte**

![](https://help.paddle.com/attachments/token/NVEYOv86Xuw4gGvoUsBHIYr6A/?name=image002.png)

![](https://help.paddle.com/attachments/token/V8BtRgr2h79Ivu6E1dBO1Qe1x/?name=image003.png)

![](https://help.paddle.com/attachments/token/bWVym0Q4zO3Ziya7jsP2lBwvw/?name=image004.png)

![](https://help.paddle.com/
```
---

#### ticket_id=61446, comment_idx=2
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your Instant + Advanced Features Paddle.com Order

Sarah Jane Alcoseba, May 26, 2020, 11:29:47 AM GMT 1

Hi Kelly,

Thank you for your email.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the seller who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Kelly with the issue described below.

- Customer Email: kellywilloughby87@gmail.com
- Order Number: 14865152 / 14809899

* * *
_**Original Email:**_
**Kelly Willoughby**Saturday 23:32
This is the third (3rd) iShowU app that I've purchased since Thursday of last week.
Neither of the first 2 License numbers allowed me to open and use them! I've
had no communications from you since last Thursday. I have projects that I need to
 finish! So today I purchased the iShowU Advanced Featured version.It is recording
a video that deliberately cannot be viewed as the clear image  recorded! As I previously
stated I've owned and worked with iShowU since 2016 or 2017 and was very satisfied
with it.PLEASE HELP ME TO ACTIVATE this app
```
---

#### ticket_id=61455, comment_idx=2
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your Instant + Advanced Features Paddle.com Order

Garri Luz, May 26, 2020, 11:49:53 PM GMT 1

Hi Joshua,

Thank you for reverting back to us.

Paddle acts as a reseller of this product so for this question, please allow us to refer you directly to the seller who is bcc'd here. We have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Joshua with the issue described below.

- Customer Email: josh.k.martin@gmail.com
- Order Number: 14808864


* * *
_**Original Email:**_

I was purchasing this software for my wife's use and I opened it in my user profile on our MAC. When my wife logged in, the software asked for activation key again and it won't accept my key. Is this because I did this on my user account already? If so I would like to have my license moved to my wife's user account. I still want the software just don't need 2 licences. Please advise and assist.

_I opened the software on my user account and it works. When I tried to open it in my wife's user account it asked for the product key again. When I insert my info email and key it says th
```
---

#### ticket_id=61463, comment_idx=3
**Role:** user
**Preview (first 1200 chars):**
```
Noel Bryan Sison, Jun 6, 2020, 1:51:42 AM GMT 1

Dear Partner,

Please see the email that we sent to you previously:
====================================================================
**Noel Bryan Sison**May 22 05:13(assign)
Hi there,

Thank you for your email.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the seller who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist the customer with the issue described below.

- Customer Email: enterprise.accounts@qbsd.co.uk


* * *
_**Original Email:**_
**QBSD Enterprise Accounts**Yesterday 14:41
Hi Team
Is there anything to renew or upgrade on this license? Customer is asking for a quote
Many thanks,
Evelina

![](https://help.paddle.com/attachments/token/TFfMFSPS9mqvXwd8V8yfUzNrh/?name=image001.png)

**Evelina Plonyte**

![](https://help.paddle.com/attachments/token/NVEYOv86Xuw4gGvoUsBHIYr6A/?name=image002.png)

![](https://help.paddle.com/attachments/token/V8BtRgr2h79Ivu6E1dBO1Qe1x/?name=image003.png)

![](https://help.paddle.com/attac
```
---

#### ticket_id=61491, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant (+ Advanced Features) and iShowU Studio 2 Paddle.com Order

Maridom Berdon, Jun 4, 2020, 9:05:44 AM GMT 1

Hi Allyssa,

Thank you for your email.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Allyssa with the issue described below.

- Customer Email: allyssa@jonescnc.com
- Order Number: 15078977


* * *
_**Original Email:**_

**Allyssa Jones**Tuesday 01:46
The download button is missing from my advanced features purchase page.


**Allyssa Jones**Yesterday 21:22
Hello!

I appreciate the quick response! I am a little confused- I was asking about iShowU Instant advanced features, which has a different license key. You sent me the link and key for iShowU Studio 2. Screenshots of each product with license key are
 ![](https://help.paddle.com/attachments/token/iWEbTci2A4ae31GU4DzCTEAOd/?name=Instant.png) ![](https://help.paddle.com/attachments/token/Bi67Kz4cRHdSxcwOYqM5Hz5oS/?name=Studio 2.png)
```
---

#### ticket_id=61494, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant Advanced Features Paddle.com Order

Charleen Gecoso, Jun 4, 2020, 6:00:10 PM GMT 1

Hi Daniel,

Thanks for getting in touch.

I've looked into this for you and it appears you were able to activate the license.

I'm sorry to learn about the issue you are having with Facetime. Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Daniel with the issue described below.

- Customer Email: daniel.bertolino@vialemonde.qc.ca
- Order Number: 15093906

* * *
_**Original Email:**_

I can not activate the licence!!!!


> Le 2 juin 2020 à 13:09, Paddle <help@paddle.com> a écrit :
>
> 5B901FE0-1C70BEBD-FF51DC32-C299D07F-6212B627


I have just tried with FaceTime it is not working.
For daniel.bertolino@vialemonde.qc.ca

Any advice?

* * *

Kind Regards,
Charleen

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Daniel Bertolino, Jun 2, 2020, 6:58:01 PM GMT 1

I can not a
```
---

#### ticket_id=61506, comment_idx=4
**Role:** user
**Preview (first 1200 chars):**
```
Subject: can't remove watermark

Camille Jean, Jun 8, 2020, 12:09:25 AM GMT 1

Dearest Qinglin,

Thank you for your email. We are hoping that you're doing fine despite the global situation.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Qinglin with the issue described below.

- Customer Email: hqlin2012@163.com
- Order Number: 14144451

* * *
_**Original Email:**_

_**HQLin **Saturday 02:21_

 _![](https://mail-online.nosdn.127.net/smad65d70f52ecda09f8c3746745b99d70.jpg)_ _HQLin_
_hqlin2012@163.com_

_签名由 网易邮箱大师 定制_

_I have purchased Advanced Features ._

_can't remove watermark_

* * *
Have a marvelous day and stay safe!

Sincerely,
Camille

Paddle Support | London, UK | Paddle.net

----------------------------------------------

HQLin, Jun 6, 2020, 2:21:13 AM GMT 1





 ![](https://mail-online.nosdn.127.net/smad65d70f52ecda09f8c3746745b99d70.jpg)
HQLin

hqlin2012@163.com

签名由网易邮箱大师定制

 I have purchased Advanced Featu
```
---

#### ticket_id=61585, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your Instant + Advanced Features Paddle.com Order

Katrina Boticario, Jun 23, 2020, 11:55 PM GMT 1

Hi Dexter,

Thank you for getting in touch.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to their support team (bcc'd) who will be better able to assist you.

Just a quick note for the developer - please help Dexter with the issue described below.

- Customer Email: dexter25@msn.com
- Order Number: 15506201


* * *
**Customer's message:**

**Dexter Baptiste**
Yesterday 00:57
The basic key works, but the advance features key does not?


* * *

Kind Regards,
Katrina

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Dexter Baptiste, Jun 22, 2020, 12:57 AM GMT 1

The basic key works, but the advance features key does not?



Dexter Baptiste
```
---

#### ticket_id=61589, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: RE: Your iShowU Instant Paddle.com Order

Grace Mayo, Jun 24, 2020, 1:54 PM GMT 1

Hi Ivanix,

Thanks for your reply.

Paddle acts as a reseller of this product and we have limited technical knowledge about how this product works, please allow me to refer you directly to the seller who is Bcc'd here.

I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Ivanix with the issue described below.

- Customer Email: flipvan@hotmail.com
- Order Number: 5949272

* * *
**Original Email:**

**Ivanix F **Today 02:26

Hi, I need to install the software in macOS High Sierra 10.13.6

**Ivanix F **Today 08:35

Hi, yes it says that version needs a higher os version.

* * *

Kind Regards,
Grace

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Ivanix F, Jun 24, 2020, 8:35 AM GMT 1

Hi, yes it says that version needs a higher os version.


Ivan FERNANDEZ
```
---

#### ticket_id=61660, comment_idx=5
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant Paddle.com Order

Elie Tario, Jul 14, 2020, 12:46 AM GMT 1

Hi Michal,

Thank you for your email.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Michal with the issue described below.

- Customer Email: kekommi@yahoo.com
- Order Number: **16081639**

* * *
_**Original Email:**_

**Michal Strauss **Saturday 17:39
How do I record in video the internal mic of the computer?

* * *


Elie

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Michal Strauss, Jul 11, 2020, 5:39 PM GMT 1

How do I record in video the internal mic of the computer?
```
---

#### ticket_id=61688, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant (+ Advanced Features) and iShowU Studio 2 Paddle.com Order

Gemma De Mesa, Jul 19, 2020, 3:07 AM GMT 1

Hi BallAxX33,

Thank you for your email.

We have been experiencing an unusually high number of requests. I am sorry that it has taken longer than usual to respond to your concern.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist BallAxX33 with the issue described below.

- Customer Email: aschmotzer11@gmail.com
- Order Number: 16217533


* * *
_**Original Email:**_

**BallAxX33 XD**Thursday 19:33
Hello,

I am very frustrated and wanted some help, how do I reset back to the factory settings for this program?  When I first recorded I didn’t get any feedback or echo but now I can’t seem to capture audio on my computer without getting this horrible echo when I am playing a video to talk over.

I also paid for the Advanced version but when I attempt to access it keeps asking for additional mon
```
---

#### ticket_id=61733, comment_idx=2
**Role:** user
**Preview (first 1200 chars):**
```
Grace Mayo, Jul 30, 2020, 11:40 AM GMT 1

Hi Dave,

We appreciate your follow up message.

Sorry to hear that you haven't heard back yet from the seller.

I understand that you have decided to get a refund because the product did not work. Paddle acts as a reseller of this product and we have limited technical knowledge about how this product works and for this product, we also abide by the seller's refund policies.

The seller who's already looped in on this email thread (Bcc'd) will either contact you directly or respond to this email thread.

* * *
Hi Partner (shinywhitebox ltd),

We would appreciate a reply to Dave's query since July 23rd.

**Dave Kimble **Tuesday 07:34

Hi,
It's been a week and this hasn't been solved. I have a project with a time crunch so I had to use a different tool.

Can you please cancel my order ?

Thanks,
Dave

* * *
**Original email:**

**Charleen Gecoso Jul 23 23:15**

**Hi Dave,

Thanks for getting in touch.

We have been experiencing an unusually high number of requests. I am sorry that it has taken longer than usual to respond to your concern.

I'm sorry to learn about the issue you are having.

Paddle acts as a reseller of this product so for thi
```
---

#### ticket_id=61756, comment_idx=4
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Studio 2 Paddle.com Order

Katrina Boticario, Aug 2, 2020, 10:07 PM GMT 1

Hi Rachel,

Thank you for getting in touch.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to their support team (bcc'd) who will be better able to assist you.

Just a quick note for the developer - please help Rachel with the issue described below.

- Customer Email: rachel_bruce@hotmail.co.uk
- Order Number: 16565158


* * *
**Customer's message:**

**Rachel Bruce**
Friday 15:01
Hi there

I downloaded this as I needed to export pro res 422, not settings however let me change the frame rate which I need to be 25 rather than 30. I will have to use the ishowu instant instead so I have deactivated my license for studio2.

Am I able to get a refund on this product as I cannot use it? I exported one video to test but it’s not going to be suitable for what I need it for.


* * *

Kind Regards,
Katrina

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Rachel Bruce, Jul 31, 2020, 3:01 PM GMT 1

Hi there



I downloaded this as I needed to export pro res 422, not settings however let me change th
```
---

#### ticket_id=61774, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Activating License

Katrina Boticario, Aug 8, 2020, 11:08 PM GMT 1

Hi Eli,

Thank you for getting back to us, this is Katrina stepping in for June.

Please be reminded that you can use this key up to four (4) devices. Currently there's two successful activation for your iShowU Instant.

Paddle acts as a reseller of this product and we have limited technical knowledge about how this product works so for your last question, please allow me to refer you directly to their support team (bcc'd) who will be better able to assist you.

Just a quick note for the developer - please help Empyreanrule with the issue described below.

- Customer Email: empyreanrule@gmail.com
- Order Number: 729281


* * *
**Customer's message:**

**Empyreanrule**
Yesterday 02:44
Hi June,

What you said is interesting and leads to 2 questions:


> 1) How many devices can a license key be associated with?
>
>
> 2) How many devices is my license key currently associated with?
>
>
> 3) How do I self update which devices the key is associated with? I tend to upgrade my computers so it'll be great if I can do this myself.

* * *

Kind Regards,
Katrina

Paddle Support | London, UK | Paddle.net

-------------
```
---

#### ticket_id=61780, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant (+ Advanced Features) and iShowU Studio 2 Paddle.com Order

Michelle Berdon, Aug 10, 2020, 7:26 AM GMT 1

Hi Darren,

Thank you for your email.

I'm sorry to hear that you're having issues using the software and that we're not able to get back to you sooner. We are currently receiving a really high volume of customer requests.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Darren with the issue described below.

- Customer Email: darren_yan@icloud.com
- Order Number: 16742313


* * *
_**Original Email:**_

**Darren Yan **Friday 14:43
Hi:

It’s not working.  See video.

Please help.

Regards,
Darren

* * *

If there's anything else I can help you with, please let me know.

I hope you have a lovely day.

Kind regards,
Michelle

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Darren Yan, Aug 7, 2020, 2:43 PM GMT 1

 Hi:



It’s not working.  See video
```
---

#### ticket_id=61815, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant (+ Advanced Features) and iShowU Studio 2 Paddle.com Order

Jollie Eugenio, Aug 19, 2020, 7:35 AM GMT 1

Hi Randy,

Thank you for your email.

We have been experiencing an unusually high number of requests. I am sorry that it has taken longer than usual to respond to your concern.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Randy with the issue described below.

- Customer Email: randy.corpuz@umb.edu
- Order Number: 16943983


* * *
_**Original Email:**_

**Randy Corpuz **Sunday 02:10

I need the download link for the advanced features.

--
Randy Corpuz, Ph.D.
Assistant Professor
Department of Psychology and The Honors College
Director, The FINCH Lab
University of Massachusetts Boston
Office: M-4-262
P: 617.287.6369
UMB faculty webpage

* * *

Kind regards,
Jollie

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Randy Corpuz, Aug 16, 2020, 2:10 
```
---

#### ticket_id=61839, comment_idx=3
**Role:** user
**Preview (first 1200 chars):**
```
Subject: #17127903

Gemma De Mesa, Aug 26, 2020, 2:22 AM GMT 1

Hi Cristina,

Thank you for your email.

We have been experiencing an unusually high number of requests. I am sorry that it has taken longer than usual to respond to your concern.

my apologies as I have checked on the website it requires OS X 10.14.4 or later version. You can visit this link for reference.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Xtina with the issue described below.

- Customer Email: xtinaturner@hotmail.com
- Order Number: 1712790


* * *
_**Original Email:**_

**Xtina Turner**Saturday 19:47
Hello!

I’ve purchased for iShowU Instant but it isn’t valid for my computer System (I have Mac OS 10.13.6), so the application doesn’t work. Is there some earlier version for my Mac (a MacBook Pro from late 2011)?


I had bought another older version with licensing ten years ago (iShowU HD Pro) but I can’t install sound drivers, so I can’t recor
```
---

#### ticket_id=61952, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: No Sound In Youtube Upload

Jollie Eugenio, Sep 15, 2020, 4:39 GMT 1

Hi Kanina,

Thank you for your email.

I apologize for the delayed response as we have been experiencing an unusually high number of requests. I am sorry that it has taken longer than usual to respond to your concern and for the issue that you've encountered with your purchase.

Paddle acts as a reseller of this product and we have limited technical knowledge about how this product works, please allow me to refer you directly to the seller who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Kanina with the issue described below.

- Customer Email: kanina@mac.com
- Order Number: 17699170


* * *
_**Original Email:**_

**kanina@mac.com **Saturday 16:46

Hello.

I recently purchased IShowU.

The first video that I created had video, but when I uploaded it both to Vimeo and my learning management system, the audio track wasn't working, i.e. there was no sound.

This is a major problem.

Please advise on what needs to be done to adjust the settings to fix this.


```
---

#### ticket_id=62096, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant Advanced Features Paddle.com Order

Maridom Berdon, Oct 19, 2020, 4:09 GMT 1

Hi Gerard,

Thank you for your email.

We have been experiencing an unusually high number of requests. I am sorry that it has taken longer than usual to respond to your concern.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Gerard with the issue described below.

- Customer Email: glroche@gmail.com
- Order Number: 18144014


* * *
_**Original Email:**_
**Gerard Roche**Wednesday 08:18
I am looking at my Shiny White Box iShowYou Instant Advanced Features license key, but the download page for the app does not accept the number.  It’s very long and so I’ve tried several times with no luck.  I then tried retrieving my key to verify it and was sent a message from Paddle that I have NO order history with Shiny White Box.  This is ridiculous!
Gerard
```
---

#### ticket_id=63053, comment_idx=6
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Using Program

Garri Luz, Nov 7, 2020, 16:44 GMT

Dear Laurie,

Thank you for your email.

We have been experiencing an unusually high number of requests. I am sorry that it has taken longer than usual to respond to your concern.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Laurie with the issue described below.

- Customer Email: lkain@bcimedia.com
- Order Number: 19276825


* * *
_**Original Email:**_

Help!!! I deactivated the license and cannot reactivate it.

_I have a mac and your program is loaded on the  computer under my name and log in however, I need to allow another person on the same mac to access it without using my login. How do I do that? _


* * *

Kind Regards,
Garri

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Laurie Kain, Nov 5, 2020, 16:48 GMT

Hello,


I have a mac and your program is loaded on the  computer under my name and log in however, I 
```
---

#### ticket_id=63247, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Request regarding order 19128739

Hi Sabra,
Thank you for your inquiry.
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your request to their support team who will be better able to address this concern. They will follow up shortly.
Just a quick note for the developer - Please assist Sabra with the issue described below.

- Customer Email: jeff@sideroad.media
- Order Number: 19128739
- Request:The buyer would like a refund for the charge.
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with transaction details and simple issues.

Paddle Bot: 
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: 
refund

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?

Buyer: 
i didn't

Paddle Bot: I see. Sorry about that.

Paddle Bot: Where are you seeing a charge from us?
[Button]Credit card | Paypal

Buyer: 
Credit card

Paddle Bot: What's the 
last 4 digits of the card
 used for the order?

Buyer: 
1028

Paddle Bot: And the transac
```
---

#### ticket_id=63569, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant Paddle.com Order

Garri Luz, Nov 22, 2020, 21:48 GMT

Hi Gabriel,

Thank you for your email.

We have been experiencing an unusually high number of requests. I am sorry that it has taken longer than usual to respond to your concern.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Gabriel with the issue described below.

- Customer Email: gabecolors@gmail.com
- Order Number: 20066301


* * *
_**Original Email:**_

I really just bought this product because I was told it would get me the "SWB Audio Capture" replacement for iShowU for my Mac OBS audio purposes.
First, I installed it but nothing list SWB Audio is showing up in OBS or Audio controls.
Second, I can't login on your site.
thanks


* * *

Kind Regards,
Garri

Paddle Support | London, UK | Paddle.net

----------------------------------------------

gabecolors@gmail.com, Nov 20, 2020, 22:51 GMT

I really just bought this product becaus
```
---

#### ticket_id=64657, comment_idx=12
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant Paddle.com Order

Garri Luz, Dec 12, 2020, 18:38 GMT

Dear Paul,

Thank you for your email.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Paul with the issue described below.

- Customer Email: digitalmindproductions@gmail.com
- Order Number: 19394850


* * *
_**Original Email:**_

Hello!
I purchased this to upgrade an old version of iShowU I had, but now I'm stuck where I can't use this either. I have a 2012 MAC tower with OS High Sierra. I can't upgrade to an OS higher than that on a 2012, so is there a version of this that isn't the newest/latest that might be a fit for my computer? 'Cause right now, this one is out and so is the old one I had and I've wasted a purchase.
Much appreciated,
Paul Preston


* * *

Kind Regards,
Garri

Paddle Support | London, UK | Paddle.net

----------------------------------------------

digitalmindproductions@gmail.com, Dec 10, 2020, 18:29 GMT

Hello!
I
```
---

#### ticket_id=64990, comment_idx=2
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant Paddle.com Order

Tomas Gesim, Dec 18, 2020, 16:43 GMT

Hi Didier,

Thank you for your email.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Didier with the issue described below.

- Customer Email: mezzigue@free.fr
- Order Number: 21424753

* * *
_**Original Email:**_

**mezzigue@free.fr**Wednesday 16:43
Hello, I just purchased the update for IshowU Instant. I had an old version. It does not work on my system. I'm on MAc 10.12.5 I wanted to change the verion because I wanted to capture the sound of my screenshot. Do you have a solution please. I'm very bored. Excuse me for my English I am French. Looking forward to hearing from you. Didier


* * *

Tom

Paddle Support | London, UK | Paddle.net

----------------------------------------------

mezzigue@free.fr, Dec 16, 2020, 16:43 GMT

Hello, I just purchased the update for IshowU Instant.I had an old version.It does not work on my system.I
```
---

#### ticket_id=65268, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your shinywhitebox ltd Purchases

Daryl Novela, Dec 29, 2020, 4:50 GMT

Hi Hiroshi,

I'm sorry to hear that you are having trouble activating the license.

I have looked into this for you, and it appears that the order was linked to bbb@b.email.ne.jp.

Paddle acts as a reseller of this product so for this issue, please allow me to refer you directly to the vendor who is bcc'd here. I have forwarded your e-mail to their support team (support@shinywhitebox.com) who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Hiroshi with the issue described below.

- Customer Email: htake999@gmail.com
- Email linked to the order: bbb@b.email.ne.jp
- Order Number: 3293883

* * *
_**Original Email:**_
**htake999@gmail.com**Sunday 05:01
Dear Sir or Madam,
Than you sending my license code on my request.

I just entered it to the License Code box (and of course my Email Address) and pressed the Activate License icon, but it did not work. Only an Error box appeared.

What is wrong? Could you please tell me how can I activate the software?
(I am activating the software in my new iMac mini.)
Sincerely,
Hiroshi Tak
```
---

#### ticket_id=65322, comment_idx=4
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your shinywhitebox ltd Purchases

htake999@gmail.com, Dec 30, 2020, 4:13 GMT

Dear Mr Novela,


Thank you for your prompt reply.

I am waiting the email from the support team of ShinyWhiteBox.

(I tried the address of bbb@b.email.ne.jp, but it also didn’t work.)

Than you, again.



Sincerely,

Hiroshi Takemoto

----------------------------------------------

Daryl Novela, Dec 29, 2020, 4:50 GMT

Hi Hiroshi,

I'm sorry to hear that you are having trouble activating the license.

I have looked into this for you, and it appears that the order was linked to bbb@b.email.ne.jp.

Paddle acts as a reseller of this product so for this issue, please allow me to refer you directly to the vendor who is bcc'd here. I have forwarded your e-mail to their support team (support@shinywhitebox.com) who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Hiroshi with the issue described below.

- Customer Email: htake999@gmail.com
- Email linked to the order: bbb@b.email.ne.jp
- Order Number: 3293883

* * *
_**Original Email:**_
**htake999@gmail.com**Sunday 05:01
Dear Sir or Madam,
Than you sending my license code
```
---

#### ticket_id=65355, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant Paddle.com Order

Katrina Boticario, Jan 5, 2021, 0:06 GMT

Hi there,

We have been experiencing an unusually high number of requests. I am sorry that it has taken longer than usual to respond to your concern.

I'm sorry to learn about the issue you are having.

Paddle acts as a reseller of this product and abides by the refund policies of its vendors. We have limited technical knowledge about how this product works please allow me to refer you directly to their support team (bcc'd) who will be better able to assist you.

Just a quick note for the developer - please help the customer with the issue described below.

- Customer Email: irmendo7@yahoo.com
- Order Number: 19239226


* * *
**Customer's message:**

**irmendo7@yahoo.com**
Sunday 05:51
The Application is not working anymore please let me know what I can do or just refund the money
because I have purchase so many times this software for all my computers
it work at the beginning and then stop this time is only been 2 months since I purchase now is frozen and is not working.
Please let me know what can you do to solve this software problem thank you.

* * *
Kind Regards,
Katrina

Paddle Suppor
```
---

#### ticket_id=65750, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant Paddle.com Order

Shella Santos, Jan 17, 2021, 8:19 GMT

Hi Janice,

Thank you for your email.

We have been experiencing an unusually high number of requests. I am sorry that it has taken longer than usual to respond to your concern.

Paddle acts as a reseller of this product and we have limited technical knowledge about how this product works. So for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist jaachild@comcast.net with the issue described below.

- Customer Email: jaachild@comcast.net
- Order Number: 22060099


* * *
_**Original Email:**_

**jaachild@comcast.net**Thursday 00:09

> Yes, I can. I tested it today. Can I edit using the software or do I need the advanced features?

Thank you.
Janice Child

* * *

I hope you have a lovely day.

Kind regards,
Shella

Paddle Support | London, UK | Paddle.net

----------------------------------------------

jaachild@comcast.net, Jan 14, 2021, 0:09 GMT



> Yes, I can. I tested it today. Can I
```
---

#### ticket_id=65974, comment_idx=4
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your shinywhitebox ltd Purchases

Tomas Gesim, Jan 24, 2021, 10:49 GMT

Hi Peter,

Thank you for getting in touch, sorry to know about the trouble this has caused you.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Peter with the issue described below.

- Customer Email: pbraun28@msn.com
- Order Number: 16771663

* * *
_**Original Email:**_

**pbraun28@msn.com**Friday 16:50
Your <?php echo e($vendor_name); ?> Purchases
Hello, Has there been difficulty with this program with MACs new OS Big Sur?  Each time I go to edit, the program quits.
Peter Braun


* * *

Regards,
Tom

Paddle Support | London, UK | Paddle.net

----------------------------------------------

pbraun28@msn.com, Jan 22, 2021, 16:50 GMT

Your <?php echo e($vendor_name); ?> Purchases

Hello, Has there been difficulty with this program with MACs new OS Big Sur?  Each time I go to edit, the program quits.





Peter Braun



**From:** Pad
```
---

#### ticket_id=66637, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your Instant + Advanced Features Paddle.com Order

Shella Santos, Feb 1, 2021, 6:29 GMT

Hi Clint,

Thank you for your email.

I am sorry to hear that you are having some issues using the product.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Clint with the issue described below.

- Customer Email: cld113@icloud.com
- Order Number: 22446836


* * *
_**Original Email:**_

**cld113@icloud.com**Saturday 12:17
Charlene,
I am still getting the application error.  It is a very lengthy report.  However, under the application specific information, it says the following:
*** Terminating app due to uncaught exception ’NSInvalidArgument Exception’, reason ‘InstantAssetResolver waveformPersistentFolderForAsset:bucket:track:error;]; unrecognized selector sent to instance 0x6000030acba0’ terminating with uncaught exception of NSException
Abort() called.
Am I the only person who has reported it?  If not, any sugge
```
---

#### ticket_id=67148, comment_idx=2
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant (+ Advanced Features) and iShowU Studio 2 Paddle.com Order

Donald Jabines, Feb 11, 2021, 7:49 GMT

Hi Norman,

Thanks for getting in touch.

I am sorry to hear you are having issues with activation.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Norman with the issue described below.

- Customer Email: normanwaldie@gmail.com
- Order Number: 22885995

* * *
_**Original Email:**_
**normanwaldie@gmail.com**Tuesday 10:06
Unable to register with provided license code.   Please advise
Norman Waldie

* * *

Kind Regards,

Stanley

Paddle Support | London, UK | Paddle.net

----------------------------------------------

normanwaldie@gmail.com, Feb 9, 2021, 10:06 GMT

Unable to register with provided license code.   Please advise

 Norman Waldie
```
---

#### ticket_id=67282, comment_idx=5
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant Advanced Features Paddle.com Order

Jomarie Mae Reyes, Mar 2, 2021, 14:36 GMT

Hi Staffan,

Thank you for your email.

Please be advised that Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Staffan with the issue described below.

- Customer Email: staffan@kraftord.se
- Order Number: 23435460


* * *
_**Original Email:**_
**staffan@kraftord.se**Yesterday 12:33
Hi, Im having problems capturing audio when I record video clips from Internet.
Tried to follow the instructions below but failed.No such Enter license window appears.
Help!
Cheers,
Staffan

* * *
Kind regards,
Jomarie

Paddle Support | London, UK | Paddle.net

----------------------------------------------

staffan@kraftord.se, Mar 1, 2021, 12:33 GMT

Hi, Im having problems capturing audio when I record video clips from Internet.
Tried to follow the instructions below but failed.No such Enter license window appears.

Help!

C
```
---

#### ticket_id=67333, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your shinywhitebox ltd Purchases

Emella Del Valle, Mar 12, 2021, 16:25 GMT

Hi Marcella,

Thank you for reaching out.

I'm sorry that you're having trouble using the product.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Marcella with the issue described below.

- Customer Email: mlanghout@hotmail.com
- Order Number: 600616

* * *
_**Original Email:**_
_**Marcella Langhout**Yesterday 12:00_
_This is a follow-up to your previous request #942941 "Re: Your shinywhitebox ltd ..."


Dear Paddle contact/Michelle,_



_I had to install my IShowU application on another MacBook again, while my former MacBook broke down and on my former one I could fix the sound problem, eventhough that already was different than before._
_Now I really cannot record 'just' the sound of the broadcast I want to record._
_When I switch off 'Monitor application adio', see screenshot, the sound won't be recorded._
_If I switch on
```
---

#### ticket_id=67338, comment_idx=3
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your Instant + Advanced Features Paddle.com Order

Philip Poreno, Mar 15, 2021, 7:49 GMT

Hi Greg,

Thank you for your email.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Greg with the issue described below.

- Customer Email: gregstonham@gmail.com
- Order Number: 23800055

* * *
_**Original Email:**_

**gregstonham@gmail.com**Yesterday 13:16
Hi,
How can I monitor audio when system audio is going to SWB capture? Is there a way I can hear it too?
Greg

* * *
Kind Regards,
Philip

Paddle Support | London, UK | Paddle.net

----------------------------------------------

gregstonham@gmail.com, Mar 14, 2021, 13:16 GMT

Hi,


How can I monitor audio when system audio is going to SWB capture? Is there a way I can hear it too?



Greg
```
---

#### ticket_id=67361, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Request regarding order 24055420

Hi Marcus,

Thank you for your inquiry.

Paddle acts as a reseller of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for the developer - Please assist Marcus with the issue
described below.


- Customer Email: mjamesw1987@gmail.com
- Order Number: 24055420
- Request:The buyer would like a refund for the charge.
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: i need a refund please for ishowu

Paddle Bot: Can you confirm which of these you mean?
[Button]I'd like to request a refund. | I have a question about VAT. | none of
those

Buyer: I'd like to request a refund.

Paddle Bot: Got it.

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?
[Button]

Buyer: mjamesw1987@gmail.com

P
```
---

#### ticket_id=67377, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Request regarding order 24104980

Hi Karriem,

Thank you for your inquiry.

Paddle acts as a reseller of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for the developer - Please assist Karriem with the issue
described below.


- Customer Email: cashrules20@icloud.com
- Order Number: 24104980
- Request:The buyer would like a refund for the charge.
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: how do I receive a refund for purchase?

Paddle Bot: Can you confirm which of these you mean?
[Button]I'd like to request a refund. | I have a question about VAT. | none of
those

Buyer: I'd like to request a refund.

Paddle Bot: Got it.

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?
[Button]

Buyer: cashrules20@icl
```
---

#### ticket_id=67422, comment_idx=2
**Role:** user
**Preview (first 1200 chars):**
```
Subject: ishowU

Donald J, Apr 1, 2021, 10:10 GMT 1

Dear Rein,

Thanks for getting in touch.

I'm sorry to learn about the issue you are having.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Rein with the issue described below.

- Customer Email: info@rein.be
- Order Number: 1066352

* * *
_**Original Email:**_
**Info**Tuesday 14:32
Hallo,
i use  iSHowU Studio 2 on my iMac Big Sure.
License Key from 21-12-2016
I use the programme iShowU for videotutorials. I can not activate the clicking of the cursor. In the preference -> privacy -> Accessibility is iShowU Studio 2 active to "control the apps below to control your computer".
In the program defaults setting is under tabpage "Mouse" the mouseanimation style "MouseHalo" active.
What is missing i my system so i can see in the recording the mouseclicks?
best regards,
rein

* * *

Kind Regards,
Donald

Paddle Support | London, UK | Paddle.net

----------------------
```
---

#### ticket_id=67484, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: When I record the screen through the app, it makes a sound.

Richmond C., Apr 9, 2021, 10:25 GMT 1

Dear Customer,

I appreciate your time in getting in touch with us.

Please accept my sincerest apology for the inconvenience.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist the customer with the issue described below.

- Customer Email: youngh986@naver.com
- Order Number: 24471400

* * *
_**Original Email:**_

**youngh986@naver.com**Wednesday 15:45
 I am a MacBook Air M1 user. I usually record the screen with iShowU Instant for mac and Quick Time Player. But when I turn on the recorded video, I hear the sound of "SWB Audio Capture not registered" every two minutes. I bought this app on April 7th, but I don't know why the sound keeps coming out. I also registered my license. Give them a hand. please..........
License Key
A7F3B4C5-CE18739C-1A508F0F-B7B8A93A-A123F886

* * *


Kind regards,
Richmond

Paddle S
```
---

#### ticket_id=67540, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant Paddle.com Order

Jomarie R, Apr 18, 2021, 12:32 GMT 1

Hi there,

Thank you for your email.

Please be advised that Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist the customer with the issue described below.

- Customer Email: aaronscottmorse@gmail.com
- Order Number: 22532126


* * *
_**Original Email:**_
**aaronscottmorse@gmail.com**Yesterday 01:17
So I uninstalled the app and reinstalled just wanna make sure I still have all the features I am noticing SWB audio capture not working and I have upgraded the driver but nothing seems to be working or capturing any audio from my iOS device nothing at all actually

* * *
Jomarie

Paddle Support | London, UK | Paddle.net

----------------------------------------------

aaronscottmorse@gmail.com, Apr 17, 2021, 1:17 GMT 1

So I uninstalled the app and reinstalled just wanna make sure I still have all the features I am noticing SWB audio 
```
---

#### ticket_id=67647, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant Paddle.com Order

Joren A., May 3, 2021, 4:27 GMT 1

Hi Brany,

Thank you for your email and apologies for the inconvenience.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Brany with the issue described below.

- Customer Email: branydg@gmail.com
- Order Number: 24955159

* * *
_**Original Email:**_

**branydg@gmail.com**Yesterday 15:45
I was unable to record audio from my M1 Mac applications so I uninstalled the software and then reinstalled it.
Now it will not allow me to turn on advanced features .
Im not sure if I turned off the lincese before uninstalling then reinstalling iShowU.
Please help

* * *

Kind Regards,
Joren

Paddle Support | London, UK | Paddle.net

----------------------------------------------

branydg@gmail.com, May 2, 2021, 15:45 GMT 1

I was unable to record audio from my M1 Mac applications so I uninstalled the software and then reinstalled it.
Now it will
```
---

#### ticket_id=67757, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Request regarding order 25566250

Hi Anders,

Thank you for your inquiry.

Paddle acts as a reseller of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for the developer - Please assist Anders with the issue
described below.


- Customer Email: anders@thinque.com.au
- Order Number: 25566250
- Request:The buyer would like a refund for the charge.
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: Can you provide a refund

Paddle Bot: Can you confirm which of these you mean?
[Button]I have a question about VAT. | I'd like to request a refund. | none of
those

Buyer: I'd like to request a refund.

Paddle Bot: Got it.

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?
[Button]

Buyer: anders@thinque.com.au

Paddle Bot
```
---

#### ticket_id=67786, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your Instant + Advanced Features Paddle.com Order

Charleen G, May 23, 2021, 3:34 GMT 1

Hi David,

I'm sorry that you're having trouble downloading **Advanced Features.**

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist David with the issue described below.

- Customer Email: david.barnesdj@gmail.com
- Order Number: 25663514

* * *
_**Original Email:**_

I just ordered the advanced features but the download screen won't come up. Can you send me a direct link

* * *

Charleen

Paddle Support | London, UK | Paddle.net

----------------------------------------------

david.barnesdj@gmail.com, May 21, 2021, 17:15 GMT 1

I just ordered the advanced features but the download screen won't come up. Can you send me a direct link
```
---

#### ticket_id=67794, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant Paddle.com Order

Jastly C, May 24, 2021, 22:32 GMT 1

Hi there,

Thank you for getting in touch and I am sorry to hear about the issue.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist the customer with the issue described below.

- Customer Email: acousticmind@gmail.com
- Order Number: 25719911


* * *
_**Original Email:**_
**acousticmind@gmail.com**Yesterday 18:58
 ![](https://tr.cloudmagic.com/h/v6/emailtag/tag/2.0/1621835524/fdbd56fd6944f3dc4aed563c6c2e7f3a/5/ae733f9406862d270d9b41060cba80d4/3b1e67f5afc1445c11ae8296f037ff66/3f9deaddcd90263ddd67a6327455c51b/newton.gif)Hi,
I purchased the license, received the key by email and entered it, but I only see the following error message. Please let me use all the features quickly.

We were unable to complete the license activation of the requested product.

/
--------------------------------
This email is a service from Paddle.








```
---

#### ticket_id=67797, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Request regarding order 25765668

Hi Benjamin,

Thank you for your inquiry.

Paddle acts as a reseller of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for the developer - Please assist Benjamin with the issue
described below.


- Customer Email: cecchiniba80@gmail.com
- Order Number: 25765668
- Request:The buyer would like a refund for the charge.
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: Hey Kino! I need a full refund for my purchase of IShowU Instant

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?
[Button]

Buyer: cecchiniba80@gmail.com

Paddle Bot: I need the purchase amount, please.

Buyer: $24.00

Paddle Bot: It looks like you purchased iShowU Instant from shinywhitebox ltd on
May 25th 2021 for
```
---

#### ticket_id=67810, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Request regarding order 25823711

Hi Bell,

Thank you for your inquiry.

Paddle acts as a reseller of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for the developer - Please assist Bell with the issue
described below.


- Customer Email: kswack@gmail.com
- Order Number: 25823711
- Request:The buyer would like a refund for the charge.
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: I would like a refund

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?
[Button]

Buyer: kswack@gmail.com

Paddle Bot: I need the purchase amount, please.

Buyer: 79.00

Paddle Bot: It looks like you purchased iShowU Instant (+ Advanced Features) and
iShowU Studio 2 from shinywhitebox ltd on May 27th 2021 for $79.00.

Paddle Bot: 
```
---

#### ticket_id=67908, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant (+ Advanced Features) and iShowU Studio 2 Paddle.com Order

Daryl N, Jun 11, 2021, 10:49 GMT 1

Hi Yaoguang,

Thank you for your email.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team (support@shinywhitebox.com) who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Yaoguang with the issue described below.

- Customer Email: yaoguang.tang@gmail.com
- Order Number: 26129150

* * *
_**Original Email:**_
**yaoguang.tang@gmail.com**Yesterday 18:59
I have 1 PC and 1 Mac & 1 Macbook,
If I need to record the PC's application ,  could I re-install in PC Windows?

* * *

Kind regards,
Daryl

Paddle Support | London, UK | Paddle.net

----------------------------------------------

yaoguang.tang@gmail.com, Jun 10, 2021, 18:59 GMT 1

I have 1 PC and 1 Mac & 1 Macbook,
If I need to record the PC's application ,  could I re-install in PC Windows?



Regards



Paddle <help@paddle.com> 202168 11:51

--------------------------------
This email is a se
```
---

#### ticket_id=67926, comment_idx=4
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant (+ Advanced Features) and iShowU Studio 2 Paddle.com Order

yaoguang.tang@gmail.com, Jun 14, 2021, 19:25 GMT 1



My questions is that

‘my license could both use in windows10 and Mac OSX in the same time ’？



Zendesk Admin (Paddle) <assist@paddle.com>於 2021年6月11日 週五，01:59寫道：

----------------------------------------------

Daryl N, Jun 11, 2021, 10:49 GMT 1

Hi Yaoguang,

Thank you for your email.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team (support@shinywhitebox.com) who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Yaoguang with the issue described below.

- Customer Email: yaoguang.tang@gmail.com
- Order Number: 26129150

* * *
_**Original Email:**_
**yaoguang.tang@gmail.com**Yesterday 18:59
I have 1 PC and 1 Mac & 1 Macbook,
If I need to record the PC's application ,  could I re-install in PC Windows?

* * *

Kind regards,
Daryl

Paddle Support | London, UK | Paddle.net

----------------------------------------------

ya
```
---

#### ticket_id=67941, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your Instant + Advanced Features Paddle.com Order

Joren A., Jun 16, 2021, 5:41 GMT 1

Hi Bobby,

Thank you for your email regarding the download link.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Bobby with the issue described below.

- Customer Email: bobbykidd@hotmail.com
- Order Number: 26325058

* * *
_**Original Email:**_

**bobbykidd@hotmail.com **21 minutes ago

Hey guys,

I just purchased ishowU Instant Advanced features but never got a download button. I had another email with just IshowU Instant and it had a separate license key that is different to this one and when iwent to download it with this key it was unable to do so.
Can you please send me a download link to what i paid for with the Advanced Features. Many thanks

Regards,
Bobby Kidd

* * *

Kind Regards,
Joren

Paddle Support | London, UK | Paddle.net

----------------------------------------------

bobbykidd@hotmail.com, Jun 16
```
---

#### ticket_id=67957, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Request regarding order 26406609

Hi Bernard,

Thank you for your inquiry.

Paddle acts as a reseller of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for the developer - Please assist Bernard with the issue
described below.


- Customer Email: bpollardjr31@gmail.com
- Order Number: 26406609
- Request:The buyer would like a refund for the charge.
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: I need to the purchase I just made canceled

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?
[Button]

Buyer: bpollardjr31@gmail.com

Paddle Bot: I need the purchase amount, please.

Buyer: 42.80

Paddle Bot: It looks like you purchased Instant + Advanced Features from
shinywhitebox ltd on June 18th 2021 for $42.80.


```
---

#### ticket_id=67972, comment_idx=2
**Role:** user
**Preview (first 1200 chars):**
```
Subject: I purchased iShowU Instant Advanced Features but only got the license key but no download link. then I received a license and download link for iSh...

Camille J., Jun 21, 2021, 0:57 GMT 1

Hi there,

Thank you for getting in touch. We are hoping that you're doing fine despite the global situation.

Sorry to hear that there is no download link for the advanced feature.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist the buyer with the issue described below.

- Customer Email: bobbykidd@hotmail.com
- Order Number: 26325058

* * *
_**Original Email:**_

_**bobbykidd@hotmail.com **Wednesday 10:49_


_I purchased iShowU Instant Advanced Features but only got the license key but no download link. then I received a license and download link for iShowU Instant... but I didn't purchase the standard product. could you please re resend the download link to the correct software._

* * *
Have a marvelous day and stay
```
---

#### ticket_id=68227, comment_idx=7
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant Paddle.com Order

Renz D, Aug 4, 2021, 17:52 GMT 1

Hi Ian,

We have been experiencing an unusually high number of requests. I am sorry that it has taken longer than usual to respond to your concern.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Ian with the issue described below. Please also note that we have tried testing the license and we've received the same error.

- Customer Email: ineumeyer@gmail.com
- Order Number: **24777679**


* * *
_**Original Email:**_

**ineumeyer@gmail.com **Jul 20 06:16

Yes, here you go:

 ![](https://help.paddle.com/attachments/token/rdmnkOug0BW44EoKvhl7seQJs/?name=Image 2021-07-17 at 18.59.jpg)

========================
Ian Neumeyer
ineumeyer@gmail.com


* * *
Kind regards,
Renz

Paddle Support | London, UK | Paddle.net

----------------------------------------------

ineumeyer@gmail.com, Jul 21, 2021, 18:59 GMT 1

Thanks.


==================
```
---

#### ticket_id=68290, comment_idx=2
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your shinywhitebox ltd Purchases

Joren A., Aug 17, 2021, 3:02 GMT 1

Hi Calvin,

Thank you for your email regarding your concern.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Calvin with the issue described below.

- Customer Email: calvinm1222@gmail.com
- Order Number: 10431001

* * *
_**Original Email:**_

**calvinm1222@gmail.com **Yesterday 15:19
I purchased iShowU instant Nov 2019 - Transaction code 50N51559GA9366905 through PayPal. I recent deleted all software on my computer and in the progress in adding them back to the new computer. Please help. I can seen you a screenshot of the PayPal receipt if you need it.

* * *

Joren

Paddle Support | London, UK | Paddle.net

----------------------------------------------

calvinm1222@gmail.com, Aug 16, 2021, 15:19 GMT 1

I purchased iShowU instant Nov 2019 - Transaction code 50N51559GA9366905 through PayPal. I recent deleted all software on my comp
```
---

#### ticket_id=68369, comment_idx=11
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your Instant + Advanced Features Paddle.com Order

Sarah Jane Alcoseba, Aug 24, 2021, 13:54 GMT 1

Hi there,

Thank you for your email.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist the customer with the issue described below.

- Customer Email: kentandcooper@gmail.com
- Order Number: 23735073

* * *
_**Original Email:**_

**kentandcooper@gmail.com**Sunday 22:34
Dear Paddle,

iShowU Instant has been working great, but recently the sound has been going out of sync on recordings after about five minutes. I have reinstalled the software but the gremlin remains.

The computer is working otherwise fine and we have not loaded any new software.

The details of my computer I attach below.

I look forward to hearing your suggestions on fixing the problem.

Kind regards

Alexander

* * *

Kind regards,
Sarah

Paddle Support | London, UK | Paddle.net

----------------------------------------------

kentandcoop
```
---

#### ticket_id=68370, comment_idx=2
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Fwd: Your shinywhitebox ltd Purchases

Beverly P., Aug 24, 2021, 19:21 GMT 1

Hi there,

Thank you for reaching out. I hope this email finds you well.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist the customer with the issue described below.

- Customer Email: studio@lydiavilppu.com
- Order Number: 28103506

* * *
_**Original Email:**_
**studio@lydiavilppu.com **Yesterday 01:36
I purchased a license for Advanced features. I have just switched from an iMac to an M1 MacBook Air which has a screen resolution of 1440x900.
When I try to capture full screen and output to 1080p, Apple Pro Res I get a black border around a 1440x900 image. How can I capture full screen and have it render out at 1920x1080 without the black border?

* * *

Sincerely,
Beverly

Paddle Support | London, UK | Paddle.net

----------------------------------------------

studio@lydiavilppu.com, Aug 23, 2021, 1:36 GMT 1

I purchased a lic
```
---

#### ticket_id=68379, comment_idx=2
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your Instant + Advanced Features Paddle.com Order

Aika M, Aug 25, 2021, 22:22 GMT 1

Hi Benjamin,

Thank you for your email.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Benjamin with the issue described below.

- Customer Email: benjamin@opwm.com.au
- Order Number: 28137055


* * *
_**Original Email:**_

**benjamin@opwm.com.au**Yesterday 03:03
iShowU Instant Advanced Features
Hello,
I purchased this software and received two licence keys.
I used the IShow licence key.
Can you please help me add the below licence key so I can activate the advanced features.
Thank you.
**From:** Paddle <help@paddle.com>
**Date:** Tuesday, 24 August 2021 at 11:16 am
**To:** Benjamin Jessop <benjamin@opwm.com.au>
**Subject:** Your Instant + Advanced Features Paddle.com Order

**Your Paddle Order**

**iShowU Instant Advanced Features**

**shinywhitebox ltd**

**License Key**

5996185E-DE238A50-2661CC80-5053FE25-C52902
```
---

#### ticket_id=68396, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant Paddle.com Order

Garri L., Aug 27, 2021, 19:05 GMT 1

Hi Frank,

Thank you for your email.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist the customer with the issue described below.

- Customer Email: frank@fmhansen.com
- Order Number: 5887609


* * *
_**Original Email:**_

Hello,
The license key in the previous email does not unlock the Advanced features of iShow U Instant on my Mac.
My Mac recently crashed and I had to restore it from an older backup.  Maybe this is part of the problem.  Can someone please look into it and let me know.  I am running the Big Sur 11.5.2 on an 2018 MacMini 3.2GHz 6-Core i7

 ![](https://docs.google.com/uc?export=download&id=0B9c9WNvM7gbPVXJiYlFHaHp0eDg&revid=0B9c9WNvM7gbPekNRM1lPY2NxNFV0MTRtVmZpalRxSXdnTUJnPQ)Frank M Hansen
Editorial Cartoonist
Phone - 310-804-6098
frank@fmhansen.com
http://www.fmhansen.com


* * *

Kind Regards,
Garri L.

Paddle
```
---

#### ticket_id=68460, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Request regarding order 28575453

Hi KIM,

Thank you for your inquiry.

Paddle acts as a reseller of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for the developer - Please assist KIM with the issue described
below.


- Customer Email: jjdj0414@naver.com
- Order Number: 28575453
- Request:The buyer would like a refund for the charge.
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: I want to get a refund

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?
[Button]

Buyer: jjdj0414@naver.com, and i don't have Account this site

Paddle Bot: No problem. Let's try another way.

Paddle Bot: What's the last 4 digits of the card used for the order?

Buyer: thank you very much. 9308

Paddle Bot: You're welcome!

Paddl
```
---

#### ticket_id=68484, comment_idx=4
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your shinywhitebox ltd Purchases

Mandy D, Sep 11, 2021, 20:12 GMT 1

Hi Rogier,

Thank you for your email.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Rogier with the issue described below.

- Customer Email: rogiernaber@gmail.com
- Order Number: 26194004


* * *
_**Original Email:**_

**rogiernaber@gmail.com**Thursday 18:53
Hello,
I cant activate my app with this code.
What to do?

Regards, Rogier

* * *

All the best,
Mandy

Paddle Support | London, UK | Paddle.net

----------------------------------------------

rogiernaber@gmail.com, Sep 9, 2021, 18:53 GMT 1

Hello,
I cant activate my app with this code.

What to do?

Regards, Rogier



--

 ![](https://docs.google.com/uc?export=download&id=0B4hG0YysFcq6bExVUlFydXpLNmc&revid=0B4hG0YysFcq6cGwwVEVxTmhUbm0xOVF4WWZRTGlZMnk2YU1jPQ)

**T: 06-14548634**

--------------------------------
This email is a service from Paddle.









[Q5OOXQ-ED9Q]
```
---

#### ticket_id=68521, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant Paddle.com Order

Michelle B, Sep 17, 2021, 9:18 GMT 1

Hi Arik,

Thank you for your email.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Arik with the issue described below.

- Customer Email: arikcruz@outlook.com
- Order Number: 28773766

* * *
_**Original Email:**_

**arikcruz@outlook.com**Wednesday 11:22
Howdy,

Just purchased IShowU Instant and my key isnt working. Email is arikcruz@outlook.com
```
---

#### ticket_id=68613, comment_idx=2
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant Paddle.com Order

Jastly C, Oct 4, 2021, 1:07 GMT 1

Hi there,

Thank you for getting in touch.

We have been experiencing an unusually high number of requests. I am sorry that it has taken longer than usual to respond to your concern.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist the customer with the issue described below.

- Customer Email: adamblockton@hotmail.com
- Order Number: 25418040


* * *
_**Original Email:**_

**adamblockton@hotmail.com**Thursday 05:16
Hi, I've just updated to Mac OS Big Sur version 11.6 and now my ishowU Instant is saying I need to give it permission to record the screen in my system preferences but when I go to my system preferences it doesn't let me check the box. I've included a pic. Any assistance would be appreciated. My licese key is below.  thanks



* * *
**From:** Paddle <help@paddle.com>
**Sent:** Wednesday, May 12, 2021 9:26 AM
**To:** ad
```
---

#### ticket_id=68662, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Request regarding order 29628011

Hi Cho,

Thank you for your inquiry.

Paddle acts as a reseller of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for the developer - Please assist Cho with the issue described
below.


- Customer Email: 0209ysc@gmail.com
- Order Number: 29628011
- Request:The buyer would like a refund for the charge.
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: After using the free service for 14 days, I thought the payment would be
automatic, but it was paid immediately. None of the services have been used yet.
I would like to get a refund for this.

Paddle Bot: One sec while I pull that up
[Button]

Paddle Bot: What email address did you use for the order?
[Button]

Buyer: 0209ysc@gmail.com

Paddle Bot: I need the purchase amount, plea
```
---

#### ticket_id=68668, comment_idx=2
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your Instant + Advanced Features Paddle.com Order

Joren A., Oct 14, 2021, 5:50 GMT 1

Hi Wael,

Thank you for your email and apologies for the inconvenience.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Wael with the issue described below.

- Customer Email: ilnot1@icloud.com
- Order Number: 29589668

* * *
_**Original Email:**_

**ilnot1@icloud.com **Tuesday 12:46
Hi there,

I got this so i could stream FIFA from my PS5 while streaming music from my MacBook pro. OBS doesnt capture desktop audio and I cant use your software to stream my MacBook screen either. Can you help me or refund if you cant help?

Thanks,

Wael

* * *

Kind Regards,
Joren

Paddle Support | London, UK | Paddle.net

----------------------------------------------

ilnot1@icloud.com, Oct 12, 2021, 12:46 GMT 1

Hi there,


I got this so i could stream FIFA from my PS5 while streaming music from my MacBook pro. OBS doesnt capture 
```
---

#### ticket_id=68712, comment_idx=2
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant Paddle.com Order

Aika M, Oct 21, 2021, 0:12 GMT 1

Hi Jose,

Thank you for your email. I'm sorry for the inconvenience that this has caused you.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Jose with the issue described below.

- Customer Email: jmmusic12@gmail.com
- Order Number: 29799393


* * *
_**Original Email:**_

**jmmusic12@gmail.com**Tuesday 15:44
I keep getting this message: We were unable to complete the license activation of the requested product.

* * *

Aika

Paddle Support | London, UK | Paddle.net

----------------------------------------------

jmmusic12@gmail.com, Oct 19, 2021, 15:44 GMT 1

I keep getting this message: We were unable to complete the license activation of the requested product.
```
---

#### ticket_id=68857, comment_idx=2
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant order

Stanley J, Nov 16, 2021, 9:55 GMT

Hi Jennifer,

Thanks for getting in touch.

I'm sorry to learn about the issue you are having.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Jennifer with the issue described below.

- Customer Email: jennyseastone@gmail.com
- Order Number: 30599364

* * *
_**Original Email:**_
**jennyseastone@gmail.com**Sunday 22:11
Hello,
I just downloaded your app, but I have a mac 10.11.6 and it won't work. Do you have an older version I can download?

Thank you,
Jennifer

Jennifer Seastone
she/her/hers

www.jenniferseastone.com
www.minortheater.org

* * *

Kind Regards,
Stanley

Paddle Support | London, UK | Paddle.net

----------------------------------------------

jennyseastone@gmail.com, Nov 14, 2021, 22:11 GMT

Hello,

I just downloaded your app, but I have a mac 10.11.6 and it won't work. Do you have an older version I can download?



Thank yo
```
---

#### ticket_id=76576, comment_idx=2
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant order

Jomarie R., Nov 26, 2021, 13:47 GMT

Hi there,

Thank you for your email.

Please be advised that Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist the customer with the issue described below.

- Customer Email: radio_chris@yahoo.com
- Order Number: 30923243


* * *
_**Original Email:**_
**radio_chris@yahoo.com**Wednesday 21:57
Im trying to get the details audio driver.  It wants a password.  I cant even sign in to get one.  I already payed money with a credit card
Sent from Yahoo Mail for iPhone

* * *
Kind regards,
Jomarie

Paddle Support | London, UK | Paddle.net

----------------------------------------------

radio_chris@yahoo.com, Nov 24, 2021, 21:57 GMT

Im trying to get the details audio driver.  It wants a password.  I cant even sign in to get one.  I already payed money with a credit card


Sent from Yahoo Mail for iPhone

--------------------------------
This email i
```
---

#### ticket_id=76670, comment_idx=2
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant Advanced Features order

Alrafi C., Dec 5, 2021, 14:01 GMT

Hi Derrell,

Thank you for your email.

Paddle is a software reseller and we help software companies around the world to sell their products.
This is the reason why you are seeing Paddle in your bank statement.

I understand that need assistance with your software as you claim that it is not working.

To assist you, Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Derrell with the issue described below.

- Customer Email: parksiderellbeatz@gmail.com
- Order Number: 31303129

* * *
_**Original Email:**_
ITS NOT Working
```
---

#### ticket_id=76767, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant Advanced Features order

Lou B., Dec 11, 2021, 9:48 GMT

Hi Lynne,

Thank you for your email.

I am very sorry to hear you are having trouble with this product.

I understand that you have decided to get a refund because the product did not work.

Paddle acts as a reseller of this product and we have limited technical knowledge about how this product works so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Lynne with the issue described below.

- Customer Email: lcrocker@anaid.com
- Order Number: 31402046

* * *
_**Original Email:**_
_**lcrocker@anaid.com**Tuesday 17:47_
_Hi there, _


_I purchased the advanced license yesterday but my code was rejected and it appears the application is operating on the free trial version right now. Can you please advise? _

_thanks_
_Lynne_
_-------------------------------_
_**lcrocker@anaid.com**Thursday 17:47_
_Hi Ruselle, _


_Here is the screenshot of the error message I have received. At
```
---

#### ticket_id=76800, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Re: Your iShowU Instant order

Beverly P., Dec 15, 2021, 0:40 GMT

Hi Deepa,

Thank you for reaching out. I hope this email finds you well.

As checked, you have two (2) transactions from shinywhitebox.com linked to your email address deepa.mahalingam@okta.com.

1. iShowU Instant #31629811: One-time payment product
Purchased on 13th Dec 2021 for $24
2. iShowU Instant Advanced Features #31632314: One-time payment product
Purchased on 13th Dec 2021 for $15

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Deepa with the issue described below.

- Customer Email: deepa.mahalingam@okta.com
- Order Number: 31629811 and 31632314

* * *
_**Original Email:**_
**deepa.mahalingam@okta.com **Monday 17:04
Hey

I just purchased the license. I am still not able to remove the water mark from the video. Are you telling me I have to spend more.

Deepa

* * *

Sincerely,
Beverly

Paddle Support | London, UK | Paddle.net

----
```
---

#### ticket_id=100774, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Request regarding order 52799754

Hi there,

Thank you for your inquiry.

Paddle acts as a reseller of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for shinywhitebox ltd - Please assist with the issue described
below.


- Customer Email: vladimir.g.co@ya.ru
- Order/Subscription Number: 52799754
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: I want to make refund

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?

Buyer: vladimir.g.co@ya.ru

Paddle Bot: I need the purchase amount, please.

Buyer: 18

Paddle Bot:
[Custom]payload=
PAYMENT SEARCH RESULT


Paddle Bot: In order to help you with your transaction, I need to verify your
email first by emailing you a one-time passcode.

Paddle Bot: Your one-time pass
```
---

#### ticket_id=105574, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Request regarding order 53437918

Hi Falyn,

Thank you for your inquiry.

Paddle acts as a reseller of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for shinywhitebox ltd - Please assist Falyn with the issue
described below.


- Customer Email: butterflyfromvenus@gmail.com
- Order/Subscription Number: 53437918
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: I'd like to request a refund

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?

Buyer: butterflyfromvenus@gmail.com

Paddle Bot: I need the purchase amount, please.

Buyer: 24

Paddle Bot:
[Custom]payload=
PAYMENT SEARCH RESULT


Paddle Bot: In order to help you with your transaction, I need to verify your
email first by emailing you a one-time passcode.

```
---

#### ticket_id=106680, comment_idx=3
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Request regarding order 56330652

Hi there,

Thank you for your inquiry.

Paddle acts as a reseller of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for shinywhitebox ltd - Please assist with the issue described
below.


- Customer Email: paulchristophermollitt@gmail.com
- Order/Subscription Number: 56330652
==============
Hi there, I was told this would record copyright content and it doesnt. Can I
please get a refund? Thank you Paul
```
---

#### ticket_id=107870, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Request regarding transaction ID: 61195266-105973582

Hi there,

Thank you for your inquiry.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your request to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for shinywhitebox ltd - Please assist with the issue described below.


- Customer Email: rlawlgusgkdl@naver.com
- Order/Subscription Number: 61195266
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: Refund

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?

Buyer: I want cancel.

Paddle Bot: One sec while I pull that up

Paddle Bot: What email address did you use for the order?

Buyer: rlawlgusgkdl@naver.com

Paddle Bot: I need the purchase amount, please.

Buyer: 18,967원

Paddle Bot: Sorry, I'm not sure how to handle that. Can you rephrase pl
```
---
## Category 2: SWB Alert with Machine Info
**Count: 29 rows**
### Pattern
```
Subject: Support for iShowU Studio [SWB Alert]

iShowU Studio
====================================
App version: 2.3.12
Build num: 1484

Error
====================================
...

Machine Info
====================================
Software:
System Software Overview:
System Version: macOS 14.5 (23F79)
...
```
### Why Noise
- Machine Info section is a system dump, not user text
- App version/build already in ticket metadata
- Often combined with crash traces

### Resolved Instances with Payloads

#### ticket_id=60648, comment_idx=3
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Support for iShowU Studio [SWB Alert]

iShowU Studio
====================================
App version: 2.2.0
Build num: 868

Error
====================================
The data couldn’t be read because it isn’t in the correct format.
The data isn’t in the correct format.


Machine Info
====================================
Software:

   System Software Overview:

     System Version: macOS 10.15.2 (19C57)
     Kernel Version: Darwin 19.2.0
     Boot Volume: Uden navn – data
     Boot Mode: Normal
     Computer Name: Karls MacBook Pro
     User Name: Karl Lujan List Christensen (karllujanlistchristensen)
     Secure Virtual Memory: Enabled
     System Integrity Protection: Enabled
     Time since boot: 48 minutes

Diagnostics:

   Power On Self-Test:

     Last Run: 19.01.2020 09.52
     Result: Passed

   Apple Diagnostics:

     Last Run: 01.01.2018 01.09
     Version: 1.1.17r3
     Reference Code(s): ADP000

Accessibility:

   Accessibility Information:

     Cursor Magnification: Off
     Display: Black on White
     Flash Screen: Off
     Mouse Keys: Off
     Slow Keys: Off
     Sticky Keys: Off
     VoiceOver: Off
     Zoom Mode: Full Screen
     Contrast: 0
     Keybo
```
---

#### ticket_id=60713, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic
Version:2180

iShowU HD was unable to capture. Unable to start capture. - Cannot find display ID 2077808381 in the metadata: (
        {
        canCreateContextOnCard = 1;
        card = "NVIDIA GeForce GT 650M OpenGL Engine";
        displayID = 69675266;
        displayIsInMirrorSet = 0;
        displayIsOnline = 1;
        displayMask = 4;
        frame = "NSRect: {{0, 0}, {1440, 900}}";
        height = 900;
        kSGAssociatedOpenGLContext = 0;
        matchedToScreen = 1;
        "origin.x" = 0;
        "origin.y" = 0;
        renderers =         (
                        {
                accelerated = 1;
                online = 1;
                rendererID = 16918311;
                sampleModes = 2;
                supportsAlphaSamples = 2;
                "texture.memory" = 1024;
                "video.memory" = 1024;
            },
                        {
                accelerated = 0;
                online = 1;
                rendererID = 16909312;
                sampleModes = 1;
                supportsAlphaSamples = 1;
                "texture.memory" = 0;
                "video.me
```
---

#### ticket_id=60735, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic

Version:2270

 

iShowU HD was unable to capture. Unable to start capture. - *** Can't add a nil AVCaptureInput

 

Exception Trace:

0   CoreFoundation                      0x9397025c __raiseError + 453

1   libobjc.A.dylib                     0xa6d63c23 objc_exception_throw + 273

2   AVFoundation                        0x9004ce34 -[AVCaptureSession _addInputWithNoConnections:] + 645

3   AVFoundation                        0x9002283f -[AVCaptureSession addInput:] + 143

4   SWBAVFoundation                     0x00418f6a -[SWBAVClippingCaptureImplementation setRecordOtherAudioDevice:] + 689

5   iShowU HD Classic                   0x00038749 -[Capture resetAudioRecorder] + 5497

6   iShowU HD Classic                   0x0003b552 -[Capture rebuildEntirePipeline:] + 5058

7   iShowU HD Classic                   0x0003265f -[Capture initWithPreset:recordingsController:viewDelegate:previewMode:finalName:] + 1231

8   iShowU HD Classic                   0x0009159e -[UserPresetsController startOrReinitializeCaptureSession] + 670

9   iShowU HD Classic                   0x00092534 -[UserPresetsController select
```
---

#### ticket_id=60803, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Support for iShowU Studio [SWB Alert]

iShowU Studio
====================================
App version: 2.2.1
Build num: 961

Error
====================================
The operation couldn’t be completed. (CFErrorDomainLaunchd error 4.)


Machine Info
====================================
Software:

    System Software Overview:

      System Version: macOS 10.15.3 (19D76)
      Kernel Version: Darwin 19.3.0
      Boot Volume: Macintosh HD
      Boot Mode: Normal
      Computer Name: Mac mini de Admin
      User Name: Admin (admin)
      Secure Virtual Memory: Enabled
      System Integrity Protection: Enabled
      Time since boot: 1:46

Diagnostics:

    Power On Self-Test:

      Last Run: 10/03/2020 09:41
      Result: Passed

Accessibility:

    Accessibility Information:

      Cursor Magnification: Off
      Display: Black on White
      Flash Screen: Off
      Mouse Keys: Off
      Slow Keys: Off
      Sticky Keys: Off
      VoiceOver: Off
      Zoom Mode: Full Screen
      Contrast: 0
      Keyboard Zoom: Off
      Scroll Zoom: Off

Audio:

    Devices:

        Q3279WG5B:

          Manufacturer: Apple Inc.
          Output Channels: 2
          Current SampleRate
```
---

#### ticket_id=60804, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic
Version:2270

iShowU HD was unable to capture. Unable to start capture. - *** Can't add a nil AVCaptureInput

Exception Trace:
0   CoreFoundation                      0x9397025c __raiseError + 453
1   libobjc.A.dylib                     0xa6d7dc23 objc_exception_throw + 273
2   AVFoundation                        0x9004ce34 -[AVCaptureSession _addInputWithNoConnections:] + 645
3   AVFoundation                        0x9002283f -[AVCaptureSession addInput:] + 143
4   SWBAVFoundation                     0x003f8f6a -[SWBAVClippingCaptureImplementation setRecordOtherAudioDevice:] + 689
5   iShowU HD Classic                   0x000d0749 -[Capture resetAudioRecorder] + 5497
6   iShowU HD Classic                   0x000d3552 -[Capture rebuildEntirePipeline:] + 5058
7   iShowU HD Classic                   0x000ca65f -[Capture initWithPreset:recordingsController:viewDelegate:previewMode:finalName:] + 1231
8   iShowU HD Classic                   0x0012959e -[UserPresetsController startOrReinitializeCaptureSession] + 670
9   iShowU HD Classic                   0x0012a534 -[UserPresetsController selectionChanged] + 196
```
---

#### ticket_id=60859, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Support for iShowU Studio [SWB Alert]

iShowU Studio
====================================
App version: 2.2.1
Build num: 961

Error
====================================
The operation couldn’t be completed. (CFErrorDomainLaunchd error 4.)


Machine Info
====================================
Software:

    System Software Overview:

      System Version: macOS 10.15.3 (19D76)
      Kernel Version: Darwin 19.3.0
      Boot Volume: Macintosh HD
      Boot Mode: Normal
      Computer Name: PengJun的MacBook Pro
      User Name: Jun Peng (junpeng)
      Secure Virtual Memory: Enabled
      System Integrity Protection: Enabled
      Time since boot: 10 minutes

Diagnostics:

    Power On Self-Test:

      Last Run: 2020/2/29 09:50
      Result: Passed

Accessibility:

    Accessibility Information:

      Cursor Magnification: Off
      Display: Black on White
      Flash Screen: Off
      Mouse Keys: Off
      Slow Keys: Off
      Sticky Keys: Off
      VoiceOver: Off
      Zoom Mode: Full Screen
      Contrast: 0
      Keyboard Zoom: Off
      Scroll Zoom: Off

Audio:

    Devices:

        Built-in Microphone:

          Default Input Device: Yes
          Input Channels: 2
      
```
---

#### ticket_id=60931, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Support for iShowU Studio [SWB Alert]

iShowU Studio
====================================
App version: 2.2.1
Build num: 1011

Error
====================================
The file “SWBAudioCapturePlugIn.driver” doesn’t exist.
- The operation couldn’t be completed. No such file or directory
The file doesn’t exist.
    Caused by: The operation couldn’t be completed. No such file or directory
    No such file or directory    


Machine Info
====================================
Software:

    System Software Overview:

      System Version: macOS 10.15 (19A583)
      Kernel Version: Darwin 19.0.0
      Boot Volume: Macintosh HD
      Boot Mode: Normal
      Computer Name: CJA MacBook
      User Name: CJ (CJ)
      Secure Virtual Memory: Enabled
      System Integrity Protection: Enabled
      Time since boot: 1 day 6:31

Diagnostics:

    Power On Self-Test:

      Last Run: 3/26/20, 9:11 AM
      Result: Passed

Accessibility:

    Accessibility Information:

      Cursor Magnification: Off
      Display: Black on White
      Flash Screen: Off
      Mouse Keys: Off
      Slow Keys: Off
      Sticky Keys: Off
      VoiceOver: Off
      Zoom Mode: Full Screen
      Contrast: 0
  
```
---

#### ticket_id=60936, comment_idx=5
**Role:** user
**Preview (first 1200 chars):**
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic
Version:2207

iShowU HD was unable to capture. Unable to start capture. - *** Can't add a nil AVCaptureInput

Exception Trace:
0   CoreFoundation                      0x9397027c __raiseError + 453
1   libobjc.A.dylib                     0xa6c44c23 objc_exception_throw + 273
2   AVFoundation                        0x9004ce34 -[AVCaptureSession _addInputWithNoConnections:] + 645
3   AVFoundation                        0x9002283f -[AVCaptureSession addInput:] + 143
4   SWBAVFoundation                     0x004b2fc6 -[SWBAVClippingCaptureImplementation setRecordOtherAudioDevice:] + 689
5   iShowU HD Classic                   0x000e4949 -[Capture resetAudioRecorder] + 5497
6   iShowU HD Classic                   0x000e7752 -[Capture rebuildEntirePipeline:] + 5058
7   Foundation                          0x951f16e3 __NSFireDelayedPerform + 489
8   CoreFoundation                      0x93868fcd __CFRUNLOOP_IS_CALLING_OUT_TO_A_TIMER_CALLBACK_FUNCTION__ + 19
9   CoreFoundation                      0x93868a6b __CFRunLoopDoTimer + 912
10  CoreFoundation                      0x9386855c __CFRunLoopDoTimers + 343
11  Core
```
---

#### ticket_id=60953, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Support for iShowU Studio [SWB Alert]

iShowU Studio
====================================
App version: 2.2.1
Build num: 961

Error
====================================
The operation couldn’t be completed. (CFErrorDomainLaunchd error 4.)


Machine Info
====================================
Software:

    System Software Overview:

      System Version: macOS 10.14.6 (18G103)
      Kernel Version: Darwin 18.7.0
      Boot Volume: Mojave
      Boot Mode: Normal
      Computer Name: Nguyễn’s MacBook Air
      User Name: Nguyễn Nhân (alexander)
      Secure Virtual Memory: Enabled
      System Integrity Protection: Disabled
      Time since boot: 4:01

Diagnostics:

    Power On Self-Test:

      Last Run: 3/30/20, 20:38
      Result: Passed

Accessibility:

    Accessibility Information:

      Cursor Magnification: Off
      Display: Black on White
      Flash Screen: Off
      Mouse Keys: Off
      Slow Keys: Off
      Sticky Keys: Off
      VoiceOver: Off
      Zoom Mode: Full Screen
      Contrast: 0
      Keyboard Zoom: Off
      Scroll Zoom: Off

Audio:

    Devices:

        smart music 1 1:

          Input Channels: 1
          Manufacturer: ffff
          Current Samp
```
---

#### ticket_id=61006, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Support for iShowU Studio [SWB Alert]

iShowU Studio
====================================
App version: 2.2.2
Build num: 1022

Error
====================================
The file “com.shinywhitebox.SWBAudioDaemon.plist” doesn’t exist.
- The operation couldn’t be completed. No such file or directory
The file doesn’t exist.
    Caused by: The operation couldn’t be completed. No such file or directory
    No such file or directory    


Machine Info
====================================
Software:

    System Software Overview:

      System Version: macOS 10.15.4 (19E266)
      Kernel Version: Darwin 19.4.0
      Boot Volume: Macintosh HD
      Boot Mode: Normal
      Computer Name: Angela’s MacBook Pro
      User Name: Angela Boyer (angelaboyer)
      Secure Virtual Memory: Enabled
      System Integrity Protection: Disabled
      Time since boot: 4 days 23:35

Diagnostics:

    Power On Self-Test:

      Last Run: 3/30/20, 2:34 PM
      Result: Passed

    Apple Diagnostics:

      Last Run: 1/2/20, 5:25 PM
      Version: 1.0.40v5
      Reference Code(s): ADP000

Accessibility:

    Accessibility Information:

      Cursor Magnification: On
      Display: Black on White
     
```
---

#### ticket_id=61087, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Support for iShowU Studio [SWB Alert]

iShowU Studio
====================================
App version: 2.2.2
Build num: 1022

Error
====================================
The file “com.shinywhitebox.SWBAudioDaemon.plist” doesn’t exist.
- The operation couldn’t be completed. No such file or directory
The file doesn’t exist.
Caused by: The operation couldn’t be completed. No such file or directory
No such file or directory


Machine Info
====================================
Software:

System Software Overview:

System Version: macOS 10.15.4 (19E287)
Kernel Version: Darwin 19.4.0
Boot Volume: Macintosh HD
Boot Mode: Normal
User Name: Marco Callegari (marco)
Secure Virtual Memory: Enabled
System Integrity Protection: Enabled
Time since boot: 6 minutes

Diagnostics:

Power On Self-Test:

Last Run: 10/04/20, 15:03
Result: Passed

Accessibility:

Accessibility Information:

Cursor Magnification: Off
Display: Black on White
Flash Screen: Off
Mouse Keys: Off
Slow Keys: Off
Sticky Keys: Off
VoiceOver: Off
Zoom Mode: Full Screen
Contrast: 0
Keyboard Zoom: Off
Scroll Zoom: Off

Audio:

Devices:

Built-in Microphone:

Default Input Device: Yes
Input Channels: 2
Manufacturer: Apple Inc.
C
```
---

#### ticket_id=61328, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic
Version:2280

iShowU HD was unable to capture. Unable to start capture. - *** Can't add a nil AVCaptureInput

Exception Trace:
0   CoreFoundation                      0x9397029c __raiseError + 453
1   libobjc.A.dylib                     0xa6c5fc23 objc_exception_throw + 273
2   AVFoundation                        0x9004ce34 -[AVCaptureSession _addInputWithNoConnections:] + 645
3   AVFoundation                        0x9002283f -[AVCaptureSession addInput:] + 143
4   SWBAVFoundation                     0x003eaf0a -[SWBAVClippingCaptureImplementation setRecordOtherAudioDevice:] + 689
5   iShowU HD Classic                   0x000264e9 -[Capture resetAudioRecorder] + 5497
6   iShowU HD Classic                   0x000292f2 -[Capture rebuildEntirePipeline:] + 5058
7   Foundation                          0x951f26e3 __NSFireDelayedPerform + 489
8   CoreFoundation                      0x93868fad __CFRUNLOOP_IS_CALLING_OUT_TO_A_TIMER_CALLBACK_FUNCTION__ + 19
9   CoreFoundation                      0x93868a4b __CFRunLoopDoTimer + 912
10  CoreFoundation                      0x9386853c __CFRunLoopDoTimers + 343
11  Core
```
---

#### ticket_id=61336, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Support for iShowU Studio [SWB Alert]

iShowU Studio
====================================
App version: 2.2.2
Build num: 1022

Error
====================================
The file “com.shinywhitebox.SWBAudioDaemon.plist” doesn’t exist.
- The operation couldn’t be completed. No such file or directory
The file doesn’t exist.
    Caused by: The operation couldn’t be completed. No such file or directory
    No such file or directory    


Machine Info
====================================
Software:

    System Software Overview:

      System Version: macOS 10.15.3 (19D76)
      Kernel Version: Darwin 19.3.0
      Boot Volume: Macintosh HD - Daten
      Boot Mode: Normal
      Computer Name: GFBueroMichele
      User Name: Office Admin (officeadmin)
      Secure Virtual Memory: Enabled
      System Integrity Protection: Enabled
      Time since boot: 4:45

Diagnostics:

    Power On Self-Test:

      Last Run: 06.05.20, 17:37
      Result: Passed

Accessibility:

    Accessibility Information:

      Cursor Magnification: Off
      Display: Black on White
      Flash Screen: Off
      Mouse Keys: Off
      Slow Keys: Off
      Sticky Keys: Off
      VoiceOver: Off
      Zoom Mode
```
---

#### ticket_id=62076, comment_idx=2
**Role:** user
**Preview (first 1200 chars):**
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic
Version:2280

iShowU HD was unable to capture. Unable to start capture. - Unable to locate /Users/richardparadise/Desktop/iShowU HD.app/Contents/Resources/H264.video-settings

Exception Trace:
0   CoreFoundation                      0x939712d4 __raiseError + 453
1   libobjc.A.dylib                     0xa6d65c23 objc_exception_throw + 273
2   CoreFoundation                      0x938fd45d +[NSException raise:format:] + 100
3   SWBLegacy                           0x007a978b +[SavedSettings loadFromBundle:named:vidSettings:] + 355
4   iShowU HD Classic                   0x001fa10d -[SWBAVSettingsMapping videoSettingsObjectForSWBAVFKey:] + 285
5   iShowU HD Classic                   0x001fa667 -[SWBAVSettingsMapping convertVideoSettings:] + 71
6   iShowU HD Classic                   0x001fa718 -[SWBAVSettingsMapping convertVideoSettingsToSWBAVFCompatible:] + 40
7   iShowU HD Classic                   0x0004f11d -[Preset videoFormatSettings] + 125
8   iShowU HD Classic                   0x00045081 -[Capture rebuildEntirePipeline:] + 4433
9   Foundation                          0x951f36a3 __NSFireDelayedPerform 
```
---

#### ticket_id=62741, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Support for iShowU Studio [SWB Alert]

iShowU Studio
====================================
App version: 2.2.3
Build num: 1044

Error
====================================
The operation couldn’t be completed. (CFErrorDomainLaunchd error 2.)


Machine Info
====================================
Software:

    System Software Overview:

      System Version: macOS 10.15.7 (19H2)
      Kernel Version: Darwin 19.6.0
      Boot Volume: Macintosh HD
      Boot Mode: Normal
      Computer Name: john’s iMac
      User Name: john anderson (johnanderson)
      Secure Virtual Memory: Enabled
      System Integrity Protection: Enabled
      Time since boot: 2:27

Diagnostics:

    Power On Self-Test:

      Last Run: 10/27/20, 1:18 PM
      Result: Passed

Accessibility:

    Accessibility Information:

      Cursor Magnification: Off
      Display: Black on White
      Flash Screen: Off
      Mouse Keys: Off
      Slow Keys: Off
      Sticky Keys: Off
      VoiceOver: Off
      Zoom Mode: Full Screen
      Contrast: 0
      Keyboard Zoom: Off
      Scroll Zoom: Off

Audio:

    Devices:

        Built-in Microphone:

          Default Input Device: Yes
          Input Channels: 2
        
```
---

#### ticket_id=63396, comment_idx=2
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Support for iShowU Studio [SWB Alert]

iShowU Studio
====================================
App version: 2.3.1
Build num: 1137

Error
====================================
Couldn’t communicate with a helper application.


Machine Info
====================================
Software:

    System Software Overview:

      System Version: macOS 11.0.1 (20B29)
      Kernel Version: Darwin 20.1.0
      Boot Volume: Macintosh HD
      Boot Mode: Normal
      Computer Name: Road Machine New
      User Name: Energy Work (THTS)
      Secure Virtual Memory: Enabled
      System Integrity Protection: Enabled
      Time since boot: 24 minutes

Diagnostics:

    Power On Self-Test:

      Last Run: 11/16/20, 8:22 AM
      Result: Passed

Accessibility:

    Accessibility Information:

      Cursor Magnification: Off
      Display: Black on White
      Flash Screen: Off
      Mouse Keys: Off
      Slow Keys: Off
      Sticky Keys: Off
      VoiceOver: Off
      Zoom Mode: Full Screen
      Contrast: 0
      Keyboard Zoom: On
      Scroll Zoom: On

Audio:

    Devices:

        MacBook Pro Microphone:

          Default Input Device: Yes
          Input Channels: 1
          Manufacturer: App
```
---

#### ticket_id=65498, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic
Version:2180

iShowU HD was unable to capture. Unable to start capture. - Cannot find display ID 2077808381 in the metadata: (
        {
        canCreateContextOnCard = 1;
        card = "NVIDIA GeForce GT 650M OpenGL Engine";
        displayID = 69675266;
        displayIsInMirrorSet = 0;
        displayIsOnline = 1;
        displayMask = 4;
        frame = "NSRect: {{0, 0}, {1440, 900}}";
        height = 900;
        kSGAssociatedOpenGLContext = 0;
        matchedToScreen = 1;
        "origin.x" = 0;
        "origin.y" = 0;
        renderers =         (
                        {
                accelerated = 1;
                online = 1;
                rendererID = 16918311;
                sampleModes = 2;
                supportsAlphaSamples = 2;
                "texture.memory" = 1024;
                "video.memory" = 1024;
            },
                        {
                accelerated = 0;
                online = 1;
                rendererID = 16909312;
                sampleModes = 1;
                supportsAlphaSamples = 1;
                "texture.memory" = 0;
                "video.me
```
---

#### ticket_id=65553, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic
Version:2280

iShowU HD was unable to capture. Unable to start capture. - *** Can't add a nil AVCaptureInput

Exception Trace:
0   CoreFoundation                      0x939712d4 __raiseError + 453
1   libobjc.A.dylib                     0xa6d9cc23 objc_exception_throw + 273
2   AVFoundation                        0x9004ce34 -[AVCaptureSession _addInputWithNoConnections:] + 645
3   AVFoundation                        0x9002283f -[AVCaptureSession addInput:] + 143
4   SWBAVFoundation                     0x004b5f0a -[SWBAVClippingCaptureImplementation setRecordOtherAudioDevice:] + 689
5   iShowU HD Classic                   0x001004e9 -[Capture resetAudioRecorder] + 5497
6   iShowU HD Classic                   0x001032f2 -[Capture rebuildEntirePipeline:] + 5058
7   iShowU HD Classic                   0x000fa3ff -[Capture initWithPreset:recordingsController:viewDelegate:previewMode:finalName:] + 1231
8   iShowU HD Classic                   0x0015933e -[UserPresetsController startOrReinitializeCaptureSession] + 670
9   iShowU HD Classic                   0x0015a2d4 -[UserPresetsController selectionChanged] + 196
```
---

#### ticket_id=65565, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic
Version:2270

iShowU HD was unable to capture. Unable to start capture. - *** Can't add a nil AVCaptureInput

Exception Trace:
0   CoreFoundation                      0x9397025c __raiseError + 453
1   libobjc.A.dylib                     0xa6d64c23 objc_exception_throw + 273
2   AVFoundation                        0x9004ce34 -[AVCaptureSession _addInputWithNoConnections:] + 645
3   AVFoundation                        0x9002283f -[AVCaptureSession addInput:] + 143
4   SWBAVFoundation                     0x003a1f6a -[SWBAVClippingCaptureImplementation setRecordOtherAudioDevice:] + 689
5   iShowU HD Classic                   0x0007a749 -[Capture resetAudioRecorder] + 5497
6   iShowU HD Classic                   0x0007d552 -[Capture rebuildEntirePipeline:] + 5058
7   iShowU HD Classic                   0x0007465f -[Capture initWithPreset:recordingsController:viewDelegate:previewMode:finalName:] + 1231
8   iShowU HD Classic                   0x000d359e -[UserPresetsController startOrReinitializeCaptureSession] + 670
9   iShowU HD Classic                   0x000d4534 -[UserPresetsController selectionChanged] + 196
```
---

#### ticket_id=66002, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Support for iShowU Studio [SWB Alert]

NIGHTMARE trying to get this software to record keystrokes.
Why is sit so difficult.
This used to be brilliant software. 
Now it isn’t.

Very disappointing.



iShowU Studio
====================================
App version: 2.3.1
Build num: 1161

Error
====================================
“com.shinywhitebox.SWBAudioDaemon.plist” couldn’t be copied because you don’t have permission to access “LaunchAgents”.
- The operation couldn’t be completed. Permission denied
You don’t have permission.
    Caused by: The operation couldn’t be completed. Permission denied
    Permission denied    


Machine Info
====================================
Software:

    System Software Overview:

      System Version: macOS 10.15.7 (19H15)
      Kernel Version: Darwin 19.6.0
      Boot Volume: Macintosh HD
      Boot Mode: Normal
      User Name: Rebecca Percival (rebeccapercival)
      Secure Virtual Memory: Enabled
      System Integrity Protection: Enabled
      Time since boot: 18 days 1:51

Diagnostics:

    Power On Self-Test:

      Last Run: 06/01/2021, 16:00
      Result: Passed

Accessibility:

    Accessibility Information:

      Cursor Magnifi
```
---

#### ticket_id=67276, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic
Version:2280

iShowU HD was unable to capture. Unable to start capture. - *** Can't add a nil AVCaptureInput

Exception Trace:
0   CoreFoundation                      0x939712d4 __raiseError + 453
1   libobjc.A.dylib                     0xa6d9dc23 objc_exception_throw + 273
2   AVFoundation                        0x9004ce34 -[AVCaptureSession _addInputWithNoConnections:] + 645
3   AVFoundation                        0x9002283f -[AVCaptureSession addInput:] + 143
4   SWBAVFoundation                     0x0044ef0a -[SWBAVClippingCaptureImplementation setRecordOtherAudioDevice:] + 689
5   iShowU HD Classic                   0x000aa4e9 -[Capture resetAudioRecorder] + 5497
6   iShowU HD Classic                   0x000ad2f2 -[Capture rebuildEntirePipeline:] + 5058
7   Foundation                          0x951f36b3 __NSFireDelayedPerform + 489
8   CoreFoundation                      0x93869efd __CFRUNLOOP_IS_CALLING_OUT_TO_A_TIMER_CALLBACK_FUNCTION__ + 19
9   CoreFoundation                      0x9386999b __CFRunLoopDoTimer + 912
10  CoreFoundation                      0x9386948c __CFRunLoopDoTimers + 343
11  Core
```
---

#### ticket_id=68768, comment_idx=2
**Role:** user
**Preview (first 1200 chars):**
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic
Version:2280

iShowU HD was unable to capture. Unable to start capture. - *** Can't add a nil AVCaptureInput

Exception Trace:
0   CoreFoundation                      0x9397029c __raiseError + 453
1   libobjc.A.dylib                     0xa6c7cc23 objc_exception_throw + 273
2   AVFoundation                        0x9004ce34 -[AVCaptureSession _addInputWithNoConnections:] + 645
3   AVFoundation                        0x9002283f -[AVCaptureSession addInput:] + 143
4   SWBAVFoundation                     0x0041bf0a -[SWBAVClippingCaptureImplementation setRecordOtherAudioDevice:] + 689
5   iShowU HD Classic                   0x0003a4e9 -[Capture resetAudioRecorder] + 5497
6   iShowU HD Classic                   0x0003d2f2 -[Capture rebuildEntirePipeline:] + 5058
7   iShowU HD Classic                   0x000343ff -[Capture initWithPreset:recordingsController:viewDelegate:previewMode:finalName:] + 1231
8   iShowU HD Classic                   0x0009a51f -[UserPresetsController countdownTimer] + 303
9   iShowU HD Classic                   0x0009a646 -[UserPresetsController incrementFadeCount:] + 54
10  libobjc.A.dy
```
---

#### ticket_id=100735, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic
Version:1888

iShowU HD was unable to capture. Unable to start capture. - *** Can't add a nil AVCaptureInput

Exception Trace:
0   CoreFoundation                      0x93970a14 __raiseError + 453
1   libobjc.A.dylib                     0xa6d6ac23 objc_exception_throw + 273
2   AVFoundation                        0x9004ce34 -[AVCaptureSession _addInputWithNoConnections:] + 645
3   AVFoundation                        0x9002283f -[AVCaptureSession addInput:] + 143
4   SWBAVFoundation                     0x003fbf5f -[SWBAVClippingCaptureImplementation setRecordOtherAudioDevice:] + 702
5   iShowU HD Classic                   0x000d7961 -[Capture resetAudioRecorder] + 5489
6   iShowU HD Classic                   0x000da821 -[Capture rebuildEntirePipeline:] + 5505
7   iShowU HD Classic                   0x000d18ef -[Capture initWithPreset:recordingsController:viewDelegate:previewMode:finalName:] + 1231
8   iShowU HD Classic                   0x00130fde -[UserPresetsController startOrReinitializeCaptureSession] + 670
9   iShowU HD Classic                   0x00131f8b -[UserPresetsController selectionChanged] + 203
```
---

#### ticket_id=105737, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Support for iShowU Studio [SWB Alert]

iShowU Studio
====================================
App version: 2.3.12
Build num: 1484

Error
====================================
“AJ 6th Attempt Mon Oct 9 2023” couldn’t be moved to “untitled folder” because an item with the same name already exists.
- The operation couldn’t be completed. File exists
A file with the name “AJ 6th Attempt Mon Oct 9 2023” already exists.
    Caused by: The operation couldn’t be completed. File exists
    File exists    


Machine Info
====================================
Software:

    System Software Overview:

      System Version: macOS 13.5.2 (22G91)
      Kernel Version: Darwin 22.6.0
      Boot Volume: Macintosh HD
      Boot Mode: Normal
      Computer Name: testのMacBook Pro
      User Name: test (test)
      Secure Virtual Memory: Enabled
      System Integrity Protection: Enabled
      Time since boot: 8 hours, 33 minutes

Accessibility:

    Accessibility Information:

      Cursor Magnification: Off
      Display: Black on White
      Flash Screen: Off
      Mouse Keys: Off
      Slow Keys: Off
      Sticky Keys: Off
      VoiceOver: Off
      Zoom Mode: Full Screen
      Contrast: 0
      K
```
---

#### ticket_id=108020, comment_idx=2
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Support for iShowU Studio [SWB Alert]

Attempted to export a small motion gif. What happened?

iShowU Studio
====================================
App version: 2.3.14
Build num: 1508

Error
====================================
Cannot Open
- The operation couldn’t be completed. (OSStatus error -12431.)
This media cannot be used.
 Caused by: The operation couldn’t be completed. (OSStatus error -12431.)

Machine Info
====================================
Software:

System Software Overview:

System Version: macOS 14.5 (23F79)
 Kernel Version: Darwin 23.5.0
 Boot Volume: Hard Disk
 Boot Mode: Normal
 Computer Name: Shellmond
 User Name: llee (llee)
 Secure Virtual Memory: Enabled
 System Integrity Protection: Disabled
 Time since boot: 19 minutes, 27 seconds

Accessibility:

Accessibility Information:

Cursor Magnification: On
 Display: Black on White
 Flash Screen: Off
 Mouse Keys: Off
 Slow Keys: Off
 Sticky Keys: Off
 VoiceOver: Off
 Zoom Mode: Window
 Contrast: 0
 Keyboard Zoom: On
 Scroll Zoom: Off

Audio:

Devices:

Theremin Microphone:

Input Channels: 1
 Manufacturer: Apple Inc.
 Current SampleRate: 48000
 Transport: Unknown
 Input Source: Default

US-2x2:

Input Channel
```
---

#### ticket_id=108431, comment_idx=5
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Support for iShowU Studio [SWB Alert]

iShowU Studio
====================================
App version: 2.3.16
Build num: 1519

Error
====================================
Cannot Open
- The operation couldn’t be completed. (OSStatus error -12431.)
This media cannot be used.
Caused by: The operation couldn’t be completed. (OSStatus error -12431.)

Machine Info
====================================
Software:

System Software Overview:

System Version: macOS 14.7 (23H124)
Kernel Version: Darwin 23.6.0
Boot Volume: Macintosh HD
Boot Mode: Normal
Computer Name: Hans’s Mac mini
User Name: Hans Järling (hans)
Secure Virtual Memory: Enabled
System Integrity Protection: Enabled
Time since boot: 18 timmar, 25 minuter

Accessibility:

Accessibility Information:

Cursor Magnification: Off
Display: Black on White
Flash Screen: Off
Mouse Keys: Off
Slow Keys: Off
Sticky Keys: Off
VoiceOver: Off
Zoom Mode: Full Screen
Contrast: 0
Keyboard Zoom: Off
Scroll Zoom: Off

Audio:

Devices:

BenQ PD3220U:

Manufacturer: BNQ
Output Channels: 2
Current SampleRate: 48000
Transport: DisplayPort
Output Source: Default

Externa hörlurar:

Default Output Device: Yes
Default System Output Device: Yes
Manufa
```
---

#### ticket_id=108669, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Support for iShowU Studio [SWB Alert]

iShowU Studio
====================================
App version: 2.3.16
Build num: 1519

Error
====================================
The data couldn’t be read because it isn’t in the correct format.
The data isn’t in the correct format.


Machine Info
====================================
Software:

 System Software Overview:

 System Version: macOS 14.7.2 (23H311)
 Kernel Version: Darwin 23.6.0
 Boot Volume: Macintosh HD
 Boot Mode: Normal
 Computer Name: MBP2024
 User Name: Marc Vos (marcvos)
 Secure Virtual Memory: Enabled
 System Integrity Protection: Enabled
 Time since boot: 7 hours, 6 minutes

Accessibility:

 Accessibility Information:

 Cursor Magnification: On
 Display: Black on White
 Flash Screen: Off
 Mouse Keys: Off
 Slow Keys: Off
 Sticky Keys: Off
 VoiceOver: Off
 Zoom Mode: Full Screen
 Contrast: 0
 Keyboard Zoom: Off
 Scroll Zoom: Off

Audio:

 Devices:

 PHL 278B1:

 Manufacturer: PHL
 Output Channels: 2
 Current SampleRate: 48000
 Transport: HDMI
 Output Source: Default

 MacBook Pro Microphone:

 Default Input Device: Yes
 Input Channels: 1
 Manufacturer: Apple Inc.
 Current SampleRate: 48000
 Transport: Built-in
 In
```
---

#### ticket_id=109554, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Support+for+iShowU+Studio+[SWB+Alert]

iShowU Studio
====================================
App version:+2.3.16
Build num:+1519

Error
====================================
Specifies that we were unable to retrieve the most recent data of a product.

Machine Info
====================================
Software:

++++System Software Overview:

++++++System Version:+macOS 11.7.10+(20G1427)
++++++Kernel Version:+Darwin 20.6.0
++++++Boot Volume:+Macintosh HD
++++++Boot Mode:+Normal
++++++Computer Name:+MacBook Pro de Simon
++++++User Name:+Simon Lacroix+(mbp1514)
++++++Secure Virtual Memory:+Enabled
++++++System Integrity Protection:+Enabled
++++++Time since boot:+5:02

Diagnostics:

++++Power On Self-Test:

++++++Last Run:+2026-02-02 18:27
++++++Result:+Passed

Accessibility:

++++Accessibility Information:

++++++Cursor Magnification:+Off
++++++Display:+Black on White
++++++Flash Screen:+Off
++++++Mouse Keys:+Off
++++++Slow Keys:+Off
++++++Sticky Keys:+Off
++++++VoiceOver:+Off
++++++Zoom Mode:+Full Screen
++++++Contrast:+0
++++++Keyboard Zoom:+Off
++++++Scroll Zoom:+Off

Audio:

++++Devices:

++++++++Built-in Microphone:

++++++++++Default Input Device:+Yes
++++++++++Input Channe
```
---

#### ticket_id=109570, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Support for iShowU Studio [SWB Alert]

iShowU Studio
====================================
App version: 2.3.16
Build num: 1519

Error
====================================
Failed to install the SWB Audio helper tool.
- The operation couldn’t be completed. (CFErrorDomainLaunchd error 2.)
 Caused by: The operation couldn’t be completed. (CFErrorDomainLaunchd error 2.)

Machine Info
====================================
Software:

System Software Overview:

System Version: macOS 26.2 (25C56)
 Kernel Version: Darwin 25.2.0
 Boot Volume: Macintosh HD
 Boot Mode: Normal
 Computer Name: Edward’s Mac mini
 User Name: Edward Lappin (edwardlappin)
 Secure Virtual Memory: Enabled
 System Integrity Protection: Enabled
 Time since boot: 1 hour, 10 minutes

Accessibility:

Accessibility Information:

Cursor Magnification: On
 Display: Black on White
 Flash Screen: On
 Mouse Keys: Off
 Slow Keys: On
 Sticky Keys: Off
 VoiceOver: Off
 Zoom Mode: Full Screen
 Contrast: 0
 Keyboard Zoom: Off
 Scroll Zoom: Off

Audio:

Devices:

ED320Q X2:

Manufacturer: ACR
 Output Channels: 2
 Current SampleRate: 48000
 Transport: HDMI
 Output Source: Default

External Microphone:

Default Input Device: Yes
 
```
---
## Category 3: Crash Exception Traces
**Count: 15 rows**
### Pattern
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic
Version:1888

iShowU HD was unable to capture. Unable to start capture. - *** Can't add a nil AVCaptureInput

Exception Trace:
0   CoreFoundation                      0x93970a14 __raiseError + 453
1   libobjc.A.dylib                     0xa6d6ac23 objc_exception_throw + 273
...
```
### Why Noise
- Full stack traces from crash dialogs
- Memory addresses and hex values meaningless for training
- Template identical across rows (only addresses differ)

### Resolved Instances with Payloads

#### ticket_id=60652, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: iShowU HD Pro unable to record

Application: iShowU HD Pro
Version:2.3.2

iShowU HD was unable to capture. Unable to start capture. The underlying reason was *** Can't add a nil AVCaptureInput.

Exception Trace:
0   CoreFoundation                      0x9397025c __raiseError + 453
1   libobjc.A.dylib                     0xa6d7cc23 objc_exception_throw + 273
2   AVFoundation                        0x9004ce34 -[AVCaptureSession _addInputWithNoConnections:] + 645
3   AVFoundation                        0x9002283f -[AVCaptureSession addInput:] + 143
4   SWBAVFoundation                     0x14847534 -[SWBAVClippingCaptureImplementation setRecordOtherAudioDevice:] + 1332
5   iShowU HD Pro                       0x0000e8e0 iShowU HD Pro + 55520
6   iShowU HD Pro                       0x00011076 iShowU HD Pro + 65654
7   iShowU HD Pro                       0x00008e7f iShowU HD Pro + 32383
8   iShowU HD Pro                       0x0006533c iShowU HD Pro + 410428
9   iShowU HD Pro                       0x00066434 iShowU HD Pro + 414772
10  iShowU HD Pro                       0x00064cef iShowU HD Pro + 408815
11  iShowU HD Pro                       0x0005be79 iShowU HD Pro + 372345
1
```
---

#### ticket_id=60713, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic
Version:2180

iShowU HD was unable to capture. Unable to start capture. - Cannot find display ID 2077808381 in the metadata: (
        {
        canCreateContextOnCard = 1;
        card = "NVIDIA GeForce GT 650M OpenGL Engine";
        displayID = 69675266;
        displayIsInMirrorSet = 0;
        displayIsOnline = 1;
        displayMask = 4;
        frame = "NSRect: {{0, 0}, {1440, 900}}";
        height = 900;
        kSGAssociatedOpenGLContext = 0;
        matchedToScreen = 1;
        "origin.x" = 0;
        "origin.y" = 0;
        renderers =         (
                        {
                accelerated = 1;
                online = 1;
                rendererID = 16918311;
                sampleModes = 2;
                supportsAlphaSamples = 2;
                "texture.memory" = 1024;
                "video.memory" = 1024;
            },
                        {
                accelerated = 0;
                online = 1;
                rendererID = 16909312;
                sampleModes = 1;
                supportsAlphaSamples = 1;
                "texture.memory" = 0;
                "video.me
```
---

#### ticket_id=60735, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic

Version:2270

 

iShowU HD was unable to capture. Unable to start capture. - *** Can't add a nil AVCaptureInput

 

Exception Trace:

0   CoreFoundation                      0x9397025c __raiseError + 453

1   libobjc.A.dylib                     0xa6d63c23 objc_exception_throw + 273

2   AVFoundation                        0x9004ce34 -[AVCaptureSession _addInputWithNoConnections:] + 645

3   AVFoundation                        0x9002283f -[AVCaptureSession addInput:] + 143

4   SWBAVFoundation                     0x00418f6a -[SWBAVClippingCaptureImplementation setRecordOtherAudioDevice:] + 689

5   iShowU HD Classic                   0x00038749 -[Capture resetAudioRecorder] + 5497

6   iShowU HD Classic                   0x0003b552 -[Capture rebuildEntirePipeline:] + 5058

7   iShowU HD Classic                   0x0003265f -[Capture initWithPreset:recordingsController:viewDelegate:previewMode:finalName:] + 1231

8   iShowU HD Classic                   0x0009159e -[UserPresetsController startOrReinitializeCaptureSession] + 670

9   iShowU HD Classic                   0x00092534 -[UserPresetsController select
```
---

#### ticket_id=60804, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic
Version:2270

iShowU HD was unable to capture. Unable to start capture. - *** Can't add a nil AVCaptureInput

Exception Trace:
0   CoreFoundation                      0x9397025c __raiseError + 453
1   libobjc.A.dylib                     0xa6d7dc23 objc_exception_throw + 273
2   AVFoundation                        0x9004ce34 -[AVCaptureSession _addInputWithNoConnections:] + 645
3   AVFoundation                        0x9002283f -[AVCaptureSession addInput:] + 143
4   SWBAVFoundation                     0x003f8f6a -[SWBAVClippingCaptureImplementation setRecordOtherAudioDevice:] + 689
5   iShowU HD Classic                   0x000d0749 -[Capture resetAudioRecorder] + 5497
6   iShowU HD Classic                   0x000d3552 -[Capture rebuildEntirePipeline:] + 5058
7   iShowU HD Classic                   0x000ca65f -[Capture initWithPreset:recordingsController:viewDelegate:previewMode:finalName:] + 1231
8   iShowU HD Classic                   0x0012959e -[UserPresetsController startOrReinitializeCaptureSession] + 670
9   iShowU HD Classic                   0x0012a534 -[UserPresetsController selectionChanged] + 196
```
---

#### ticket_id=60805, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic
Version:1567

iShowU HD was unable to capture. Unable to start capture. The underlying reason was *** Can't add a nil AVCaptureInput.

Exception Trace:
0   CoreFoundation                      0x9397029c __raiseError   453
1   libobjc.A.dylib                     0xa6c46c23 objc_exception_throw   273
2   AVFoundation                        0x9004ce34 -[AVCaptureSession _addInputWithNoConnections:]   645
3   AVFoundation                        0x9002283f -[AVCaptureSession addInput:]   143
4   SWBAVFoundation                     0x0a7f5544 -[SWBAVClippingCaptureImplementation setRecordOtherAudioDevice:]   1332
5   iShowU HD Classic                   0x0000ed38 -[Capture resetAudioRecorder]   5304
6   iShowU HD Classic                   0x0001149a -[Capture rebuildEntirePipeline:]   4010
7   iShowU HD Classic                   0x0000927f -[Capture initWithPreset:recordingsController:viewDelegate:previewMode:finalName:]   1231
8   iShowU HD Classic                   0x00066094 -[UserPresetsController startOrReinitializeCaptureSession]   660
9   iShowU HD Classic                   0x0006b1ba -[UserPresetsControll
```
---

#### ticket_id=60936, comment_idx=5
**Role:** user
**Preview (first 1200 chars):**
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic
Version:2207

iShowU HD was unable to capture. Unable to start capture. - *** Can't add a nil AVCaptureInput

Exception Trace:
0   CoreFoundation                      0x9397027c __raiseError + 453
1   libobjc.A.dylib                     0xa6c44c23 objc_exception_throw + 273
2   AVFoundation                        0x9004ce34 -[AVCaptureSession _addInputWithNoConnections:] + 645
3   AVFoundation                        0x9002283f -[AVCaptureSession addInput:] + 143
4   SWBAVFoundation                     0x004b2fc6 -[SWBAVClippingCaptureImplementation setRecordOtherAudioDevice:] + 689
5   iShowU HD Classic                   0x000e4949 -[Capture resetAudioRecorder] + 5497
6   iShowU HD Classic                   0x000e7752 -[Capture rebuildEntirePipeline:] + 5058
7   Foundation                          0x951f16e3 __NSFireDelayedPerform + 489
8   CoreFoundation                      0x93868fcd __CFRUNLOOP_IS_CALLING_OUT_TO_A_TIMER_CALLBACK_FUNCTION__ + 19
9   CoreFoundation                      0x93868a6b __CFRunLoopDoTimer + 912
10  CoreFoundation                      0x9386855c __CFRunLoopDoTimers + 343
11  Core
```
---

#### ticket_id=61328, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic
Version:2280

iShowU HD was unable to capture. Unable to start capture. - *** Can't add a nil AVCaptureInput

Exception Trace:
0   CoreFoundation                      0x9397029c __raiseError + 453
1   libobjc.A.dylib                     0xa6c5fc23 objc_exception_throw + 273
2   AVFoundation                        0x9004ce34 -[AVCaptureSession _addInputWithNoConnections:] + 645
3   AVFoundation                        0x9002283f -[AVCaptureSession addInput:] + 143
4   SWBAVFoundation                     0x003eaf0a -[SWBAVClippingCaptureImplementation setRecordOtherAudioDevice:] + 689
5   iShowU HD Classic                   0x000264e9 -[Capture resetAudioRecorder] + 5497
6   iShowU HD Classic                   0x000292f2 -[Capture rebuildEntirePipeline:] + 5058
7   Foundation                          0x951f26e3 __NSFireDelayedPerform + 489
8   CoreFoundation                      0x93868fad __CFRUNLOOP_IS_CALLING_OUT_TO_A_TIMER_CALLBACK_FUNCTION__ + 19
9   CoreFoundation                      0x93868a4b __CFRunLoopDoTimer + 912
10  CoreFoundation                      0x9386853c __CFRunLoopDoTimers + 343
11  Core
```
---

#### ticket_id=62076, comment_idx=2
**Role:** user
**Preview (first 1200 chars):**
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic
Version:2280

iShowU HD was unable to capture. Unable to start capture. - Unable to locate /Users/richardparadise/Desktop/iShowU HD.app/Contents/Resources/H264.video-settings

Exception Trace:
0   CoreFoundation                      0x939712d4 __raiseError + 453
1   libobjc.A.dylib                     0xa6d65c23 objc_exception_throw + 273
2   CoreFoundation                      0x938fd45d +[NSException raise:format:] + 100
3   SWBLegacy                           0x007a978b +[SavedSettings loadFromBundle:named:vidSettings:] + 355
4   iShowU HD Classic                   0x001fa10d -[SWBAVSettingsMapping videoSettingsObjectForSWBAVFKey:] + 285
5   iShowU HD Classic                   0x001fa667 -[SWBAVSettingsMapping convertVideoSettings:] + 71
6   iShowU HD Classic                   0x001fa718 -[SWBAVSettingsMapping convertVideoSettingsToSWBAVFCompatible:] + 40
7   iShowU HD Classic                   0x0004f11d -[Preset videoFormatSettings] + 125
8   iShowU HD Classic                   0x00045081 -[Capture rebuildEntirePipeline:] + 4433
9   Foundation                          0x951f36a3 __NSFireDelayedPerform 
```
---

#### ticket_id=65498, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic
Version:2180

iShowU HD was unable to capture. Unable to start capture. - Cannot find display ID 2077808381 in the metadata: (
        {
        canCreateContextOnCard = 1;
        card = "NVIDIA GeForce GT 650M OpenGL Engine";
        displayID = 69675266;
        displayIsInMirrorSet = 0;
        displayIsOnline = 1;
        displayMask = 4;
        frame = "NSRect: {{0, 0}, {1440, 900}}";
        height = 900;
        kSGAssociatedOpenGLContext = 0;
        matchedToScreen = 1;
        "origin.x" = 0;
        "origin.y" = 0;
        renderers =         (
                        {
                accelerated = 1;
                online = 1;
                rendererID = 16918311;
                sampleModes = 2;
                supportsAlphaSamples = 2;
                "texture.memory" = 1024;
                "video.memory" = 1024;
            },
                        {
                accelerated = 0;
                online = 1;
                rendererID = 16909312;
                sampleModes = 1;
                supportsAlphaSamples = 1;
                "texture.memory" = 0;
                "video.me
```
---

#### ticket_id=65553, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic
Version:2280

iShowU HD was unable to capture. Unable to start capture. - *** Can't add a nil AVCaptureInput

Exception Trace:
0   CoreFoundation                      0x939712d4 __raiseError + 453
1   libobjc.A.dylib                     0xa6d9cc23 objc_exception_throw + 273
2   AVFoundation                        0x9004ce34 -[AVCaptureSession _addInputWithNoConnections:] + 645
3   AVFoundation                        0x9002283f -[AVCaptureSession addInput:] + 143
4   SWBAVFoundation                     0x004b5f0a -[SWBAVClippingCaptureImplementation setRecordOtherAudioDevice:] + 689
5   iShowU HD Classic                   0x001004e9 -[Capture resetAudioRecorder] + 5497
6   iShowU HD Classic                   0x001032f2 -[Capture rebuildEntirePipeline:] + 5058
7   iShowU HD Classic                   0x000fa3ff -[Capture initWithPreset:recordingsController:viewDelegate:previewMode:finalName:] + 1231
8   iShowU HD Classic                   0x0015933e -[UserPresetsController startOrReinitializeCaptureSession] + 670
9   iShowU HD Classic                   0x0015a2d4 -[UserPresetsController selectionChanged] + 196
```
---

#### ticket_id=65565, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic
Version:2270

iShowU HD was unable to capture. Unable to start capture. - *** Can't add a nil AVCaptureInput

Exception Trace:
0   CoreFoundation                      0x9397025c __raiseError + 453
1   libobjc.A.dylib                     0xa6d64c23 objc_exception_throw + 273
2   AVFoundation                        0x9004ce34 -[AVCaptureSession _addInputWithNoConnections:] + 645
3   AVFoundation                        0x9002283f -[AVCaptureSession addInput:] + 143
4   SWBAVFoundation                     0x003a1f6a -[SWBAVClippingCaptureImplementation setRecordOtherAudioDevice:] + 689
5   iShowU HD Classic                   0x0007a749 -[Capture resetAudioRecorder] + 5497
6   iShowU HD Classic                   0x0007d552 -[Capture rebuildEntirePipeline:] + 5058
7   iShowU HD Classic                   0x0007465f -[Capture initWithPreset:recordingsController:viewDelegate:previewMode:finalName:] + 1231
8   iShowU HD Classic                   0x000d359e -[UserPresetsController startOrReinitializeCaptureSession] + 670
9   iShowU HD Classic                   0x000d4534 -[UserPresetsController selectionChanged] + 196
```
---

#### ticket_id=65971, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic
Version:1305

iShowU HD was unable to capture. Unable to start capture. The underlying reason was Shader validation error: Validation Failed: Current draw framebuffer is invalid.
.

Exception Trace:
0   CoreFoundation                      0x93836c82 __raiseError + 146
1   libobjc.A.dylib                     0xa680b346 objc_exception_throw + 273
2   CoreFoundation                      0x93836bc5 +[NSException raise:format:] + 101
3   SWBLegacy                           0x0036dec3 +[LegacyOpenGLGraphics raiseForGlObject:withErrorFormat:context:] + 159
4   SWBLegacy                           0x0036d8cd +[LegacyOpenGLGraphics makeShaderProgram:context:] + 809
5   iShowU HD Classic                   0x000eb61e -[ScreenGrabber setupOpenGLContexts] + 2046
6   iShowU HD Classic                   0x000ebd32 -[ScreenGrabber initWithController:] + 626
7   iShowU HD Classic                   0x000bb6f8 -[CapturePipelineController initWithOutputSize:usingYUV:captureRate:withCaptureRectProvider:withDiskMode:variableFrameDurations:lowCPUMode:withMovieFileName:intoMovie:previewMode:usingVideoSettings:] + 312
8   iShowU HD 
```
---

#### ticket_id=67276, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic
Version:2280

iShowU HD was unable to capture. Unable to start capture. - *** Can't add a nil AVCaptureInput

Exception Trace:
0   CoreFoundation                      0x939712d4 __raiseError + 453
1   libobjc.A.dylib                     0xa6d9dc23 objc_exception_throw + 273
2   AVFoundation                        0x9004ce34 -[AVCaptureSession _addInputWithNoConnections:] + 645
3   AVFoundation                        0x9002283f -[AVCaptureSession addInput:] + 143
4   SWBAVFoundation                     0x0044ef0a -[SWBAVClippingCaptureImplementation setRecordOtherAudioDevice:] + 689
5   iShowU HD Classic                   0x000aa4e9 -[Capture resetAudioRecorder] + 5497
6   iShowU HD Classic                   0x000ad2f2 -[Capture rebuildEntirePipeline:] + 5058
7   Foundation                          0x951f36b3 __NSFireDelayedPerform + 489
8   CoreFoundation                      0x93869efd __CFRUNLOOP_IS_CALLING_OUT_TO_A_TIMER_CALLBACK_FUNCTION__ + 19
9   CoreFoundation                      0x9386999b __CFRunLoopDoTimer + 912
10  CoreFoundation                      0x9386948c __CFRunLoopDoTimers + 343
11  Core
```
---

#### ticket_id=68768, comment_idx=2
**Role:** user
**Preview (first 1200 chars):**
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic
Version:2280

iShowU HD was unable to capture. Unable to start capture. - *** Can't add a nil AVCaptureInput

Exception Trace:
0   CoreFoundation                      0x9397029c __raiseError + 453
1   libobjc.A.dylib                     0xa6c7cc23 objc_exception_throw + 273
2   AVFoundation                        0x9004ce34 -[AVCaptureSession _addInputWithNoConnections:] + 645
3   AVFoundation                        0x9002283f -[AVCaptureSession addInput:] + 143
4   SWBAVFoundation                     0x0041bf0a -[SWBAVClippingCaptureImplementation setRecordOtherAudioDevice:] + 689
5   iShowU HD Classic                   0x0003a4e9 -[Capture resetAudioRecorder] + 5497
6   iShowU HD Classic                   0x0003d2f2 -[Capture rebuildEntirePipeline:] + 5058
7   iShowU HD Classic                   0x000343ff -[Capture initWithPreset:recordingsController:viewDelegate:previewMode:finalName:] + 1231
8   iShowU HD Classic                   0x0009a51f -[UserPresetsController countdownTimer] + 303
9   iShowU HD Classic                   0x0009a646 -[UserPresetsController incrementFadeCount:] + 54
10  libobjc.A.dy
```
---

#### ticket_id=100735, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic
Version:1888

iShowU HD was unable to capture. Unable to start capture. - *** Can't add a nil AVCaptureInput

Exception Trace:
0   CoreFoundation                      0x93970a14 __raiseError + 453
1   libobjc.A.dylib                     0xa6d6ac23 objc_exception_throw + 273
2   AVFoundation                        0x9004ce34 -[AVCaptureSession _addInputWithNoConnections:] + 645
3   AVFoundation                        0x9002283f -[AVCaptureSession addInput:] + 143
4   SWBAVFoundation                     0x003fbf5f -[SWBAVClippingCaptureImplementation setRecordOtherAudioDevice:] + 702
5   iShowU HD Classic                   0x000d7961 -[Capture resetAudioRecorder] + 5489
6   iShowU HD Classic                   0x000da821 -[Capture rebuildEntirePipeline:] + 5505
7   iShowU HD Classic                   0x000d18ef -[Capture initWithPreset:recordingsController:viewDelegate:previewMode:finalName:] + 1231
8   iShowU HD Classic                   0x00130fde -[UserPresetsController startOrReinitializeCaptureSession] + 670
9   iShowU HD Classic                   0x00131f8b -[UserPresetsController selectionChanged] + 203
```
---
## Category 4: Paddle Bot Conversations
**Count: 12 rows** (subset of Category 1)
### Pattern
```
Paddle Bot: Hi, I'm Kino, your virtual assistant...
Paddle Bot: [Button]Why do I have a charge from Paddle?...
Buyer: I'd like a refund
Paddle Bot: Let me take a look at that.
...
```
### Why Noise
- Reseller chatbot interaction not part of support conversation
- Adds no training value
- Includes internal Paddle flow controls (`[Button]`, `[Custom]payload=`)

### Resolved Instances with Payloads

#### ticket_id=63247, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Request regarding order 19128739

Hi Sabra,
Thank you for your inquiry.
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your request to their support team who will be better able to address this concern. They will follow up shortly.
Just a quick note for the developer - Please assist Sabra with the issue described below.

- Customer Email: jeff@sideroad.media
- Order Number: 19128739
- Request:The buyer would like a refund for the charge.
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with transaction details and simple issues.

Paddle Bot: 
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: 
refund

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?

Buyer: 
i didn't

Paddle Bot: I see. Sorry about that.

Paddle Bot: Where are you seeing a charge from us?
[Button]Credit card | Paypal

Buyer: 
Credit card

Paddle Bot: What's the 
last 4 digits of the card
 used for the order?

Buyer: 
1028

Paddle Bot: And the transac
```
---

#### ticket_id=67361, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Request regarding order 24055420

Hi Marcus,

Thank you for your inquiry.

Paddle acts as a reseller of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for the developer - Please assist Marcus with the issue
described below.


- Customer Email: mjamesw1987@gmail.com
- Order Number: 24055420
- Request:The buyer would like a refund for the charge.
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: i need a refund please for ishowu

Paddle Bot: Can you confirm which of these you mean?
[Button]I'd like to request a refund. | I have a question about VAT. | none of
those

Buyer: I'd like to request a refund.

Paddle Bot: Got it.

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?
[Button]

Buyer: mjamesw1987@gmail.com

P
```
---

#### ticket_id=67377, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Request regarding order 24104980

Hi Karriem,

Thank you for your inquiry.

Paddle acts as a reseller of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for the developer - Please assist Karriem with the issue
described below.


- Customer Email: cashrules20@icloud.com
- Order Number: 24104980
- Request:The buyer would like a refund for the charge.
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: how do I receive a refund for purchase?

Paddle Bot: Can you confirm which of these you mean?
[Button]I'd like to request a refund. | I have a question about VAT. | none of
those

Buyer: I'd like to request a refund.

Paddle Bot: Got it.

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?
[Button]

Buyer: cashrules20@icl
```
---

#### ticket_id=67757, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Request regarding order 25566250

Hi Anders,

Thank you for your inquiry.

Paddle acts as a reseller of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for the developer - Please assist Anders with the issue
described below.


- Customer Email: anders@thinque.com.au
- Order Number: 25566250
- Request:The buyer would like a refund for the charge.
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: Can you provide a refund

Paddle Bot: Can you confirm which of these you mean?
[Button]I have a question about VAT. | I'd like to request a refund. | none of
those

Buyer: I'd like to request a refund.

Paddle Bot: Got it.

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?
[Button]

Buyer: anders@thinque.com.au

Paddle Bot
```
---

#### ticket_id=67797, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Request regarding order 25765668

Hi Benjamin,

Thank you for your inquiry.

Paddle acts as a reseller of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for the developer - Please assist Benjamin with the issue
described below.


- Customer Email: cecchiniba80@gmail.com
- Order Number: 25765668
- Request:The buyer would like a refund for the charge.
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: Hey Kino! I need a full refund for my purchase of IShowU Instant

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?
[Button]

Buyer: cecchiniba80@gmail.com

Paddle Bot: I need the purchase amount, please.

Buyer: $24.00

Paddle Bot: It looks like you purchased iShowU Instant from shinywhitebox ltd on
May 25th 2021 for
```
---

#### ticket_id=67810, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Request regarding order 25823711

Hi Bell,

Thank you for your inquiry.

Paddle acts as a reseller of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for the developer - Please assist Bell with the issue
described below.


- Customer Email: kswack@gmail.com
- Order Number: 25823711
- Request:The buyer would like a refund for the charge.
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: I would like a refund

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?
[Button]

Buyer: kswack@gmail.com

Paddle Bot: I need the purchase amount, please.

Buyer: 79.00

Paddle Bot: It looks like you purchased iShowU Instant (+ Advanced Features) and
iShowU Studio 2 from shinywhitebox ltd on May 27th 2021 for $79.00.

Paddle Bot: 
```
---

#### ticket_id=67957, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Request regarding order 26406609

Hi Bernard,

Thank you for your inquiry.

Paddle acts as a reseller of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for the developer - Please assist Bernard with the issue
described below.


- Customer Email: bpollardjr31@gmail.com
- Order Number: 26406609
- Request:The buyer would like a refund for the charge.
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: I need to the purchase I just made canceled

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?
[Button]

Buyer: bpollardjr31@gmail.com

Paddle Bot: I need the purchase amount, please.

Buyer: 42.80

Paddle Bot: It looks like you purchased Instant + Advanced Features from
shinywhitebox ltd on June 18th 2021 for $42.80.


```
---

#### ticket_id=68460, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Request regarding order 28575453

Hi KIM,

Thank you for your inquiry.

Paddle acts as a reseller of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for the developer - Please assist KIM with the issue described
below.


- Customer Email: jjdj0414@naver.com
- Order Number: 28575453
- Request:The buyer would like a refund for the charge.
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: I want to get a refund

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?
[Button]

Buyer: jjdj0414@naver.com, and i don't have Account this site

Paddle Bot: No problem. Let's try another way.

Paddle Bot: What's the last 4 digits of the card used for the order?

Buyer: thank you very much. 9308

Paddle Bot: You're welcome!

Paddl
```
---

#### ticket_id=68662, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Request regarding order 29628011

Hi Cho,

Thank you for your inquiry.

Paddle acts as a reseller of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for the developer - Please assist Cho with the issue described
below.


- Customer Email: 0209ysc@gmail.com
- Order Number: 29628011
- Request:The buyer would like a refund for the charge.
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: After using the free service for 14 days, I thought the payment would be
automatic, but it was paid immediately. None of the services have been used yet.
I would like to get a refund for this.

Paddle Bot: One sec while I pull that up
[Button]

Paddle Bot: What email address did you use for the order?
[Button]

Buyer: 0209ysc@gmail.com

Paddle Bot: I need the purchase amount, plea
```
---

#### ticket_id=100774, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Request regarding order 52799754

Hi there,

Thank you for your inquiry.

Paddle acts as a reseller of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for shinywhitebox ltd - Please assist with the issue described
below.


- Customer Email: vladimir.g.co@ya.ru
- Order/Subscription Number: 52799754
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: I want to make refund

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?

Buyer: vladimir.g.co@ya.ru

Paddle Bot: I need the purchase amount, please.

Buyer: 18

Paddle Bot:
[Custom]payload=
PAYMENT SEARCH RESULT


Paddle Bot: In order to help you with your transaction, I need to verify your
email first by emailing you a one-time passcode.

Paddle Bot: Your one-time pass
```
---

#### ticket_id=105574, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Request regarding order 53437918

Hi Falyn,

Thank you for your inquiry.

Paddle acts as a reseller of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for shinywhitebox ltd - Please assist Falyn with the issue
described below.


- Customer Email: butterflyfromvenus@gmail.com
- Order/Subscription Number: 53437918
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: I'd like to request a refund

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?

Buyer: butterflyfromvenus@gmail.com

Paddle Bot: I need the purchase amount, please.

Buyer: 24

Paddle Bot:
[Custom]payload=
PAYMENT SEARCH RESULT


Paddle Bot: In order to help you with your transaction, I need to verify your
email first by emailing you a one-time passcode.

```
---

#### ticket_id=107870, comment_idx=1
**Role:** user
**Preview (first 1200 chars):**
```
Subject: Request regarding transaction ID: 61195266-105973582

Hi there,

Thank you for your inquiry.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your request to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for shinywhitebox ltd - Please assist with the issue described below.


- Customer Email: rlawlgusgkdl@naver.com
- Order/Subscription Number: 61195266
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: Refund

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?

Buyer: I want cancel.

Paddle Bot: One sec while I pull that up

Paddle Bot: What email address did you use for the order?

Buyer: rlawlgusgkdl@naver.com

Paddle Bot: I need the purchase amount, please.

Buyer: 18,967원

Paddle Bot: Sorry, I'm not sure how to handle that. Can you rephrase pl
```
---
