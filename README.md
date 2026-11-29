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
  will sometimes start their own conversation that you can listen in on.

### Dating, a girlfriend, and the aftermath

<img src="docs/media/date.gif" width="760" alt="A date on the beach ending in a hug and kiss">

Walk up to any woman and try your luck. Each one has a hidden personality (a foodie, a party girl, someone shy, an
adrenaline junkie...) and an interest meter from 0 to 100 that the AI moves based on what you actually say and do.
Take her for tacos, to the Observatory at sunset, skydiving, or propose on the spot (bold). Get interest high enough
and she might become your girlfriend, who keeps her memory of you between sessions.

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

Cops only come after you if a witness reports you, so you can stop the call before it goes through. Surrender with
**Y** and you get booked at Mission Row with a list of your charges.

### On the road

<img src="docs/media/storm.gif" width="760" alt="Driving into a hurricane with the digital dashboard">

Every car gets a digital dashboard, an ignition, fuel, wear, turn signals and cruise control. You park at a pump,
hold the nozzle and watch the gallons count up. Speed past a cop and he pulls you over. Pull over, and he walks to
your window and you can talk your way out of it (or not). Los Santos, Blaine County and the north each have their own
weather, and once in a while a hurricane hits the city.

| | | |
|---|---|---|
| <img src="docs/media/pump.jpg" alt="Refuelling at the pump"> | <img src="docs/media/pulled-over.jpg" alt="Pulled over in the rain"> | <img src="docs/media/taxi.jpg" alt="Hailing a taxi in the storm"> |
| Fill up at the pump. Drive off without paying and they call it in. | Pulled over in a storm. The cop decides: warning, ticket or arrest. | Hail a cab with **U**, ride in the back, tell the driver to step on it. |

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

### And the rest

Friends text you and invite you to barbecues and house parties that are actually there. A city bus runs a real loop and
you can ride the metro. Construction sites work during the day. Ambulances and fire trucks show up when someone's hurt.
Crashes have consequences, hit-and-runs get reported, and your license collects points. You can carry bodies, break into
cars and sell the loot to a fence.

There's also the classic trainer stuff (god mode, vehicles, weapons, teleports, time and weather) if you just want to mess around.

The full list, with every control and setting, is in **[FEATURES.md](FEATURES.md)**.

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

Grand Theft Auto V is a trademark of Take-Two Interactive. This is an unofficial fan mod, not affiliated with or
endorsed by Rockstar Games or Take-Two.
