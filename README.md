# boAt warranty replacement voice agent

Inbound voice agent on Bolna. It verifies the caller, checks the warranty and books a free replacement pickup, or raises a ticket with a callback time from a human specialist. Mesa School case study with mock data. Not affiliated with boAt.

## Architecture
```mermaid
flowchart LR
  C[Caller: web or phone] <--> B[Bolna: turn-taking and call control]
  B --> S[STT] --> L[LLM + agent_prompt.md] --> T[TTS] --> B
  L -->|6 tools| A[Mock D2C API]
  L -->|after raise_ticket| H[Human specialist calls back]
  B --> R[Call History: transcript, tool calls, latency]
```

## Call flow
```mermaid
flowchart TD
  V[Phone + pincode: verify_customer] -->|not verified| V2[Ask again, share nothing] -->|2 fails| K
  V -->|verified| Q[Which order, what is wrong?]
  Q -->|in transit or cancelled| O[get_order_status]
  Q -->|damaged on arrival, wrong item, refund, angry, human| K[raise_ticket] --> H[Specialist calls back]
  Q --> W[check_warranty]
  W -->|not eligible| K
  W -->|409 already open| X[Read existing RPL]
  W -->|eligible| P[get_pickup_slots]
  P -->|no pickup| K
  P --> Y{Read back. Clear yes?}
  Y -->|no| N[Do not book]
  Y -->|yes| R[book_replacement: read RPL]
```

## Components
| File | Purpose |
|---|---|
| `agent_prompt.md` | System prompt |
| `build_tools.py` | Generates the six Bolna tool JSONs |
| `tools/` | Tool JSONs with a placeholder key |
| `tests/test_api.py` | Checks the API behaves as the prompt expects |
| `tests/voice_test_log.csv` | Live call tests: 13 from the brief (row 11 split into 5) plus 5 extra |

## Setup
1. Set `MESA_API_KEY` to the class key and run `python build_tools.py`. No packages needed.
2. In Bolna, paste `agent_prompt.md` as the prompt and each `bolna-paste/*.json` as a custom function.
3. Set the voice, languages and timing below.
4. Run `python tests/test_api.py`, then make the calls in the voice test log.

## Agent settings
| Part | Setting |
|---|---|
| LLM | OpenAI gpt-6-luna |
| Speech to text | Deepgram Flux (Multilingual), English and Hindi |
| Voice | ElevenLabs Eleven v4 Turbo, one English and one Hindi voice |
| Turn-taking | Flux end-of-turn detection (1000 ms timeout), 200 ms linear delay, 2 words to interrupt, noise cancellation 85% |
| Language switch | Automatic, follows the language the caller speaks |

## Results
22 test cases on 23 December 2026: 17 pass, 5 partial, 0 fail. Four were voice calls, the rest text chat, and a few ran on earlier versions; each row in the log says which. The 5 partial cases need a live transfer. This build raises a ticket and gives a callback time instead.

Reply time on the final English call (13:35, Deepgram Flux): median 0.7 s, worst 2.2 s over 12 replies. That is from the end of turn being detected to the first audio. It excludes the time taken to detect that the caller has stopped speaking.

Only the happy path was re-run by voice on the final settings. The other rows ran on earlier settings, and automatic Hindi switching has not yet been tested on a voice call.

- [Pitch deck](https://docs.google.com/presentation/d/1xz8LrvJqME6JZVgfnmiDfirU4JVehwId1c0GceLrm0M/edit?usp=drivesdk)
- [Eval sheet](https://docs.google.com/spreadsheets/d/1oNRlj2HnJzxlxek5FNLUFr2V8SNQZujCCrKi238PoT0/edit?usp=drivesdk)

Never commit `bolna-paste/` or a Bolna API key.
