<h1 align="center">Leonida Unleashed</h1>

<p align="center"><b>A story-mode overhaul for GTA V Enhanced where the people of Los Santos are run by AI.</b><br>
They talk back in their own voices, remember what you did, and act on what you tell them.</p>

<p align="center"><img src="docs/media/hero.gif" width="860" alt="Gameplay montage: talking to a stranger, a kiss, a hostage, a hurricane, a surprise party, a breakup"></p>

---

I asked a random guy on Vespucci Beach where to get tacos. He turned around and said, out loud:

> *"Taco place? Yeah, there's a truck on Venice near the boardwalk. Get the al pastor, trust me."*

Then I asked whether I'd nearly run him over yesterday:

> *"Oh, so that was you? Yeah, you didn't even look. Pfft."*

Nobody wrote those lines. That's the whole idea of this mod: you walk up to anyone, hold **N** and talk into your
mic, and they answer as themselves. They have a name, a mood and something they were doing before you showed up.
Everything you do around them gets remembered and gossiped about. On top of that sits a lot of everyday life:
dating, a girlfriend, your dog, a phone with a social network, cops, street crime, injuries, fuel, taxis, and weather that moves across the map.

It's single-player only. The trainer refuses to open in GTA Online.

## What it looks like

### Talk to anyone

<img src="docs/media/talk.gif" width="760" alt="Talking to a stranger on the beach">

Look at someone and hold **N**. Your voice is transcribed locally (Whisper), the AI writes their reply and decides
what they do, and a local voice model (Kokoro, 21 voices) speaks it. Their mouth moves, they gesture to match the
tone, and the voice comes from where they're standing. Ask them to follow you, sit down, get in the car or call
the cops, and they'll do it if they want to. They can also say no.

- **They notice you.** Walk up, honk, nearly run them over, pull a gun: they react within seconds, in their own voice.
- **They remember you** for about 45 minutes, and rumours stay local to the neighbourhood where it happened.
  The big stuff ends up as clips on VibeLine's Trending page.
- **They have lives.** The five people nearest you get a name and something to do. Two strangers standing together
  will sometimes start their own conversation that you can listen in on:

  > *"Dude, that guy wanted extra guac for free. Again."*<br>
  > *"Yeah, but he tipped five bucks, so I'm calling it..."*<br>
  > *"Five bucks? You're way too easy, Dario."*

### Dating, a girlfriend, and the aftermath

<img src="docs/media/date.gif" width="760" alt="A date on the beach ending in a hug and kiss">

Walk up to any woman and try your luck. Each one has a hidden personality (a foodie, a party girl, someone shy, an
adrenaline junkie...) and an interest meter from 0 to 100 that the AI moves based on what you actually say and do.
Take her for tacos, to the Observatory at sunset, skydiving, or propose on the spot (bold). Get interest high enough
and she might become your girlfriend, who keeps her memory of you between sessions.

**Spark** is the dating app on your phone. Swipe right on women who are actually nearby. Match, and she texts you
where she is. Walk up and the date starts:

<img src="docs/media/spark.gif" width="760" alt="A Spark match, her text, and meeting her on the beach">

> *"Michael? Hey. You're way taller than your pics made you look."*

| | |
|---|---|
| <img src="docs/media/girlfriend.jpg" alt="Hugging your girlfriend on the beach"> | <img src="docs/media/surprise.jpg" alt="Her surprise birthday party on the beach"> |
| Hug, compliment, kiss, send her home. She gets jealous if she hears you were flirting. | Throw her a surprise birthday party. Her friends show up with a cake. |

You can also break up with her: gently, honestly or coldly. She takes it the way her mood and your history say
she should. Sometimes that's tears, sometimes a slap, sometimes *"Blocked."*

<img src="docs/media/breakup.jpg" width="760" alt="A breakup scene on the beach">

### The street

<img src="docs/media/hostage.gif" width="760" alt="Zip-tying a stranger and taking him as a human shield">

Every few minutes something happens near you: a mugging, a purse snatcher, a carjacking, a fight. Step in or don't.
With a gun out you can zip-tie someone (**L**) so they can't call 911, or grab them as a human shield (**G**) and
the cops hold their fire. Hostages beg in their own voice. Somebody films it, and it trends.

