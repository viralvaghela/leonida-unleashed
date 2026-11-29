# Leonida Unleashed — Feature Guide

A story-mode overhaul for **GTA V Enhanced**, by **@Viral_Codes**. It started as a trainer and grew into a
living city: AI people who talk, remember you and do what you ask, dating and a girlfriend, a phone with a
social network, police and street crime, living traffic, your own needs and realistic injuries.

> Story mode only. The trainer refuses to open online. Before you play GTA Online, remove the mod files and turn BattlEye back on.

---

## Contents

1. [Getting started](#1-getting-started)
2. [Controls cheat sheet](#2-controls-cheat-sheet)
3. [The AI companion (voices, mic, memory)](#3-the-ai-companion)
4. [Talking to people](#4-talking-to-people)
5. [Dating](#5-dating)
6. [Your girlfriend (Partner)](#6-your-girlfriend-partner)
7. [The AI crowd: people who live, notice and remember](#7-the-ai-crowd)
8. [Phone, VibeLine and friends](#8-phone-vibeline-and-friends)
9. [Police & crime](#9-police--crime)
10. [Traffic & driving](#10-traffic--driving)
11. [Leonida Radio (your music in the car)](#11-leonida-radio)
12. [Needs & places](#12-needs--places)
13. [Realistic injuries](#13-realistic-injuries)
14. [Reputation](#14-reputation)
14b. [GTA 6-style systems: weather, stealth, dog, theft, trending, city drama](#14b-gta-6-style-systems)
15. [Classic trainer features](#15-classic-trainer-features)
16. [Settings, files and saves](#16-settings-files-and-saves)
17. [AI usage and cost](#17-ai-usage-and-cost)
18. [Performance tips](#18-performance-tips)
19. [Troubleshooting](#19-troubleshooting)

---

## 1. Getting started

**What's installed in the game folder** (`Grand Theft Auto V Enhanced`):
`ScriptHookV.dll`, `dinput8.dll` (ASI loader), `xinput1_4.dll`, `args.txt` (disables BattlEye), and
`StoryTrainerLoader.asi`. The loader runs `Documents\GTAV_StoryTrainer\build\StoryTrainer.dll` and **hot-reloads** it
whenever that file changes, so you can drop in an update while the game runs (it reloads only while the game is unpaused).

**Linux / Proton note:** Wine must load the game folder's `dinput8.dll` and `xinput1_4.dll`. In Steam, set the launch options
to `WINEDLLOVERRIDES="dinput8,xinput1_4=n,b" %command%` (or add the same override with `protontricks` / `winecfg`).

**Start the AI companion** (needed for AI dialogue, voices, mic, VibeLine, radio):

```
GTAV_StoryTrainer/companion/run.sh
```

It uses the `claude` CLI and your Claude login (no API key). Without it, everything else still works and
characters fall back to built-in offline lines.

**Open the menu:** `F4` (changeable in Settings). Your character's name, the credit and the mod title show in the header.

---

## 2. Controls cheat sheet

| Key | Where | What it does |
|---|---|---|
| **F4** | anywhere | Open / close the trainer menu |
| **Up / Down, Enter, Backspace, Left / Right** | menu | Navigate, select, back, change values |
| **N** (hold) | anywhere | Push-to-talk: speak to whoever you're looking at (or riding with, or on a call with) |
| **K** | phone out | Open / close the VibeLine app |
| **Up/Down · Enter/Right/Space · Backspace/Left · K** | VibeLine app | Move · open · back · close |
| **E** | near a place | Use it: buy food, order a drink, work out, sleep, see a doctor |
| **I** | anywhere | **Action wheel** (game slows down like the weapon wheel): eat & drink from your bag, gestures, emotes (relax, fun, fitness, work), partner and dog commands, stop. Mouse/arrows choose, click/Enter select, right-click/Backspace back. Moving cancels an emote |
| **K** | anywhere | **iFruit phone** (needs GTA in **Windowed Borderless** + **Pause on Focus Loss: Off**; otherwise the basic in-game phone opens). A full web app over the game, used with mouse and keyboard: Face ID lock screen with notifications, home screen with a Los Santos weather widget and Food/Energy/Fitness activity rings, Dynamic Island message banners. Apps: **Phone** (contact cards: message, call, where?, hang out, come over), **Messages** (iMessage-style threads, type real replies), **Eyefind** (real web inside the phone, favorites, share pages/images to friends), **Music** (now playing, controls, your library, search & download), **VibeLine** (stories, feed, trending, nearby + add friend), **Spark** (swipe cards, matches → navigate), **Maps**, **Weazel News** (live headlines with photos), **Fleeca** (balance + activity), **Car** (fuel, engine, lock, engine, hazards, windows, trunk, find, tow), **Snacks**, **Transit**, **Cab**, **Settings** (toggles, wallpapers). Esc / K / the home bar closes it. |
| **Look at someone** | within ~4 m, on foot | Their name shows above their head with **N Talk (hold)** and **Right-click Interact**. Hold right-click (unarmed) for their wheel: strangers (say hi, compliment, joke, ask about them, give $20, add friend, flirt, insult), your date (talk, treat her, hang out, go somewhere, crazy stuff, kiss, girlfriend, goodbye), your girlfriend (follow, wait, hug, kiss, compliment, gift, how are we, go home). The F4 Dating menu still works too. |
| **B** | anywhere | Use a first aid kit (at a 24/7 counter: buy one) |
| **Y** | wanted, cop sees you | Surrender |
| **L** | weapon out, someone in front | Zip-tie them (again: cut loose) |
| **G** | weapon out, someone in front | Grab a human shield (again: let go) |
| **E** | parked car's driver door / your car's trunk | Break in and search / store or take your guns |
| **H** / **J** | at a dead body | Carry it over your shoulder / drag it (press again to drop; H near a car puts it inside) |
| **U** | on foot | Hail a taxi (during a ride: skip the trip) |
| **F** | at your taxi | Get in the back |
| **.** / **,** | in a car | Next / previous song |
| **[** / **]** | in a car | Music volume down / up |
| **M** | in a car | Search a song (YouTube via yt-dlp), then **1–6** to play it |
| **/** | in a car | Your music on / off (game radio back) |

---

## 3. The AI companion

`companion/companion.py` runs on Linux next to the game. The game talks to it over `127.0.0.1:8765` from a
background thread, so the game never waits on it.

| Part | What it does |
|---|---|
| **The AI** (default: Claude via `claude -p`, Haiku, low effort; or any provider below) | Writes every line, decides reactions: interest changes, yes/no, actions, tone |
| **Kokoro TTS** (local, CPU) | Speaks lines out loud. 11 female and 10 male voices; each person keeps the same voice and pace; tone changes speed (excited/scared faster, sad/sleepy slower) |
| **Whisper `small.en`** (local, CPU) | Turns your microphone into text, primed with who you're talking to |
| **Memory** | Your girlfriend's conversations and your VibeLine friends are saved in `companion/memory/`. Street people remember you for ~45 minutes |
| **Radio** | Plays your music in the car (see §11) |

**Choosing the AI provider** (AI & Voice > AI Provider):

| Provider | Key | Default model | Notes |
|---|---|---|---|
| Claude (login) | none | `haiku` | Your Claude login through the `claude` CLI |
| Anthropic API | `sk-ant-...` | `claude-haiku-5-5` | Official SDK, structured JSON output |
| OpenAI | `sk-...` | `gpt-5-mini` | JSON-schema output, low reasoning effort |
| Google Gemini | AI Studio key | `gemini-2.5-flash` | Thinking off for fast replies |
| OpenRouter | `sk-or-...` | `google/gemini-2.5-flash` | Any model name from openrouter.ai |
| Groq / DeepSeek / xAI Grok | their key | `llama-3.3-70b-versatile` / `deepseek-chat` / `grok-3-mini` | |
| Ollama (local) | none | `qwen2.5:7b` (or your first installed model) | Fully offline; shares your GPU with the game |
| Custom URL | optional | `local-model` | Any OpenAI-compatible server (LM Studio, llama.cpp, vLLM) |

Model names are free text: change them in the menu when providers release new ones. If a server doesn't support
JSON-schema output, the companion falls back to plain JSON automatically, and any missing fields get safe defaults.
Keys live only in `companion/ai_settings.json` (mode 600). Pasting: **Paste API Key from Clipboard** reads the desktop
clipboard through Wine.

It runs at low priority with 2 compute threads so the game keeps the CPU. The companion log prints the tokens used by every call
and a running session total.

**How people talk:** short, casual, real-person speech. Slang, fillers ("ugh", "pfft", "babe"), half
sentences, opinions and moods. Assistant phrases ("I appreciate", "honestly", "points for effort") are banned.

---

## 4. Talking to people

- **Look at someone and hold N.** Whoever is closest to the center of your view is locked in for that sentence.
- While you hold N: **"Talking to: Name (who)"** shows at the bottom and a name tag floats above their head.
- In a car you talk to whoever rides with you; on a phone call you talk into the phone.
- Your girlfriend or date can hear you when she's right next to you, even if you're not looking at her.
- **Say Something...** (Dating / Partner menus) lets you type instead.
- Speak normally; release N when done. Their music-pausing voice answers in 2–4 seconds.

**They act on what you say.** Each reply can include an action, chosen only if they agree (they can refuse):
follow me · wait here · get in / out of the car · drive to the waypoint · cruise · drive faster / slower ·
go home · sit · dance · smoke · drink · phone · photos · guitar · yoga · push-ups · lean · look at you · hug ·
kiss · hands up · flee · walk away · fight · call the police.

---

## 5. Dating

**F4 → Dating.** Walk up to any woman on foot and win her over. Each date has a hidden personality:

| Personality | Loves | Hates |
|---|---|---|
| Hopeless romantic | Roses, compliments, songs, sunsets | — |
| Total foodie | Food dates | — |
| Adrenaline junkie | Skydiving, hiking, crazy stunts | Boring |
| Party girl | Dancing, clubbing, pick-up lines | — |
| A little shy | Sweet and slow | Loud stunts, showing off cash |
| Into the finer things | Cash, shopping, fancy dinners | Cheap moves |

- **Interest** goes from 0 to 100. Talk, treat her, go out, and the AI judges every moment.
- **Talk:** ask about her (reveals her personality), pick-up lines, compliments, jokes.
- **Treat her:** a rose ($100, she holds it), food ($60), show off cash, make it rain ($5,000).
- **Hang out:** she follows you and rides in your car.
- **Go somewhere** (7 trips): Diamond dinner, Vespucci tacos, Observatory sunset, Bahama Mamas, Chiliad hike, Rockford shopping, the pier.
- **Crazy stuff:** dance, serenade, selfie, skydive together (900 m), her jealous ex Chad, propose on the spot.
- **Kiss** at about 60+. **Ask her to be your girlfriend** at 50+ (your chance of a yes equals her interest). If she says yes she becomes your Partner with her own face and clothes.
- She won't take abuse: violence, creepiness, spam, walking off — she can leave.

---

## 6. Your girlfriend (Partner)

**F4 → Partner.** A preset girlfriend, or the one you met through Dating.

- **Relationship** (0–100, Upset → In Love) and **mood**, **hunger**, **tiredness**.
- **Commands:** follow, wait, split up during a chase (−1 star), she drives (waypoint or cruise), driving style.
- **Interact:** hug, kiss, compliment, gifts. **Dates**, **her place** (she lives there), **crime** together.
- **Voice:** talk to her with N; tell her to get out of the car, drive faster, go home…
- **Memory:** she remembers your conversations between sessions.
- **Jealousy:** she gets upset if she sees you flirting, and hears rumors about it later (see §14).

---

## 7. The AI crowd

The 5 nearest people on foot get a **name, a life and something to do**, all directed by one AI call:
smoking, coffee, texting, filming you, yoga, guitar, dancing, waiting for a ride, and more. Usually one of them
says something out loud, with a male or female voice to match. **F4 → Dating → AI & Voice → AI Crowd** toggles it.

**They look and sound like real people talking:**
- Their **mouth moves** while their line plays, and they **gesture** to fit the tone (shrug, "what?!", point,
  wave it off). They look at you while they talk to you. The game's own built-in voice is muted for anyone the AI
  voices, so nobody talks with two voices.
- **Voices come from where they stand.** While someone talks, the game streams their direction and distance to the
  companion: left/right follows your camera, the voice fades as you walk away, and it's muffled when you're in
  your car and they're outside. Phone calls stay centered.
- **Voices match age.** Old people (`a_m_o_`/`a_f_o_` models) get deeper, slower voices; young people lighter,
  quicker ones. Your girlfriend and friends keep the voice they always had.
- **Instant reactions.** The moment you nearly run someone over, walk right up, honk, aim or hit them, they turn,
  look and say a quick line in their own voice ("Whoa!", "Hm?", "Oh my God!"); the AI's real reply follows a few
  seconds later. When you talk to someone, they sometimes go "hm." while thinking.
- **Bystanders.** People who can see it happen to someone else turn their heads one after another, react, and
  remember what they saw ("saw him point a gun at Hector").
- **Rumors stay local.** What you do is gossiped about in the neighborhood where it happened (vaguely: "some guy");
  only big things (guns, running people over, beatings) become videos going around citywide after a few minutes.
- **Overheard conversations.** Every few minutes two people standing together near you talk to each other about
  their own lives (or a rumor), 4–7 lines in two voices, one AI call. Walk up, shoot, or walk away and it stops.
  Toggle: **AI & Voice → Overheard Conversations**.
- **Real seats.** "Sit down" walks them to an actual bench nearby instead of sitting on the pavement, and
  activities blend in instead of snapping.
- **People in stopped cars.** A driver stopped next to you (within 8 m) can be talked to: they roll the window
  down, and can stay, stare, drive off, get out, or get out and fight.
- **You come first.** Your conversations run on their own AI worker, so a reply never waits behind a crowd round.

**They notice you.** They react within seconds when you:
walk up to them · stop your car beside them · honk · nearly run them over · hit them · aim a gun · fight · shoot nearby.

**They know where they are:** the area and street, the time, the car next to them, and what you're doing (armed, wanted, in a car, with your girlfriend).

**They remember you.** Anyone you deal with stays in the world for ~15 minutes (up to 8 people) and remembers what
happened for ~45 minutes. Come back and they recognize you: *"You again? You nearly ran me over earlier!"*

**Cops** in the crowd shout commands when you're armed or wanted ("Drop the weapon!").

---

## 8. Phone, VibeLine and friends

### VibeLine on your phone
Take out your phone (**Up arrow**) and press **K**. VibeLine opens **on the phone's screen** using the game's own
phone UI (Michael's iFruit, Franklin's Badger, Trevor's Facade). Close it with K and the normal phone is back.
While it's open, the real phone ignores your keys. Same features in **F4 → Phone**.
**Settings:** Display (inside the phone / panel beside it), phone theme, text size.

### What's in it
- **Feed:** your friends' new posts about what they're doing right now (one AI call for everyone, at most every 10 minutes).
- **People Near You:** anyone the crowd has named. Open their **profile** (handle, bio, 3 posts) and send a **friend request** in person. They accept based on how you've treated them.
- **Friends:** text · call (hold N to talk) · **Where are you?** (they answer + waypoint) · **Let's hang out** (meet at their spot) · **Come meet me** (they walk to you) · profile · friendship · unfriend.
- **Messages:** texts, and **favors**. A friend asks for a ride; accept it, pick them up, drive them there, get paid $300–900.
- **Friends text you on their own** every 8–15 minutes (toggle: Friends Text Me). So does your girlfriend.

### Daily routines (no AI cost)
Every friend has a home, a job and a hangout at real places (Pillbox hospital, Burger Shot, LS Customs,
the Maze Bank offices, the beach, Bahama Mamas…). Home until 9, work until 5, out until 11, asleep at night.
Go where they should be and **they're physically there** (green blip). Friends are saved.

---

## 9. Police & crime

**F4 → Living World → Police & Crime.**

### Witnesses (existing system)
No stars unless a witness reports you; stop them before the 911 call goes through. Masks, swapping cars and
changing clothes help. Hold 5 stars and the military comes (6 stars).

### Street crime
Every 4–7 minutes something happens nearby (flashing red blip). Victims and criminals speak through the AI crowd.

| Crime | Step in | Reward |
|---|---|---|
| Mugging at gunpoint (he takes the wallet after 25 s) | Aim at him or get close: he runs or fights | $150–400 |
| Purse snatcher running | Catch and tackle him | $100–250 |
| Carjacking | Stop the thief | $250–550 |
| Street fight | Break it up | reputation |
| Police chase passing by | Help take the suspect down | $500 |

### Traffic stops
Drive over ~75 mph for 3 s where a cop car can see you. Siren on, it follows you. **Pull over and wait**. The officer
walks to your window. **Talk with N**: the AI cop decides a **warning**, a **ticket** ($150–500) or an **arrest**
based on your attitude and reputation. Flee or pull a gun and you get stars plus a dispatch call.

### Surrender (Y)
When wanted and a cop can see you: you drop your weapons (they're gone), raise your hands, get cuffed, are
booked at **Mission Row**, held 6 hours and fined. You get a booking report with your charges. Moving or shooting cancels it.

### Carry & drag bodies (like RDR2)
At a dead body: **H** lifts it over your shoulder (you can walk, no sprinting or shooting), **J** drags it by the arms
(slow, you walk backwards). Press the same key to drop it; **H near a car** puts the body in a free seat.
A cop who sees you gives you 2 stars and radios it in; people who see you are horrified, and it spreads as a rumor.

### Be on the lookout (BOLO)
After a 911 call goes through, dispatch broadcasts your description. For **20 minutes**: a cop who sees that car
gives you 2 stars; walking past a cop in the same clothes gives you 1 ("You match the description!").

---

## 10. Traffic & driving

**F4 → Living World → Traffic & Driving.**

- **Crashes have consequences.** Hit a car and the other driver gets out: calm (swap insurance), angry (yells, voiced) or aggressive (fights). Talk with N or let it play out. **Drive off** and it's a **hit-and-run**; they may chase you, and a watching cop gives you a star. Hitting a police car gets you a star straight away.
- **Horns.** Honk and the driver ahead honks back, curses, speeds off or gets out. Block the road 8+ s and the car behind honks at you.
- **Taxis (U).** The nearest empty cab comes, or one is sent. Press **F** to get in the back. Set a waypoint. Fare: $5 + $6/mile. Ask the driver to "step on it" with N. **U** during the ride skips it for double the fare.
- **Accidents ahead.** Every 7–12 minutes of driving: smoking wrecks ~160 m ahead, drivers arguing in the road.
- **Traffic follows the clock.** Rush hour (7–10, 16–19) +30% cars, early morning thinner, late night ~40% (fewer people too — also helps FPS).

---

## 11. Leonida Radio

Your own music in any car instead of the game radio. Songs live in `companion/music/` (32 NoCopyrightSounds tracks included).

- Get in a car: the game radio turns off and your music plays on shuffle, with the song name on screen.
- **.** next · **,** previous · **[ ]** volume (default 75%, saved) · **/** on/off.
- **M: search any song.** Type a name, results show on screen (title, length), press **1–6**. It downloads in ~5–15 s, plays right away and stays in your library. Songs you already have play instantly. Mixes over 10 minutes are skipped.
- Pauses when you get out, pause the game or switch away, and when someone talks to you; resumes after.
- **Add songs:** drop MP3s into `companion/music/`, or run `companion/add_song.sh <url>` (yt-dlp, playlists work). Only add music you have the right to use.

---

## 12. Needs & places

**F4 → Living World → Needs & Places.** Three small bars above the minimap.

| Need | Changes | When it's bad |
|---|---|---|
| **Food** | −1% / 75 s (faster sprinting) | 70%+ hunger: stomach growls · 90%+: starving, you lose health |
| **Energy** | −1% / 90 s (faster sprinting) | Below 15%: tired walk, swaying view, can't work out |
| **Fitness** | + at the gym | Raises your real stamina and strength stats |

**Press E at:**

| Place | Gives |
|---|---|
| **24/7 / LTD / Rob's** (walk inside, **E** at the shelves or clerk) | Shop menu: P's & Q's, EgoChaser, Meteorite, Phat Chips, donut, sandwich, eCola, Sprunk, water, coffee ($1–6). Goes into **Your Bag** (20 items). Locked store doors are opened for you; if a door still won't open, **E** at the door shops too. **B** near the clerk: first aid kit $40 |
| **Your Bag** (F4 → Your Bag) | Eat or drink anywhere: the food is in your hand and you take a bite while you keep walking |
| **Hot dog / burger stands** | Hot dog or burger $6 (Food +25), eCola / Sprunk $2, into your bag |
| **Bars:** Tequi-la-la, Vanilla Unicorn, Yellow Jack, Hen House | Drink $15, AI bartender you can talk to. 3 drinks tipsy, 5 drunk (wobbly walk, sway) |
| **Muscle Sands** (Vespucci Beach) | 15 s workout: +4% fitness, −energy, +hunger |
| **Safehouses** (Michael, Franklin ×2, Trevor) or your girlfriend's place | Sleep: wake ~7am, full energy and health, hungry |
| **Hospitals** (Pillbox, Central LS, Sandy Shores, Paleto) | Full treatment + medical bill |

The menu has waypoints to the nearest bar and the gym.

---

## 13. Realistic injuries

**F4 → Living World → Injuries & Health.** No AI cost.

- **No regenerating health.** You heal ~1 point per 15 s when fed and rested.
- **Hit location matters:** leg = limp, no sprint/jump · arm = shaky aim · head = blurred vision ~15 s.
- **Crashes** (big sudden stop) and **falls / beatings** cause injuries. The seatbelt reduces crash damage.
- **Body armor** absorbs hits without wounds.
- **First aid (B):** +25 health, painkillers for 8 min. Bandaged wounds heal in ~12 min. You start with 1 kit; buy more at store counters.
- **Hospitals (E):** fix everything, 2 hours pass, a bill based on how hurt you are. **Waypoint: Nearest Hospital** in the menu.
- Off in god mode and missions. Dying sends you to the game's own hospital.

---

## 14. Reputation

What you did lately follows you around town and is fed to the AI as rumors. It costs nothing extra.
Examples: ran someone over · pulled a gun · fired a gun in public · street fight · flirting with another woman ·
hit-and-run · stopped a mugging · fled a traffic stop · got arrested · gave a friend a ride · drinking at a bar.

Strangers may recognize you ("Aren't you the guy who…"), cops take it into account at traffic stops, and your girlfriend
hears about the flirting.

---

## 14b. GTA 6-style systems

### Driving like real life (Living World → Driving)
- **Turn signals:** ← / → arrows, **hazards:** ↓ (driver's seat). They tick, show a green arrow, and cancel after the turn. NPC drivers signal when they turn and put their hazards on when broken down.
- **Wet roads:** in the rain, hard steering at speed can break traction for a moment.
- **Wear:** a damaged engine smokes, sputters and stalls; a dead one won't start.
- **Tow service** (action wheel **I → Car → Call a Tow**, $150): a real tow truck drives to you, the mechanic gets out, works the hook, and hauls your car to the nearest LS Customs, where it's repaired (you pay by damage). Ride in the cab or meet it there.
- **Your car:** the last car you drove becomes yours (blip), saved with model, colors, mods, plate, damage and fuel, and it's still where you parked it after a reload. **Car slice:** engine, hazards, lock/unlock (key fob chirp, lights flash), windows, trunk, call a tow, find my car.
- **Parking:** leave your car in a traffic lane: after ~4 min a $75 ticket (LSPD text), after ~12 min it's towed to the **LSPD impound in Davis** ($250 to release, waypoint via Find My Car).

### Cars (Living World → Cars)
- **Digital dashboard** (bottom right): speed, gear, RPM, fuel, engine temperature, odometer, warning lights
  (signals, seatbelt, lights, check engine, overheating, low fuel, tyre, service due, handbrake, engine off).
- **Ignition:** the engine is off when you get in; **W** cranks it (a damaged engine may take a few tries).
  **Hold X** while stopped to switch off. Your car's engine goes off when you walk away. **Double-tap H** flashes the
  high beams and the car ahead moves over.
- **Refuelling:** park at a pump, get out, **E** - you hold the nozzle while the pump counts gallons and dollars.
  **E** again to pay. Drive off without paying and the attendant calls the cops.
- **Wear:** mileage, service every 3,000 mi (LS Customs: **E** in the lot), tyre wear and blowouts (walk to the flat,
  **E** to put the spare on), overheating (steam + limp mode), dirt off-road, drive-through **car washes** ($15).
- **Premium Deluxe Motorsport** (map icon): **E** inside to browse - turntable, cinematic camera, colours (C),
  new / certified pre-owned (Tab), **T** test drive, **Enter** buy. Bought cars are insured.
- **Mors Mutual:** if your insured car is wrecked, a driver delivers a replacement and hands you the keys ($250).
- **Garage:** at any safehouse press **Y** to park your car, take one out, or insure the one you have.
- **Plate checks:** cops run the plates of stolen cars. **Speed cameras** on freeways and boulevards mail a ticket.

### Real driving (Living World → Cars)
- **Cruise control: O** (brake or O cancels; throttle overrides and it resumes at the new speed).
- **Parking sensors** beep faster as you near something while reversing or creeping forward (bars above the dash).
- **Brake lights** stay on while you wait. **Seatbelt chime** when you set off without it.
- **Hard crash:** airbags (white burst, dazed vision), the engine cuts out (W to restart), hazards on, extra crumple.
- **Road vibration** in the camera, much stronger off-road.
- **Drunk driving** weaves and blurs; **exhausted** (energy ≤ 10) means micro-sleeps: the screen goes dark and the car drifts.
- **Pulled over for more:** speeding, texting (phone open), DUI (arrest), no headlights at night, no seatbelt.
- **License points:** tickets +2/+3, speed cameras +3/+4. 12 points = suspended; a stop while suspended = arrest.
  One point comes off every in-game day; reinstated below 6.
- **Hitchhikers** on country roads: pull up next to one, they get in, set a waypoint, chat, and pay for gas.

### Breaking up (Wheel → Girlfriend → Break Up)
Choose **Gently**, **Honestly** or **Coldly**. She comes over and you have it out face to face, with a cinematic
camera, gestures and facial moods. Depending on how she feels about you she is heartbroken (crying), furious (she
slaps you), sad, relieved, or ice cold. Then she walks to the curb and leaves in a taxi. Afterwards come her texts,
a friend checking on you, maybe a drunk "I miss you", or a VibeLine post about you.

### Emergency services (Living World → Emergency Services)
When someone near you is hurt or killed, an **ambulance** comes with its siren on; two paramedics kneel and work on
the victim — the injured get back up and walk off, the dead are pronounced and taken away. A **fire** (burning car,
molotov) brings a **fire truck** whose crew puts it out with extinguishers. **Tow trucks** clear wrecked cars.

### Day length & draw distance (Living World → HUD & Cinematic)
**Day Length:** Normal (48 min), 2x, 4x, 10x longer, or real time (24 h) — the date still turns over (birthdays,
holidays). **Extended Draw Distance** sharpens far buildings and trees (costs FPS / video memory).

### Sharper image (vkBasalt, Linux)
Optional: install `vkbasalt`, launch with `ENABLE_VKBASALT=1` and add CAS sharpening in `~/.config/vkBasalt/vkBasalt.conf`.
**Home** toggles it in game.

### Buses (Line 1)
**Trains:** walk up to a metro car stopped at a station, **E** to board ($3), ride its real route, **E** at a station to get off on the platform side. Hop onto a slow freight train (**E**) and ride on top; **E** jumps off.

A city bus runs a loop (Legion Square → Vinewood Blvd → Rockford Hills → Del Perro → Vespucci Beach → Davis → Strawberry) when you're near the route, 5:00–24:00. It pulls in at its stops and at real bus shelters, opens its doors, people get on and off. **E** to ride ($2), the next stop shows on screen, **E** rings the bell. Talk to the driver with N.

### The city's schedule (Living World → City Schedule)
Joggers on the beaches at sunrise, office workers downtown in the morning rush, lunch crowds, groups partying outside Bahama Mamas / Tequi-la-la / Vanilla Unicorn / Split Sides at night. Bars open 17:00–04:00, the gym 6:00–22:00, Rob's Liquor 6:00–2:00 (24/7s and LTDs never close). Streets empty out late at night.

### HUD & Cinematic (Living World → HUD & Cinematic)
Minimal HUD (minimap only in a car, when wanted, or holding **Z**), the needs bars as a glass panel, film looks (Rockstar Editor filters), first-person when you get in a car, camera jolt on crashes, holidays in conversations, fireworks at New Year's midnight and on the 4th of July.

### Social life
- **Friends invite you** (VibeLine friends with friendship 45+): a text about a BBQ (17–21) or a house party (21–1) at their place, with a blip. It's really there: grill, table, chairs, cooler, music gear, the host and guests cooking, drinking, dancing, talking. **E** at the grill for a burger, at the cooler for a beer. The host greets you.
- **Your girlfriend's birthday:** a reminder the day before, her hint that morning. A gift or a date counts; or **I → Girlfriend → Birthday Party**: guests and a cake at her place from 19:00 — walk her in and everyone yells surprise. Forget it and she remembers.
- **Spark** (dating app, phone): real women near you. Swipe right; on a match she texts where she is and waits; walk up and the date starts with a head start.

**Construction sites at work** (Living World → Construction Sites). Near a construction site between 6:00 and
19:00 (you'll know it by the construction workers), the machines actually work: a **Bulldozer** pushes dirt back and
forth (blade down when pushing, up when backing off) with a banksman waving it in, a **Forklift** picks up, carries and
sets down, and a **Tipper** or cement **Mixer** comes and goes with its engine running. Extra workers drill, hammer,
weld and check clipboards. GTA V has no JCB/excavator, so these are the game's own site machines. Leave (230 m) and
it's all cleaned up; jump in a machine and it's yours.

All of these are zero AI cost (people's lines go through the normal crowd round, only when you're within earshot).

### Regional weather & storms (F4 → Living World → Regional Weather & Storms)
Los Santos, Blaine County and the north each have **their own weather** that changes every 8–18 minutes: it can
pour in the city while the desert is sunny. **Storms** bring wind and lightning; rare **hurricanes** (Los Santos)
bring howling wind, sheets of rain and constant lightning. When it rains hard, **people run for cover**. Weazel
Weather posts forecasts and severe-weather warnings. Drive into another region and the sky changes with you. The AI
knows the weather too. Off while Seasons are on. The menu shows each region's sky and can trigger a storm,
hurricane or clear skies.

### Zip-ties & human shields (F4 → Living World → Zip-Ties & Human Shields)
With a weapon out and someone right in front of you:
- **L** zip-ties them: hands behind their back, they **can't run or call 911** (zip-tie a witness and the call never happens). Tell them to follow you with **N**. **L** again cuts them loose.
- **G** grabs them as a **human shield**: you move slowly, **cops hold their fire and aim instead**. **G** again lets them go.
Hostages plead out loud. Cops who see it give you 2 stars.

### Dogs (no menu — everything on screen)
Dogs live in the world: **strays** and **dogs out on walks with their owners** at Vespucci Beach, Del Perro Pier,
Mirror Park, Legion Square, Grove Street, the Observatory, Sandy Shores and Paleto Bay.
Walk up to a dog and press **E** for options on screen (pick with **1–9**, **Backspace** closes):
- **Any dog:** Pet (the owner reacts).  **A stray:** Adopt — you name it and it's yours.
- **Your dog:** Follow / Sit & Stay, Pet, Play Fetch, Attack what I aim at (on/off), Invincible (on/off), Rename,
  Let them go (they become a stray again).
Your dog follows you everywhere, jumps in your car, attacks whoever you aim at (if on), has a paw blip, and comes back
after reloads and missions.

### Theft, the fence & your trunk (F4 → Living World → Theft & Fence)
- **E at a parked car's driver door:** break in and search it (~4 s). 40% chance the alarm goes off. Witnesses react; a cop who sees you gives you a star. Loot: cash, phones, laptops, watches, cameras… (each car once).
- **Call the Fence:** they wait by a white van nearby (purple blip) for 6 minutes. **E** next to them sells everything for 60% of its value.
- **E at the back of your car** opens the trunk: put the gun in your hands in, take any stored gun out (with its ammo), or take everything. Every car keeps its own trunk by license plate, saved between sessions, so guns are never lost when you switch cars. Works on any car length. Pairs with the realism pack's 2 handguns + 2 long guns carry limit.

### Trending (VibeLine → Trending)
When you do something notable, people post **videos of it** on VibeLine ("WATCH: man ran someone over with a
Sultan in Vespucci") with views that keep climbing and comments. You get a notification when you're trending.

### City drama (F4 → Living World → City Drama)
Every 2–5 minutes something happens near you that has nothing to do with you: **road rage** in real traffic
(honking, drivers getting out, sometimes a fight), a **couple fighting** in the street, a **drunk** stumbling
home, **cops detaining a suspect** (sometimes he runs), **friends goofing around**.

---

## 15. Classic trainer features

Still all there in F4:

- **Player:** god mode, never wanted, super jump, fast run/swim, stamina, noclip, change character (superheroes, animals, story characters), bodyguards, wardrobe (clothes, accessories, face & hair).
- **Vehicles:** 400+ spawnable, Los Santos Customs, paint, god mode, boost, jump, seatbelt, garage, ghost racing.
- **Weapons:** all weapons, attachments, special ammo.
- **Money & unlocks**, **world** (time, weather, gravity, traffic, chaos), **teleport** (waypoint, landmarks, saved spots).
- **Powers:** telekinesis, flight, shockwaves, lightning. **Time & Body:** rewind time, take over anyone's body.
- **Living World:** chaos director, witness system, Leonida Live, realism pack (fuel, carry limit, hotwiring), weather and seasons.
- **Photo mode.**

---

### Demo Director (for trailers)
**F4 → Demo Director: Start** (AI companion running) plays a hands-free ~5 minute tour for recording, starting on open
Vespucci Beach sand at golden hour: talking to a stranger with your voice, your dog, the action wheel and a burger from
your bag, guitar, a date (talk, compliment, selfie, kiss), a leg wound with a limp and first aid, a street mugging,
zip-ties and a human shield, the phone (Trending, Spark), a drive with the digital dash, refuelling at the pump, a
hurricane, a traffic stop where you talk to the AI cop, a taxi ride, your girlfriend (hug, compliment, kiss), her surprise
birthday party, and a cold breakup at that party. While it runs there's no traffic near you on foot and only a few calm
cars on the road, and every random system (street crime, crashes, city drama, chaos director, emergency services, buses,
hitchhikers, speed cameras, texts) is paused. **Ctrl+Shift+D** stops it. Afterwards everything is put back: where you
stood, settings, time, weather, bag, needs, armour, first aid kits, money, license points, your dog and your girlfriend
(the staged breakup has no aftermath). Record it with any screen recorder. Scene times are logged to
`%TEMP%\leonida_demo.log`.

## 16. Settings, files and saves

| What | Where |
|---|---|
| Trainer settings | `%APPDATA%\StoryTrainer\settings.ini` (inside the Wine prefix) |
| VibeLine friends | `%APPDATA%\StoryTrainer\contacts.ini` |
| AI companion settings | `companion/config.json` (model, effort, voices, Whisper model, CPU threads, music volume) |
| Memories (girlfriend, friends) | `companion/memory/` |
| Music | `companion/music/` |
| Voices | `companion/kokoro/` (Kokoro), `companion/voices/` (Piper fallback) |
| Connection log (game side) | `%TEMP%\leonida_ai.log` in the Wine prefix |

---

## 17. AI usage and cost

AI calls go through your Claude plan (Haiku, the lightest model). They're only made when something happens:

| Feature | When it calls the AI |
|---|---|
| Talking (N / typed) | Once per thing you say |
| Dating actions / partner lines | Once per action or line |
| AI crowd | One call for up to 5 people: when someone new shows up (≤ every 30 s), when something happens (≤ every 6 s), otherwise every 90 s; paused while driving fast |
| VibeLine | Profile once per person (cached); feed at most every 10 min |
| Friends texting you | Every 8–15 min (toggle off to save) |
| Traffic stops | Once per exchange |

**Zero AI cost:** police logic, street crime, traffic, taxis, radio, needs, places, injuries, routines, reputation.
To save more, turn off **AI Crowd** and **Friends Text Me**.

---

## 18. Performance tips

- The companion and the game share your PC: close heavy apps (browsers especially) if you see stutter.
- On an 8 GB graphics card, set **Texture Quality** to High (not Very High) and lower **Extended Distance Scaling**.
- The companion uses ~1 GB RAM and 2 compute threads at low priority.
- "Traffic follows the clock" thins traffic at night.

---

## 19. Troubleshooting

| Problem | Fix |
|---|---|
| "AI companion isn't running" | Start `companion/run.sh`; run `claude` once to make sure you're logged in |
| Mic hears nothing / wrong words | Hold N for the whole sentence; a headset helps most; add words to `whisper_hint` in `config.json` |
| Nobody answers when you talk | Look at the person (the "Talking to" bar shows who); stand within ~12 m |
| VibeLine looks wrong on the phone | VibeLine → Settings → Display: "Panel beside the phone"; or change Phone Theme |
| Car music too loud / quiet | **[ ]** in a car, or `music_volume` in `config.json` |
| A "Press E" spot doesn't show | Positions are approximate. Report the place and it can be adjusted |
| An update didn't apply | The game reloads only while unpaused; check `%TEMP%\StoryTrainerLive` for a new copy |
| Going online | Remove `dinput8.dll`, `xinput1_4.dll`, `ScriptHookV.dll`, `args.txt`, `StoryTrainerLoader.asi`; turn BattlEye back on |
