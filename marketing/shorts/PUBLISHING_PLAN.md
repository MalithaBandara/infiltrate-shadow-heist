# Publishing plan: Dec 9, 2026 to Jan 9, 2027

TikTok and Instagram Reels (@infiltrate.shadow.heist), posted through Buffer. One short every
other day: TikTok first, the same file on Reels the next day. Times are Colombo (UTC+5:30),
alternating two slots to learn which works:

- **Slot A, 9:30 pm**: 11:00 New York, 16:00 London
- **Slot B, 4:30 pm**: 20:00 Tokyo, 11:00 London

Captions, hashtags and pinned comments for batch 1 are in [BATCH1_SCHEDULE.md](BATCH1_SCHEDULE.md);
scripts and recording notes in [SHORTS_PLAN.md](SHORTS_PLAN.md). No em dashes anywhere. AI voice
or AI person on screen means ticking the AI label on every platform.

## 1. Already sent to Buffer (batch 1)

Videos are served to Buffer from the `media` branch via GitHub Pages
(`https://malithabandara.github.io/infiltrate-shadow-heist/shorts/<id>.mp4`). Buffer has its own
copy of each.

| # | Short | TikTok | Instagram Reel | Status |
|---|---|---|---|---|
| 1 | near-miss | Tue Dec 9, ~2:30 am | Tue Dec 9, ~2:30 am | Sent with "share now" |
| 2 | would-you | Fri Dec 12, 4:30 pm | Sat Dec 13, 4:30 pm | Scheduled |
| 3 | dont-stand-up | Sun Dec 14, 9:30 pm | Mon Dec 15, 9:30 pm | Scheduled |
| 4 | hook-swing | Tue Dec 16, 4:30 pm | Wed Dec 17, 4:30 pm | Scheduled |
| 5 | storm-run | Thu Dec 18, 9:30 pm | Fri Dec 19, 9:30 pm | Scheduled |
| 6 | truck-run | Sat Dec 20, 4:30 pm | Sun Dec 21, 4:30 pm | Scheduled |
| 7 | story-1 | Mon Dec 22, 9:30 pm | Tue Dec 23, 9:30 pm | Scheduled |

Buffer's free plan allows 10 scheduled posts per channel, so batch 2 fits once a few of these
have gone out.

## 2. Batch 2: Dec 24 to Jan 9 (to make)

| # | Short | Format | Level | TikTok | Reel | Slot | Needs |
|---|---|---|---|---|---|---|---|
| 8 | laser-run | Perfect run | 04 | Wed Dec 24 | Thu Dec 25 | B | New take |
| 9 | attempt-37 | Fail counter | 03 | Fri Dec 26 | Sat Dec 27 | A | New takes (UI on) |
| 10 | sketch-to-silhouette | Before/after | Ch. 2 art | Sun Dec 28 | Mon Dec 29 | B | Render from `art/chapter2` drafts, no gameplay |
| 11 | ask-for-ideas | Comment bait | Any | Tue Dec 30 | Wed Dec 31 | A | Existing footage |
| 12 | puzzle-crate | Puzzle POV | 06 | Fri Jan 2 | Sat Jan 3 | B | New take |
| 13 | story-2 | Story serial | 10 | Sun Jan 4 | Mon Jan 5 | A | New take + voice |
| 14 | load-run | Mechanic | 09 | Tue Jan 6 | Wed Jan 7 | B | New take |
| 15 | best-of re-cut or reply | Re-edit / reply | Any | Thu Jan 8 | Fri Jan 9 | A | Pick after the Dec 23 review |

Draft captions (final copy goes in a BATCH2 sheet like batch 1):

- **laser-run**: Zero detections. No stops. Could you? / pinned: "How many tries for a clean run?"
- **attempt-37**: Attempt 37. It only gets worse. / pinned: "What attempt would you clear it on?"
- **sketch-to-silhouette**: From scribble to shipyard. Chapter 2 is coming. / pinned: "What should we build next?"
- **ask-for-ideas**: What gadget should the thief get in chapter 2? / pinned: "Best answer gets built."
- **puzzle-crate**: How do you get across? / pinned: "Got it before the reveal?"
- **story-2**: Part 2. Someone moved it. Fast. / pinned: "Who do you think is in the cell? Part 3 soon."
- **load-run**: The floor is off limits. / pinned: "Rain or shine, could you do it?"

Every caption ends with "Infiltrate: Shadow Heist, free on mobile." and five hashtags including
`#infiltrateshadowheist`.

## 3. Deadlines

| By | What |
|---|---|
| Dec 16 | First review: views, watch time, follows and Firebase installs from `tiktok` / `instagram` for near-miss, would-you, dont-stand-up. |
| Dec 19 | Record takes for laser-run, attempt-37, puzzle-crate, load-run and story-2 (`tools/media_capture_tool.ps1`, recording notes in SHORTS_PLAN.md). |
| Dec 20 | Story-2 voice line recorded or generated (AI voice means AI label). |
| Dec 21 | Shorts 8 to 14 added to `shorts.ts`, finals rendered (`npm run short -- all --final`), checked. |
| Dec 22 | Push finals to the `media` branch and schedule 8 to 11 in Buffer; 12 to 14 once slots free up. |
| Dec 23 | Second review: pick the best and worst performer of batch 1 for short 15 (re-cut with a new first second, or a reply-with-video to a good comment). |
| Jan 9 | Month review: keep formats that beat the median, drop the rest, plan batch 3. |

## 4. Every day a post goes out

- Pin the comment (Buffer can't) and answer early comments in the first hour.
- Optional: add a trending sound from the commercial library on TikTok and Reels by hand.

## 5. Open items

- **Instagram Play link doesn't open in Instagram's browser on Android.** Fix with a landing page
  on GitHub Pages using an `intent://` Play button, or keep the plain link.
- **TikTok bio link** needs the Business account's Website field.
- **iPhone campaign links** need the provider token from App Store Connect.
- **YouTube Shorts**: connect as Buffer's third channel and post the same files with the YouTube
  titles from POSTS.md.
- **1.1.8**: once level 2/4 fixes and the later first ad ship, a "we fixed it" short with
  before/after gameplay is worth one slot.
