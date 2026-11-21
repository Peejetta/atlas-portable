# YouTube Shorts analysis — @ThatAIBlokeAU

Draft only. Nothing on the channel was changed. Figures were read from public YouTube pages on Tuesday 17 Nov 2026, between about 8:03 and 8:07 am Australia/Brisbane (AEST, UTC+10).

## Channel snapshot (public About page)

| Field | Public value |
|---|---|
| Display name | PJ |
| Handle | [@ThatAIBlokeAU](https://www.youtube.com/@ThatAIBlokeAU) |
| Channel ID | `UCS5ZDpKTMSRu4raFxxhPLlg` |
| Description | Just a bloke doin AI stuff |
| Subscribers | 6 |
| Channel views (About) | 3,026 |
| Joined | 9 Nov 2026 |
| Banner | None. The About/header data had a profile image only, no banner asset. That matches what PJ said. |
| Profile image | Current public avatar is a real photo of PJ (saved under `youtube/refs/youtube-avatar-current.jpg` for reference). |

The channel display name is still just "PJ". The site, other socials and the drafted banners use "That AI Bloke". That is a draft note only. Nothing was renamed.

## How the numbers were collected

The TubeAlfred YouTube connector was tried first (`youtube_channel_about`, `youtube_channel_get`, `youtube_channel_shorts`) and returned HTTP 402: insufficient credits (0 available). No TubeAlfred data was used.

Public sources used instead, all fetched the same morning:

- Channel home, About and Shorts tabs: `https://www.youtube.com/@ThatAIBlokeAU` (and `/about`, `/shorts`)
- Official channel RSS: `https://www.youtube.com/feeds/videos.xml?channel_id=UCS5ZDpKTMSRu4raFxxhPLlg`
- Public watch pages for each live Short, plus two older IDs from saved posting notes

Views, likes, titles, publish times and durations below come from those public pages. Likes also matched the RSS `media:starRating` count. Spoken first lines come from the saved caption/script files for the cut that is live, not from a live transcript fetch.

**Part 2 views disagreed across YouTube surfaces** at fetch time: Shorts tab 593, RSS 583, watch-page `videoDetails` 539. The other six Shorts were consistent across those surfaces. Ranking is unchanged either way. In the table, Part 2 shows all three public figures so none of them is treated as exact.

Comment counts were not taken from a loaded comment thread. They come from the comments-panel header on the public watch page (`contextualInfo`). Fridge showed "2", Day 2 showed "1". The other five had no count in that header, which is YouTube's usual pattern when there are no comments. Those five are marked "0 shown", not independently verified by opening the thread.

The About page's 3,026 lifetime channel views is a little lower than the sum of the per-Short view figures (about 3,272 if Day 2 is counted at 539, or about 3,326 at 593). That gap is left as a source mismatch. No number was invented to close it.

## Live Shorts, ranked by views

The Shorts tab listed **7** public Shorts and no continuation token, so this is the full live set as of the fetch. Two earlier IDs from saved posting notes are now unavailable and are listed under Replaced videos.

Times below are converted from the watch-page timestamps (which carried a -08:00 / UTC offset) into Australia/Brisbane (AEST, UTC+10).

| Rank | Title | Published (AEST) | Length | Views | Likes | Comments | Format | URL |
|---:|---|---|---:|---:|---:|---:|---|---|
| 1 | Turn a fridge photo into dinner ideas with ChatGPT | 14 Nov 2026, 11:12 am | 39s | 1,307 | 9 | 2 (header) | Tutorial | https://youtube.com/shorts/99iQcmLDjm8 |
| 2 | Can AI agents build a real side income? Day 1 | 15 Nov 2026, 8:39 am | 43s | 1,115 | 8 | 0 shown | Story series | https://youtube.com/shorts/puG2vfLKPBE |
| 3 | Can AI agents build a real side income? Day 2 | 16 Nov 2026, 7:47 am | 63s | 539 watch / 583 RSS / 593 Shorts tab | 7 | 1 (header) | Story series | https://youtube.com/shorts/5d-aPaH3Gec |
| 4 | Turn a garage photo into a 20-minute workout with ChatGPT | 14 Nov 2026, 4:19 pm | 40s | 241 | 0 | 0 shown | Tutorial | https://youtube.com/shorts/TSN86QYQglw |
| 5 | Same script. Same voice. Who made it better? | 13 Nov 2026, 8:39 am | 62s | 56 | 0 | 0 shown | Tool comparison | https://youtube.com/shorts/HVWCb8DxsbQ |
| 6 | Websites are hiding messages for AI agents. | 13 Nov 2026, 7:08 pm | 36s | 7 | 0 | 0 shown | News / reveal | https://youtube.com/shorts/wbHtbgGutBc |
| 6 | How to check what ChatGPT says about your business | 12 Nov 2026, 7:39 am | 50s | 7 | 0 | 0 shown | Tutorial (B2B) | https://youtube.com/shorts/6PJeu-OzGRY |

### Spoken first line (from the saved cut, not a live transcript)

| Short | First line |
|---|---|
| Fridge | Got a fridge full of random stuff and no idea what to cook? |
| Day 1 (live v2) | I gave a team of AI agents one job: help me build a real side income. Day 1. |
| Day 2 | Day 2 of seeing if a team of AI agents can build me a real side income. |
| Workout | Got gear in the garage but no idea what to do with it? |
| MPT vs Grok v2 | Wanna make AI videos in your own voice? Here's how I did it. |
| Hidden text | Websites are hiding messages for AI agents. |
| ChatGPT business check | ChatGPT might already be talking about your business. |

Day 1's live title and opening match the v2 cut (`part1-v2-words.json`), not the older v1 opening "A chatbot answers your question."

## Replaced or unavailable Shorts

These IDs appear in saved posting notes but the public watch page now returns "Video unavailable". No views, likes, comments, duration or first line could be read for them.

- `H8WdwzmapBA` — Part 1 v1, noted as posted to YouTube on 15 Nov 2026 around 7:20–7:34 am AEST, title at the time "What even is an AI agent? (Part 1 of 5)". Replaced by the live Day 1 Short `puG2vfLKPBE`.
- `8G9p0YBa2vw` — MPT vs agent v1, noted as posted 12 Nov 2026 at 3:49 pm AEST. Replaced by the live comparison Short `HVWCb8DxsbQ` on 13 Nov.

Part 3 is not on the channel yet.

## What the top performers share

Sample size is small: 7 live Shorts, an 8-day-old channel, 6 subscribers. The pattern is still clear enough to use.

1. **A concrete everyday payoff in the title.** The two biggest hits name a result people want: dinner from a fridge photo, and whether AI agents can build a side income. Abstract or insider titles lagged badly ("Websites are hiding messages for AI agents", "How to check what ChatGPT says about your business").
2. **A relatable problem hook, or a series question.** Fridge and workout both open with "Got [everyday mess] and no idea what to [do]?" Fridge ran away with it. The series uses a curiosity question in the title and a "Day N / follow for the next part" frame, and both published episodes are in the top 3.
3. **Length around 40 seconds for the big ones.** Fridge is 39s, Day 1 is 43s. Day 2 is doing well at 63s, but it is also younger (about 24 hours old at fetch, versus about 47 hours for Day 1 and about 69 hours for Fridge). The 62s tool-comparison and the 50s business-check did not take off. Short alone is not enough: hidden text is the shortest at 36s and has 7 views.
4. **Format: everyday tutorial and story series beat news and tool demos.** Fridge is a simple photo-in, useful-result-out tutorial. Day 1 and Day 2 are a personal story series. The news/reveal (hidden text, 7 views) and the A/B tool comparison (56 views) did not travel, even with a question title on the comparison. The first ChatGPT-business tutorial also stalled at 7 views. It is more B2B than everyday, and it went up when the channel was only a few days old, so age is a partial caveat, not the whole story. Hidden text has had more than three days and is still on 7.
5. **Same format, different topic, very different result.** Workout uses the same "photo in, plan out, watch this" shape as fridge, at almost the same length, posted the same day, and has 241 views against fridge's 1,307. Dinner is the more universal hook. For later tutorials, everyday household problems look safer than garage-gym or business-admin topics.

## How the same videos did on X

Taken from `/workspace/x-kickoff/metrics.csv`, `/workspace/x-kickoff/format-performance.md`, `/workspace/x-kickoff/posts-log.md` and the per-video `posted.md` files. X figures are impressions on @thataibloke, not views, and were last logged in the 17 Nov 2026 5:45 am AEST metrics row unless noted.

| YouTube Short | X counterpart | X result |
|---|---|---|
| Day 1 (`puG2vfLKPBE`, 1,115 views) | Part 1 v2 native video, posted about 8:00 am AEST on 16 Nov 2026 | **30 impressions, 1 like, 2 replies** as of 17 Nov 5:45 am AEST. Best original X post in that log, still tiny next to YouTube. |
| Day 2 (`5d-aPaH3Gec`, ~539–593 views) | Planned for the 9:30 pm AEST slot on 17 Nov, via intent link + `part2-v1-x.mp4` | **Not posted on X yet** as of this morning's notes. |
| Fridge (1,307 views) | Posting was left to PJ via an intent link + video | **No live X post or metrics found** in the saved logs. |
| Workout (241 views) | Same: intent link + `workout-tutorial-v2.mp4` | **No live X post or metrics found** in the saved logs. |
| Hidden text (7 views) | Was meant to go on X | **Never posted on X.** The 15 and 16 Nov metrics rows both say the hidden-text video did not go out. |
| MPT vs Grok v2 (56 views) | Posted to IG, TikTok, Facebook and YouTube on 12–13 Nov | **No X post or metrics found** for this video in the saved logs. |
| ChatGPT business check (7 views) | Attempted on 12 Nov | **Not posted on X.** The composer scrambled the text three times and the handover was dismissed. |

On the videos that can be compared, YouTube is well ahead of X. The cleanest pair is Part 1 v2: 1,115 public YouTube views versus 30 X impressions. Several of the other Shorts never landed on X at all, so this is not a full same-video test across every title.

## What to lean into for Part 4, Part 5 and AI does the 90s

- Keep the **story-series frame** (Day N, a reason to come back). That is already working, and it is the current brand series.
- Keep titles **specific and everyday**, more like fridge and "Can AI agents build a real side income?" than like "Websites are hiding messages…".
- Aim closer to **40 seconds** where the story still holds. Day 2 at 63s is fine, not a miss, but the two biggest so far are under 45s.
- For the 90s series, lead with a relatable hook and a try-it-yourself payoff (the Tamagotchi prompt on screen already points that way), not with a tool-comparison or a news-reveal shape.
- Everyday "take a photo, get something useful" tutorials are still the single biggest hit. If a one-off tutorial is added between series episodes, pick a household problem as broad as "what's for dinner", not a narrower gym or business-admin task.

## Sources

- Public YouTube About, Shorts tab, watch pages and channel RSS, fetched 17 Nov 2026 about 8:03–8:07 am AEST
- Saved spoken lines: `series/ai-agents/part1/part1-v2-words.json`, `series/ai-agents/part2/part2-v1-words.json`, `tutorials/fridge/captions.srt`, `tutorials/workout/captions.srt`, `mpt-vs-grok-v2/captions.srt`, `tutorials/hidden-text/script-approved.txt`, `tutorials/chatgpt-check-voice-v2-aussie.srt`
- X comparison: `/workspace/x-kickoff/metrics.csv`, `/workspace/x-kickoff/format-performance.md`, `/workspace/x-kickoff/posts-log.md`, and the `posted.md` files under `series/ai-agents` and `tutorials`
- TubeAlfred was unavailable (0 credits)
