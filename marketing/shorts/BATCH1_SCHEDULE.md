# Batch 1: TikTok and Instagram posting sheet

Seven finals in `marketing/playstore-video/out/shorts/` (1080x1920, 60 fps). Posted through
Buffer to TikTok and Instagram (@infiltrate.shadow.heist). TikTok first, the same file on Reels
the next day. Times are Colombo (UTC+5:30), alternating two slots so we can compare:

- **Slot A, 21:30**: 11:00 New York, 16:00 London (US and UK daytime)
- **Slot B, 16:30**: 20:00 Tokyo, 11:00 London (Japan evening)

None of these seven uses an AI voice or AI presenter, so no AI label is needed. No em dashes
anywhere.

## Links

| Use | Link |
|---|---|
| TikTok bio | `https://play.google.com/store/apps/details?id=com.infiltrate.shadowheist&referrer=utm_source%3Dtiktok` |
| Instagram bio, link 1 (Android) | `https://play.google.com/store/apps/details?id=com.infiltrate.shadowheist&referrer=utm_source%3Dinstagram` |
| Instagram bio, link 2 (iPhone) | `https://apps.apple.com/app/id6815256409` |

**Bio text (both):** `Solo-made stealth game. Free on Google Play and the App Store.`

Firebase shows these as sources `tiktok` and `instagram`. Instagram's in-app browser on Android
did not open the Play link at all (tested 2026-12-09); a landing page with an `intent://` Play
button is the fix if that persists.

Videos are served for Buffer from the `media` branch via GitHub Pages:
`https://malithabandara.github.io/infiltrate-shadow-heist/shorts/<id>.mp4`. Near-miss went out on
both platforms on Dec 9; the other twelve posts are scheduled in Buffer as below. The App Store link has no per-platform
tracking unless you add a campaign token from App Store Connect (`?pt=...&ct=instagram`).

## Schedule

| # | Short | TikTok | Instagram Reels | Slot |
|---|---|---|---|---|
| 1 | near-miss | Wed Dec 10 | Thu Dec 11 | A |
| 2 | would-you | Fri Dec 12 | Sat Dec 13 | B |
| 3 | dont-stand-up | Sun Dec 14 | Mon Dec 15 | A |
| 4 | hook-swing | Tue Dec 16 | Wed Dec 17 | B |
| 5 | storm-run | Thu Dec 18 | Fri Dec 19 | A |
| 6 | truck-run | Sat Dec 20 | Sun Dec 21 | B |
| 7 | story-1 | Mon Dec 22 | Tue Dec 23 | A |

story-1 goes last because its end card says "PART 2 SOON". Part 2 needs new takes and a voice.

## Posts

Caption is the same on both platforms. Pin the comment by hand straight after it goes live
(Buffer can't pin) and answer early comments.

### 1. near-miss
- **Caption**: He walked right under me 😶 Would you stay hidden? Infiltrate: Shadow Heist, free on mobile.
- **Hashtags**: #stealthgame #indiegame #mobilegame #gaming #infiltrateshadowheist
- **Pinned comment**: Would you have stayed put or run for it? Game is free on Google Play and the App Store, link in bio.
- **Cover frame**: the guard directly below the crate

### 2. would-you
- **Caption**: Be honest. First try? Infiltrate: Shadow Heist, free on mobile.
- **Hashtags**: #platformer #indiegame #mobilegame #gaming #infiltrateshadowheist
- **Pinned comment**: Honest answer: how many tries would it take you? Free on Google Play and the App Store, link in bio.
- **Cover frame**: mid-jump over the gap

### 3. dont-stand-up
- **Caption**: Low ceilings, lasers, total darkness. Stay low. Infiltrate: Shadow Heist, free on mobile.
- **Hashtags**: #stealthgame #indiegame #mobilegame #gaming #infiltrateshadowheist
- **Pinned comment**: Would you have stood up too early? Free on Google Play and the App Store, link in bio.
- **Cover frame**: crouched under the slab with the lasers ahead

### 4. hook-swing
- **Caption**: Three hooks, no ground. How far would you get? Infiltrate: Shadow Heist, free on mobile.
- **Hashtags**: #parkour #platformer #indiegame #mobilegame #infiltrateshadowheist
- **Pinned comment**: What should the thief be able to climb or swing on next? Free on Google Play and the App Store, link in bio.
- **Cover frame**: hanging from the first hook

### 5. storm-run
- **Caption**: Hanging cargo, pouring rain, one wrong step. Infiltrate: Shadow Heist, free on mobile.
- **Hashtags**: #parkour #platformer #indiegame #mobilegame #infiltrateshadowheist
- **Pinned comment**: Rain or no rain, could you clear it first try? Free on Google Play and the App Store, link in bio.
- **Cover frame**: the lightning flash

### 6. truck-run
- **Caption**: Free parking, free parkour. Infiltrate: Shadow Heist, free on mobile.
- **Hashtags**: #parkour #indiegame #mobilegame #gaming #infiltrateshadowheist
- **Pinned comment**: What else should the thief be able to run across? Free on Google Play and the App Store, link in bio.
- **Cover frame**: on top of a moving truck

### 7. story-1
- **Caption**: Part 1. The job was simple. It wasn't. Infiltrate: Shadow Heist, free on mobile.
- **Hashtags**: #storygame #stealthgame #indiegame #mobilegame #infiltrateshadowheist
- **Pinned comment**: Where do you think Container 17 went? Part 2 soon. Free on Google Play and the App Store, link in bio.
- **Cover frame**: "IT WAS GONE."

## Sound

Every render carries the game's own music (bgmusic.mp3 from 8 s in) plus sound effects on the
key beats, normalised to about -14 LUFS, so Buffer can post them as they are. Buffer and TikTok's
API can't attach a trending sound, and Business accounts only get the commercial music library.
After week one, try a commercial-library trending sound on reposts of the best one or two and
compare.
