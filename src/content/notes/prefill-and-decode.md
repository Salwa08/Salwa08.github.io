---
title: Where does the first token wait?
description: A timing question to carry into a prefill and decode experiment.
kind: Lab question
status: Open question
order: 2
---

## Mark three moments

For a streaming response, mark when the request is sent, when the first token arrives, and when each later token arrives. The gap before the first token includes work that later intervals may never see, including queueing and prompt processing.

If the prompt doubles in length, which interval changes? To make this a question the [inference lab](/lab/inference-engineering-lab/) can test, hold the output length fixed and measure on the same clock. Record whether prefix caching was active.