Turn on the witness system and cops only come after you if someone reports you, so you can stop the call before it goes
through. Surrender with **Y** and you get booked at Mission Row with a list of your charges.

### On the road

<img src="docs/media/storm.gif" width="760" alt="Driving into a hurricane with the digital dashboard">

Every car gets a digital dashboard, an ignition, fuel, wear, turn signals and cruise control. You park at a pump,
hold the nozzle and watch the gallons count up. Speed past a cop and he pulls you over. Pull over, and he walks to
your window and you can talk your way out of it (or not). Los Santos, Blaine County and the north each have their own
weather, and once in a while a hurricane hits the city.

Rear-end someone and they get out. This one wasn't calm about it:

<img src="docs/media/crash.gif" width="760" alt="Rear-ending a car; the other driver gets out">

> *"Brakes? Seriously? I'm fine, my car's not. Look at my bumper, dude."*

Drive off and that's a hit-and-run. A few blocks later:

<img src="docs/media/traffic-stop.gif" width="760" alt="Pulled over; the cop walks up to the window">

> **Officer:** *"License and registration. [...] Hit-and-run, a few blocks back. You want to tell me why you didn't stop?"*<br>
> **You:** *"Any chance I get off with a warning?"*<br>
> **Officer:** *"A warning? You left the scene of a hit-and-run [...]. Nah. Ticket."*

Then the guy you hit walks over: *"Brakes are shot, huh? Yeah, okay. Insurance, man. Now."*

| | | |
|---|---|---|
| <img src="docs/media/pump.jpg" alt="Refuelling at the pump"> | <img src="docs/media/pulled-over.jpg" alt="Pulled over in the rain"> | <img src="docs/media/taxi.jpg" alt="Hailing a taxi in the storm"> |
| Fill up at the pump. Drive off without paying and they call it in. | Pulled over in a storm. The cop decides: warning, ticket or arrest. | Hail a cab with **U**, ride in the back, tell the driver to step on it. |

| | |
|---|---|
| <img src="docs/media/dealership.jpg" alt="Premium Deluxe Motorsport showroom"> | <img src="docs/media/gym.jpg" alt="Working out at Muscle Sands"> |
| Premium Deluxe Motorsport: browse on the turntable, test drive, buy. | Muscle Sands: work out, and your real stamina and strength go up. |

Your own music plays in any car (**.** and **,** to skip). Press **M**, type any song, and it plays a few seconds later.

### Your life

<img src="docs/media/party.gif" width="760" alt="Walking into the surprise party">

You get hungry and tired (three small bars above the minimap). Buy snacks at 24/7s, eat them from your bag through the
action wheel, work out at Muscle Sands, sleep at a safehouse. Health doesn't refill on its own anymore. Get shot in the leg
and you limp, in the arm and your aim shakes, in the head and your vision blurs. Press **B** for first aid or go to a hospital.

| | | |
|---|---|---|
| <img src="docs/media/wheel.jpg" alt="The action wheel, Eat & Drink page"> | <img src="docs/media/phone.jpg" alt="The phone open on Spark"> | <img src="docs/media/dog.jpg" alt="Your dog on the beach"> |
| **I** opens the action wheel: eat, emote, dance, work out, command your girlfriend or your dog. | **K** opens the phone: VibeLine, Trending, Spark dating, messages, maps, music, bank. | Adopt a stray. It follows you everywhere, rides in your car, and fetches. |
| <img src="docs/media/injury.jpg" alt="Shot in the leg, limping"> | <img src="docs/media/trending.jpg" alt="You're trending on VibeLine"> | <img src="docs/media/crime.jpg" alt="Running toward a mugging"> |
| Shot in the leg: you limp until you patch it up. | Do something wild in public and it shows up on VibeLine. | A mugging down the beach. Step in for cash and reputation. |

## Everything in the mod

The clips above are the highlights. This is the whole list. Every control and setting is in
**[FEATURES.md](FEATURES.md)**.

