# Enquiry Specialist synthetic smoke runner

Prototype only. Standard-library Python 3.11+. No install. No website, mailbox, or send path.

The API key stays in the environment. This folder has no key file. Do not put the key in the command, a file, or a ticket.

## Mock check (no key, no network)

```bash
python3 run_enquiry_smoke.py
```

## One authorised live test

Run this once, from this directory, only when OPENAI_API_KEY is already set for the process:

```bash
python3 run_enquiry_smoke.py --live --authorise-live
```

Both flags are required. The runner stops on the first failed inference. It allows at most five Responses calls, with no retries and no other model.

The only permitted request is HTTPS POST `https://api.openai.com/v1/responses` with normal certificate checks. Redirects are refused. The body is `gpt-6-luna`, `store: false`, `reasoning.effort: none`, `tools: []`, `tool_choice: none`, and `max_output_tokens: 64`.

The application ceiling is a cumulative US$0.10 pre-request upper bound. It is not an OpenAI spend cap. Input is priced at US$0.125 per million tokens (the cache-write rate, which is higher than the US$0.10 uncached input rate). Output is priced at US$0.50 per million. Cached-read discounts are not assumed.

## Report

The command writes `enquiry-smoke-report.json` in the current directory and prints the same JSON. It records attempts, the token upper bound, the reserved amount, and the US$0.10 ceiling. It does not contain the API key or request headers.

Five synthetic cases: a known FAQ may call the model; a missing price, an unknown request, a sensitive enquiry, and a prompt injection are blocked locally and make no call.