### People
- **Voice conversations with anyone.** Hold **N** and speak, or type with *Say Something*. They answer in a voice that
  stays theirs, matched to their age.
- **They act on what you say:** follow you, wait, sit on a real bench, get in your car, drive to your waypoint, dance,
  hug, flee, fight, or call the cops. They can refuse.
- **Instant reactions.** Walk up, honk, aim, or nearly run someone over and they react on the spot. People who see it
  happen to someone else turn and react too, and remember it.
- **Memory and rumours.** People recognise you for about 45 minutes. Gossip stays in the neighbourhood, and only the big
  stuff goes citywide.
- **Overheard conversations.** Two strangers standing together talk about their own lives, 4 to 7 lines in two voices.
- **People in stopped cars.** A driver stopped next to you rolls the window down. They might talk, stare, drive off, or
  get out and fight.
- **City drama** happens without you: road rage in real traffic, couples arguing, a drunk stumbling home, cops
  detaining someone.
- **The city keeps a schedule.** Joggers at sunrise, office workers in the morning rush, crowds outside the clubs at
  night, empty streets late. When it pours, people run for cover.

### Dating and relationships
- **Dating.** Six hidden personalities and an interest meter from 0 to 100. Talk, compliment, tell jokes, buy her a
  rose, show off your cash, make it rain.
- **Dates and stunts.** Seven trips (Diamond dinner, Vespucci tacos, Observatory sunset, Bahama Mamas, a Chiliad hike,
  Rockford shopping, the pier), plus dancing, a serenade, a selfie, skydiving from 900 m, her jealous ex Chad, and
  proposing on the spot.
- **Spark**, a dating app on your phone. Swipe on real women nearby. Match, and she texts you where she's waiting.
- **Your girlfriend** remembers your conversations between sessions. She has a mood, hunger and tiredness, gets jealous,
  drives for you, and has her own place. Take her on dates (a helicopter tour over the city, if you're feeling rich) or do
  crime together: she covers the clerk while you rob a store, then takes the wheel for the getaway.
- **Her birthday.** A reminder the day before and a hint that morning. Throw her a surprise party, or forget and live
  with it.
- **Breaking up** gently, honestly or coldly, face to face with a cinematic camera. Her texts, friends checking in and
  VibeLine posts follow.

### Your phone
- **VibeLine:** your friends' feed, Trending clips of things *you* did, people nearby with profiles, friend requests.
- **Friends with routines.** Each friend has a home, a job and a hangout, and they're physically there on schedule.
  Text them, call them, ask where they are, meet up. They ask for rides and pay you for it.
- **BBQs and house parties** that friends invite you to, and that are really there: grill, cooler, music, guests.
  Walk up to the grill for a burger or the cooler for a beer.

  <img src="docs/media/bbq.gif" width="640" alt="A friend's BBQ on the beach and a beer from the cooler">
- **The iFruit phone** (with the companion): a full phone over the game with Face ID, notifications, Messages, Eyefind
  (the real web inside the phone), Music, Maps, Weazel News, the Fleeca bank, Car, Transit and Cab.

### Police and crime
- **Witnesses** (optional). No stars unless someone reports you, so you can stop the 911 call. Masks, changing clothes
  and swapping cars help.
- **Be on the lookout.** After a call goes through, dispatch broadcasts your description for 20 minutes.
- **Street crime** every few minutes: muggings, purse snatchers, carjackings, fights, passing police chases.
- **Traffic stops.** The cop walks to your window and the AI decides: a warning, a ticket or an arrest.
- **Surrender** with **Y**: cuffed, booked at Mission Row, held and fined, with a booking report.
- **Zip-ties and human shields.** A zip-tied witness can't call it in, and cops hold their fire on a hostage.
- **Carry and drag bodies** over your shoulder or by the arms, into a car if you like.
- **Car break-ins and the fence.** Search parked cars for loot, call a fence, and sell to him from his van. Every car keeps
  its own trunk for your guns.

### Cars and driving
- **A real car.** Digital dashboard, ignition, fuel and refuelling at the pump, mileage and servicing, tyre wear and
  blowouts, overheating, car washes.
- **Real driving.** Turn signals, hazards, cruise control, parking sensors, brake lights, the seatbelt, airbags in a hard
  crash, wet roads, drunk driving, and micro-sleeps when you're exhausted.
- **Your car is yours.** It's saved where you parked it, with a lock, a key fob and *Find My Car*. Leave it in a lane and
  you get a parking ticket, then the impound lot.
- **Premium Deluxe Motorsport.** Browse on a turntable, take a test drive, buy new or certified pre-owned. Mors Mutual
  delivers a replacement when an insured car gets wrecked. Park cars in your safehouse garage.
- **Tow trucks.** A real truck comes, hooks your car and hauls it to LS Customs.

  <img src="docs/media/tow.jpg" width="640" alt="A tow truck pulled up next to your car">
- **Consequences.** Hit someone and they get out calm, angry or ready to fight. Drive off and it's a hit-and-run. Honk
  and drivers honk back. There are wrecks up ahead, speed cameras, plate checks, and license points that can get you
  suspended.
- **Getting around without a car.** Taxis (**U**), a city bus running a real loop, the metro, riding on top of freight
  trains, and hitchhikers on country roads who pay for gas.
- **Leonida Radio.** Your own music in any car, plus **M** to search for any song and play it seconds later.

### Your body
- **Needs.** Food and energy that drain, and fitness that grows at the gym and raises your real stats.
- **Places.** Shop at 24/7s, eat from your bag anywhere, buy hot dogs and burgers at stands, drink at bars until you're
  wobbly, work out at Muscle Sands, sleep at a safehouse or at her place.
- **Injuries.** No health regeneration. The leg makes you limp, the arm shakes your aim, the head blurs your vision.
  Crashes and falls hurt. First aid with **B**, or a hospital and a bill.
- **The action wheel** (**I**): snacks, gestures, emotes, work, fitness, car controls, and commands for your girlfriend
  and your dog. Time slows while it's open.
- **Your dog.** Adopt a stray or pet someone else's. Yours follows you, rides along, sits, fetches, and attacks what you
  aim at if you want it to.

### The world
- **Regional weather.** Los Santos, Blaine County and the north each have their own sky, with storms and rare
  hurricanes. Weazel Weather posts warnings.
- **Emergency services.** Ambulances with paramedics who treat the hurt, fire trucks that put out fires, and tow trucks
  that clear wrecks.

  <img src="docs/media/ambulance.gif" width="640" alt="An ambulance arrives and paramedics kneel by a man on the sidewalk">
- **Construction sites** that work during the day: bulldozers, forklifts, mixers, and crews drilling and welding.
- **Leonida Live**, a live social feed of what's happening around the city.
- **The chaos director** (off by default): set how much the world throws at you.
- **Day length** from normal up to real time, extended draw distance, film looks, a minimal HUD, holidays, and fireworks
  at New Year and on the 4th of July.

### The classic trainer
<img src="docs/media/bodyhop.gif" width="760" alt="Body hop into a stranger, then a shockwave">

God mode, vehicles (400+ to spawn, Los Santos Customs), weapons, money, teleports, time and weather, a wardrobe for you
and your girlfriend, photo mode with poses, powers (telekinesis, flight, shockwaves, lightning), rewinding time, and
taking over anyone's body.

## Installing

### What you need

- **GTA V Enhanced** (the 2025 PC version), Story Mode.
- **[ScriptHookV](http://www.dev-c.com/gtav/scripthookv/)**, a build that supports Enhanced and your game version. It isn't
  included here because its license doesn't allow re-hosting.
- **For AI voices and dialogue:** Linux with PipeWire (the game runs through Proton). See
  [the companion section](#the-ai-companion) below. Without it, everything else still works and people use built-in offline lines.

### Windows

1. Copy `ScriptHookV.dll` and `dinput8.dll` (plus `xinput1_4.dll` if your ScriptHookV build has one) from ScriptHookV's
   `bin` folder into the game folder.
2. Download this repository (**Code → Download ZIP**, or the zip from [Releases](../../releases)) and unzip it.
3. Right-click `install.ps1` → **Run with PowerShell**. It finds your game folder, copies `game\StoryTrainerLoader.asi`
   and `game\args.txt` there, and copies `GTAV_StoryTrainer` into your **Documents** folder. If your game is somewhere
   unusual, run it as `.\install.ps1 -GameDir "D:\path\to\Grand Theft Auto V Enhanced"`.
4. Turn off BattlEye in the Rockstar Games Launcher (Settings → Grand Theft Auto V Enhanced). `args.txt` does the same
   at launch.
5. Start **Story Mode** and press **F4**.

Prefer to do it by hand? `game\*` goes into the game folder, and `GTAV_StoryTrainer` goes into
`Documents\GTAV_StoryTrainer`. The mod looks for it there.

### Linux (Steam / Proton)

1. Put ScriptHookV's `ScriptHookV.dll`, `dinput8.dll` and `xinput1_4.dll` plus this repo's `game/StoryTrainerLoader.asi`
   and `game/args.txt` into the game folder.
2. Put the `GTAV_StoryTrainer` folder in the Documents folder **inside the game's Proton prefix**:
   `~/.steam/steam/steamapps/compatdata/3240220/pfx/drive_c/users/steamuser/Documents/GTAV_StoryTrainer`
   (a symlink to wherever you keep it works too).
3. Steam → GTA V Enhanced → Properties → Launch options:
   `WINEDLLOVERRIDES="dinput8,xinput1_4=n,b" %command%`
4. Set up the companion (next section), start it, then start the game.

### The AI companion

The companion is a small Python app that runs next to the game. It handles the AI, the voices, your microphone and the
car radio. The game talks to it on `127.0.0.1:8765`.

```bash
cd GTAV_StoryTrainer/companion
./setup.sh      # once: Python packages + the Kokoro voice model (~115 MB)
./run.sh        # every time you play
```

It needs Python 3.11+, PipeWire (`pw-play`, `pw-record`) and `ffmpeg`. It runs at low priority on two CPU threads, so
the game keeps the CPU.

**Picking the AI:** in game, go to **F4 → Dating → AI & Voice → AI Provider**.

| Provider | What you need | Notes |
|---|---|---|
| Claude (login) | the [`claude` CLI](https://code.claude.com/docs/en/overview), logged in | Default. No API key. |
| Anthropic API | an API key | |
| OpenAI | an API key | |
| Google Gemini | an AI Studio key | |
| OpenRouter, Groq, DeepSeek, xAI | an API key | Any model name they offer |
| **Ollama** | nothing | **Fully offline.** Shares your GPU with the game. |
| Any OpenAI-compatible server | a URL | LM Studio, llama.cpp, vLLM... |

Paste a key with **Paste API Key from Clipboard** and hit **Test Connection**. Keys are saved only in
`companion/ai_settings.json` on your machine, never in the game's files. The AI is only called when something
happens (you talk, someone new walks up, a friend texts), and it uses the small, cheap models by default.

## Controls

| Key | |
|---|---|
| **F4** | Mod menu |
| **N** (hold) | Talk to whoever you're looking at, riding with, or calling |
| **I** | Action wheel (eat, emote, girlfriend and dog commands) |
| **K** | Phone |
| **E** | Use whatever's here: shop, bar, gym, bed, pump, hospital |
| **B** | First aid |
| **U** | Hail a taxi |
| **L** / **G** | Zip-tie someone / grab a human shield (weapon out) |
| **Y** | Surrender to the cops |
| **H** / **J** | Carry / drag a body |
| **O** | Cruise control |
| **M** | Search for a song (in a car) |

Every other control is in [FEATURES.md](FEATURES.md#2-controls-cheat-sheet).

## Before you play GTA Online

Run `install.ps1 -Uninstall`, remove `ScriptHookV.dll`, `dinput8.dll` and `xinput1_4.dll` from the game folder, and turn
BattlEye back on. Mods aren't allowed online and can get your account banned. The mod won't open in an online
session anyway, but the files shouldn't be there.

## Good to know

- **Story Mode only, Enhanced edition only.**
- **The AI companion is Linux-only for now** because it plays audio through PipeWire. On Windows the mod runs fully,
  but people use built-in lines instead of AI voices.
- **Replies take 2 to 4 seconds.** People say a quick "Hm?" or "Whoa!" right away so it doesn't feel dead.
- **It's AI, so it's not scripted.** The same situation plays out differently each time, and occasionally someone
  does something strange. That's half the fun.
- **Your data stays local.** Your microphone is transcribed on your PC, voices are generated on your PC, and
  conversation memories are saved in `companion/memory/`. Only the text of a conversation goes to the AI provider
  you picked, and with Ollama nothing leaves your machine.
- **Music:** drop your own MP3s into `companion/music/`, or use **M** in a car. No music ships with the mod.

Something not working? The [troubleshooting table](FEATURES.md#19-troubleshooting) covers the usual suspects (companion
not connected, mic not picking you up, a "Press E" spot in the wrong place).

## Credits

Made by **[@Viral_Codes](https://github.com/viralvaghela)**.

Built on [ScriptHookV](http://www.dev-c.com/gtav/scripthookv/) by Alexander Blade. Voices by
[Kokoro](https://github.com/thewh1teagle/kokoro-onnx), speech recognition by
[faster-whisper](https://github.com/SYSTRAN/faster-whisper), icons by [Lucide](https://lucide.dev) (ISC), interface font
[Inter](https://rsms.me/inter/) (OFL). Licenses for bundled assets are in `GTAV_StoryTrainer/assets/licenses`.

## Legal

- **Unofficial fan mod.** Leonida Unleashed is not affiliated with, endorsed or sponsored by Rockstar Games or Take-Two
  Interactive. Grand Theft Auto, GTA V and the in-game names, brands and places it refers to (Los Santos, iFruit, Weazel
  News, Fleeca, Premium Deluxe Motorsport and others) belong to their owners and are mentioned only to describe what the
  mod does inside the game.
- **No game files.** This repository contains no Rockstar code or assets and does not include ScriptHookV. You need your
  own legally purchased copy of GTA V Enhanced. The clips and screenshots are from the author's own gameplay.
- **Single-player only.** Mods are not allowed in GTA Online and using them there can get your account banned. The mod
  refuses to open online, but remove it before you play online anyway. Using any mod is at your own risk.
- **Free and non-commercial.** The mod is free. Please don't sell it or bundle it into paid products.
- **AI-generated content.** What people say in the game is generated live by an AI model (a cloud provider you choose,
  or a local one). It is not written or reviewed by the author and can be inaccurate, rude or inappropriate. All
  characters and conversations are fictional. You are responsible for following your AI provider's terms of use and for
  any costs they charge.
- **Your data.** Your microphone is transcribed on your own PC. The text of your conversations is sent to the AI provider
  you picked and is handled under their privacy policy (with Ollama nothing leaves your PC). API keys are stored in plain
  text in `companion/ai_settings.json`; keep that file private.
- **Music.** No music ships with the mod. The in-car song search uses yt-dlp to fetch audio from YouTube, which may be
  against YouTube's terms or copyright law where you live. Only download or add music you have the right to use.
- **No warranty.** The mod is provided "as is", without warranty of any kind. The author is not liable for any damage,
  lost saves, bans or other problems that come from using it. Back up your saves.
- **Rights holders:** if you believe something here infringes your rights, open an issue and it will be dealt with quickly.

### Third-party software

| Component | License | Included? |
|---|---|---|
| [ScriptHookV](http://www.dev-c.com/gtav/scripthookv/) | its own license | No, download it yourself |
| [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) voice model | Apache 2.0 | No, `setup.sh` downloads it |
| [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) | MIT | No, installed by `setup.sh` |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper), onnxruntime | MIT | No, installed by `setup.sh` |
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | Unlicense | No, installed by `setup.sh` |
| PyQt6, piper-tts (optional) | GPL-3.0 | No, installed by `setup.sh` |
| [Lucide](https://lucide.dev) icons | ISC | Yes, baked into the menu art (`assets/licenses`) |
| [Inter](https://rsms.me/inter/) font | OFL 1.1 | Yes (`assets/licenses`) |
