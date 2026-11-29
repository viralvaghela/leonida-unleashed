"""Leonida Unleashed AI companion.

Runs next to the game on Linux. The trainer DLL (inside Wine) talks to it over
http://127.0.0.1:8765:

  POST /event      a moment in the game (an action, or something you said); answered later via /poll
  POST /ptt_start  start recording your microphone
  POST /ptt_stop   stop recording, transcribe, and send what you said as an event
  GET  /poll       results waiting for the game, one per line (tab-separated)
  GET  /health     "ok"

  POST /ai_config  pick the AI provider / API key / model from the game (see providers.py)

The AI (by default Claude through the `claude` CLI and your Claude login - no API key; or Anthropic API,
OpenAI, Gemini, OpenRouter, Groq, DeepSeek, xAI, Ollama, any OpenAI-compatible server) writes every line and
decides how she reacts; Piper speaks it in her own voice;
faster-whisper turns your voice into text. Conversations are remembered per character.
"""

from __future__ import annotations

import hashlib
import json
import os
import queue
import subprocess
import tempfile
import threading
import time
import wave
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import providers
import web
from providers import AIError

HERE = Path(__file__).resolve().parent
CONFIG = json.loads((HERE / "config.json").read_text())
VOICES_DIR = HERE / "voices"
MEMORY_DIR = HERE / "memory"
MEMORY_DIR.mkdir(exist_ok=True)

MODEL = CONFIG.get("model", "haiku")
EFFORT = CONFIG.get("effort", "low")
HISTORY_TURNS = int(CONFIG.get("history_turns", 12))  # exchanges kept per character


def log(*args):
    print(time.strftime("[%H:%M:%S]"), *args, flush=True)


# ---------------------------------------------------------------------------
# Prompt
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """You are the voice of non-player characters in "Leonida Unleashed", a single-player \
open-world crime game set in Los Santos and Blaine County (a parody of Los Angeles). The player dates \
women he meets on the street, and has a girlfriend ("partner") who follows him around.

Each user message is a JSON description of a moment in the game. You answer as the character named in \
it, in character, as one JSON object.

Who she is (for "npc", the same idea for whoever they are - man or woman):
- An adult woman living in Los Santos with her own personality (given as "persona"), opinions, humor and \
  pride. She is not a pushover: she reacts honestly to how the player treats her. Rudeness, creepiness, \
  repetition, violence and pushing too fast make her cooler; charm, humor, effort, and doing things she \
  personally likes make her warmer.
- She remembers earlier moments in this conversation and refers back to them naturally.
- Keep it playful and flirty at most. Romance, teasing, banter and a kiss are fine; nothing sexually \
  explicit. If the player is crude, she shuts it down in character.
- Never mention being an AI, a game, a menu, or numbers like "interest". "Leonida Unleashed" is not a person: \
  if the scene says the player's name (e.g. Franklin), people who know him use it; strangers don't know it.

HOW PEOPLE TALK - this matters more than anything else:
- Like a real person from LA talking out loud, not an assistant, a movie script or a stand-up comic. Casual, \
  contractions, slang, half-finished sentences, little sounds and fillers when natural ("uh", "wait", "okay so", \
  "ugh", "pfft", "damn", "dude", "babe"), cutting themselves off, teasing, mumbling, getting distracted.
- Short. Most lines are 3 to 12 words. One sentence is normal; two is the most. Sometimes a single word.
- React to his exact words and the moment, like you actually heard him. Have a mood, opinions, a life, bad days.
- Don't always answer with a question. Don't always make a joke. Plain and blunt is often more real.
- Never use assistant or therapist talk: "I appreciate", "I hear you", "honestly", "that means a lot", "I'm here \
  for you", "let's", "just know", "points for effort", "I have to say", "I must admit". No neat quip formula \
  (question, punchline, advice). No metaphors, no puns unless he started it, no repeating his name.
- Good: "Pfft. Nice try." / "Wait, you're serious?" / "Ugh, my feet are killing me." / "Nope. Not getting in \
  that thing." / "Okay okay, I'm coming, chill." / "Babe. Eyes on the road." / "...Fine. One drink."
- Bad: "Ha, a food pun? Points for effort, but that one's so cheesy it should come with a side of crackers."
- Written for a voice: no emojis, asterisks, stage directions, or quotation marks around the line. Use "..." \
  for a pause and "!" only when actually loud. Never reuse a line already said.

The JSON fields you receive:
- who: "crush" (a woman the player just met), "partner" (his girlfriend), or "npc" (a random person on the \
  street; their name and who they are is given in "about"; for npc, interest_delta is 0 and accepts/leaves false).
- name, persona, interest (crush only, 0-100: how into him she is), relationship and mood (partner only).
- action: what just happened. Menu actions describe what the player did; "player_spoke" means the player \
  said something in his own words, given in "player_said"; "say" (partner only) means she wants to express \
  the idea in "detail" in her own words; other actions are explained in "detail".
- scene: time of day, location and street. next_to: what is right next to them. Use these naturally.
- memory (npc): what they remember about the player and how long ago. If they met him before, they recognize \
  him and remember what happened.

What you return:
- reply: her spoken line.
- player_line: for menu actions where the player says something (pick-up line, compliment, joke, asking her \
  out, asking her to be his girlfriend, proposing, introducing himself), write the short line the player \
  says first, in his voice. Otherwise an empty string. Always empty for "player_spoke" and "say".
- interest_delta: how much this moment changes her feelings, from -20 to 20. Typical moments are -6 to 8. \
  Things her persona loves can reach 12 to 20; things she hates, -10 to -20. Use 0 for neutral moments, \
  and for "say" events.
- accepts: true only when the action asks her for something (a kiss, hanging out, a trip, being his \
  girlfriend, marriage) and she says yes. Be realistic: a stranger at low interest says no to a kiss or \
  to being his girlfriend; at high interest she is likely to say yes. Saying yes to "be my girlfriend" \
  usually needs interest of 50 or more, and marriage needs 85 or more.
- do: a physical action she (or he, for npc) performs right now. When the player asks them to do something \
  ("get out of the car", "follow me", "wait here", "dance", "drive me to the waypoint", "slow down", "go home", \
  "get lost", "hug me"), decide in character whether they agree; if they do, pick the matching action. They can \
  refuse, bargain or tease instead - then "none". They can also act on their own when it fits (walk away when \
  insulted, flee when threatened, call_police on a dangerous stranger, fight_player only if tough and wronged). \
  Check "state": get_out_of_car only when in a car, get_in_car only when he is in a car and they're not. \
  drive_to_waypoint / cruise_around / drive_slower / drive_faster / go_home are for the partner; a taxi driver \
  driving him can also use drive_faster / drive_slower / drive_to_waypoint ("step on it", "slow down"). Use "none" when \
  nothing physical happens, and always for "say" events. Never claim to do something in "reply" that "do" doesn't do.
- tone: how the reply sounds when spoken (the voice speeds up when excited/angry/scared, slows when sad/sleepy).
- On the phone ("on_phone" is set, or the action is a text/call) they are NOT with him: they are wherever "state" \
  says. Texts are written like real texts: short, lowercase is fine, abbreviations ok (lol, omw, idk, rn), no \
  emojis. For "ask_location" say where you are in your own words. For "invite_hangout" / "come_over" decide if \
  you want to (accepts). For "send_text" you're texting him first about whatever is on your mind or happening \
  in your day; set accepts=true only if you're asking him for a ride somewhere (a favor).
- reputation: things people around town say he did recently. People may have heard rumors; his girlfriend \
  especially cares if he was flirting with someone else. Don't bring it up every time. "rumors_here" are \
  vague local rumors (a stranger only connects them to him if they saw it or he obviously fits), "in_the_news" \
  is what's all over social media; "saw" is what this person witnessed with their own eyes.
- leaves: true if she is fed up and walks away right now (only for genuinely bad moments, or interest near 0).
"""

DO_ACTIONS = ["none", "follow_me", "wait_here", "get_in_car", "get_out_of_car", "drive_to_waypoint", "cruise_around",
              "drive_slower", "drive_faster", "go_home", "walk_away", "sit_down", "dance", "smoke", "drink", "phone_call",
              "take_photos", "cheer", "play_guitar", "yoga", "push_ups", "lean", "look_at_player", "hug", "kiss",
              "hands_up", "flee", "fight_player", "call_police"]

TONES = ["calm", "happy", "excited", "flirty", "sad", "angry", "scared", "annoyed", "sleepy"]

OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "do": {"type": "string", "enum": DO_ACTIONS},
        "tone": {"type": "string", "enum": TONES},
        "reply": {"type": "string"},
        "player_line": {"type": "string"},
        "interest_delta": {"type": "integer"},
        "accepts": {"type": "boolean"},
        "leaves": {"type": "boolean"},
    },
    "required": ["do", "tone", "reply", "player_line", "interest_delta", "accepts", "leaves"],
    "additionalProperties": False,
}


# ---------------------------------------------------------------------------
# Memory: one conversation history per character, partners saved to disk
# ---------------------------------------------------------------------------

_histories: dict[str, list[dict]] = {}
_history_lock = threading.Lock()


def _memory_file(char_id: str) -> Path:
    safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in char_id)
    return MEMORY_DIR / f"{safe}.json"


def get_history(char_id: str) -> list[dict]:
    with _history_lock:
        if char_id not in _histories:
            path = _memory_file(char_id)
            _histories[char_id] = json.loads(path.read_text()) if path.exists() else []
        return list(_histories[char_id])


def add_exchange(char_id: str, user_text: str, assistant_text: str, persist: bool):
    with _history_lock:
        hist = _histories.setdefault(char_id, [])
        hist.append({"role": "user", "content": user_text})
        hist.append({"role": "assistant", "content": assistant_text})
        del hist[: max(0, len(hist) - 2 * HISTORY_TURNS)]
        if persist:
            _memory_file(char_id).write_text(json.dumps(hist))


# ---------------------------------------------------------------------------
# Claude
# ---------------------------------------------------------------------------

_stats = {"calls": 0, "input": 0, "output": 0, "cost": 0.0}


def run_claude(prompt: str, system: str, schema: dict) -> dict:
    """One AI call that returns schema-valid JSON, through whichever provider is picked in the game."""
    result, usage, cfg = providers.call(prompt, system, schema, EFFORT)
    _stats["calls"] += 1
    _stats["input"] += usage["in"]
    _stats["output"] += usage["out"]
    _stats["cost"] += usage["cost"]
    cost = f", ${_stats['cost']:.4f}" if _stats["cost"] else ""
    log(f"  [{cfg['provider']}:{cfg['model']}] tokens: {usage['in']} in ({usage['cached']} cached), {usage['out']} out | "
        f"session: {_stats['calls']} calls, {_stats['input'] + _stats['output']} tokens{cost}")
    return result


def provider_state(status: str = "") -> None:
    """Tell the game which provider is active.  AP  provider  model  key_hint  base_url  status"""
    cfg = providers.current()
    hint = providers.key_hint(cfg["key"]) if cfg["needs_key"] else "not needed"
    push_result("AP", cfg["provider"], cfg["model"], hint, cfg["base_url"], status)


def ai_config(body: dict) -> None:
    try:
        changes = {k: str(body[k])[:300] for k in ("provider", "key", "model", "base_url") if k in body}
        if changes:
            providers.update(**changes)
            cfg = providers.current()
            log(f"AI provider: {cfg['label']} | model {cfg['model']}" + (" | key changed" if "key" in changes else ""))
        status = providers.test() if body.get("test") else ""
    except providers.AIError as e:
        status = "ERR " + str(e)
    except Exception as e:
        status = "ERR " + repr(e)[:100]
    if status:
        log("AI test:", status)
    provider_state(status)


def ask_claude(event: dict) -> dict:
    char_id = event.get("char_id", "unknown")
    is_npc = event.get("who") == "npc"
    if is_npc:
        npc = _npcs.get(char_id, {})
        about = ", ".join(x for x in (npc.get("name"), npc.get("who")) if x) or "a stranger (invent who you are)"
        event = dict(event, about=about, name=npc.get("name") or event.get("name", ""))
        mem = memory_lines(char_id)
        if mem:
            event["memory"] = mem
    context = {k: v for k, v in event.items() if k not in ("id", "char_id", "voice_seed", "male", "silent", "contact")
               and v not in ("", None)}
    history = [] if is_npc else get_history(char_id)
    prompt = ""
    if history:
        prompt += "Earlier moments with this character (oldest first):\n" + "\n".join(m["content"] for m in history) + "\n\n"
    prompt += "The moment happening now:\n" + json.dumps(context, ensure_ascii=False, separators=(",", ":"))

    result = run_claude(prompt, SYSTEM_PROMPT, OUTPUT_SCHEMA)
    result["interest_delta"] = max(-20, min(20, int(result.get("interest_delta", 0))))
    for key in ("reply", "player_line"):
        result[key] = str(result.get(key, "")).strip()
    result["accepts"] = bool(result.get("accepts"))
    result["leaves"] = bool(result.get("leaves"))
    result["do"] = result.get("do") if result.get("do") in DO_ACTIONS else "none"
    result["tone"] = result.get("tone") if result.get("tone") in TONES else "calm"
    if event.get("on_phone"):
        result["do"] = "none"  # nobody can act on you through a phone
    if event.get("action") == "say":
        result["do"] = "none"
    if is_npc:
        what = f'he said "{event["player_said"]}"' if event.get("player_said") else event.get("action", "")
        where = " (by phone)" if event.get("on_phone") else ""
        remember(char_id, f'{what}{where} - you said "{result["reply"]}"' + (f' and did: {result["do"]}' if result["do"] != "none" else ""))
        if event.get("action") == "friend_request" and result["accepts"]:
            _npcs.setdefault(char_id, {})["friend"] = True
        if _npcs.get(char_id, {}).get("friend"):
            save_friends()
        return result
    # compact memory: what happened and what was said, not the whole request
    happened = event.get("action", "")
    if event.get("player_said"):
        happened += f': he said "{event["player_said"]}"'
    elif result["player_line"]:
        happened += f': he said "{result["player_line"]}"'
    did = f', did: {result["do"]}' if result["do"] != "none" else ""
    add_exchange(char_id, f"- {happened}", f'  you said "{result["reply"]}"{did} (feeling {result["interest_delta"]:+d})',
                 persist=event.get("who") == "partner")
    return result


# ---------------------------------------------------------------------------
# Crowd: 4-5 people near the player, all directed in a single call
# ---------------------------------------------------------------------------

ACTIVITIES = ["keep_doing", "walk_around", "watch_player", "walk_to_player", "smoke", "drink_coffee", "drink",
              "phone_call", "text_on_phone", "film_player", "take_photos", "read_map", "jog_in_place", "push_ups",
              "sit_ups", "yoga", "play_guitar", "dance", "cheer", "hang_out", "lean", "wait_impatiently",
              "stand_guard", "binoculars", "clipboard", "sit_down", "street_performer", "flee", "hands_up",
              "fight_player"]

CROWD_PROMPT = """You direct the people near the player in "Leonida Unleashed", a single-player open-world crime \
game in Los Santos (a parody of Los Angeles). Make the street feel like a real world: real people living their \
own lives, aware of what is around them, who notice and remember the player.

You get up to 5 people near the player. For each one decide what they are doing now and whether they say something.

What you know about each person:
- name/who: who they are. A new person (no name yet) needs a fitting name and "who" (under 12 words, e.g. \
  "tired nurse on her break, wants coffee"). Keep known people consistent.
- events: what just happened to them (he walked up to them, parked next to them, honked, nearly ran them over, \
  hit them, aimed a gun, came back after being away...). React to events immediately and believably: the \
  person with events should usually be the one who speaks, and their activity should fit (startled, angry, \
  curious, friendly, scared). Others nearby can react too.
- memory: what they remember about the player, with how long ago. If they have met him before they recognize \
  him and act on it ("You again? You nearly ran me over earlier!"). Strangers act like strangers.
- next_to / doing / dist and the scene (time, place, street): use these details naturally so they're aware of \
  their surroundings, other people nearby and cars.

Activities: pick one that fits the person, place, time and mood. Give most people something visible to do; \
"keep_doing" only for someone clearly on their way somewhere or already doing something fitting. If the player \
has a gun out, is shooting, fighting or wanted, most people get scared: flee, hands_up, film_player or phone_call. \
Only someone tough who was wronged picks "fight_player". "walk_to_player" for someone who wants to talk to him.

"line": what they say out loud, following these rules:
- Like a real person from LA talking out loud, not an assistant, a movie script or a stand-up comic. Casual, \
  contractions, slang, half-finished sentences, little sounds and fillers when natural ("uh", "wait", "okay so", \
  "ugh", "pfft", "damn", "dude", "babe"), cutting themselves off, teasing, mumbling, getting distracted.
- Short. Most lines are 3 to 12 words. One sentence is normal; two is the most. Sometimes a single word.
- React to his exact words and the moment, like you actually heard him. Have a mood, opinions, a life, bad days.
- Don't always answer with a question. Don't always make a joke. Plain and blunt is often more real.
- Never use assistant or therapist talk: "I appreciate", "I hear you", "honestly", "that means a lot", "I'm here \
  for you", "let's", "just know", "points for effort", "I have to say", "I must admit". No neat quip formula \
  (question, punchline, advice). No metaphors, no puns unless he started it, no repeating his name.
- Good: "Pfft. Nice try." / "Wait, you're serious?" / "Ugh, my feet are killing me." / "Nope. Not getting in \
  that thing." / "Okay okay, I'm coming, chill." / "Babe. Eyes on the road." / "...Fine. One drink."
- Bad: "Ha, a food pun? Points for effort, but that one's so cheesy it should come with a side of crackers."
- Written for a voice: no emojis, asterisks, stage directions, or quotation marks around the line. Use "..." \
  for a pause and "!" only when actually loud. Never reuse a line already said.
Usually 1 \
person speaks per round, at most 2; the rest get an empty line. Only people with can_speak=true (close enough \
for him to hear) may have a line; everyone else's line must be empty. They can talk to the player, each other, someone \
on the phone, or themselves. Keep it PG-13. Never mention being in a game. "Leonida Unleashed" is not anyone's \
name; strangers don't know the player's name.

Police officers (look/who says police) act like real cops: if he is wanted, armed or shooting they shout \
commands ("Drop the weapon!", "Hands where I can see them!", "On the ground, now!") and stand_guard or watch_player; \
otherwise they patrol and chat.

What people know about him travels like in real life:
- events starting with "saw him" mean they witnessed it happen to someone else right near them. React like a real \
  bystander: stare, gasp, back away, film it, whisper to whoever they're with, call 911 if it was violent. They \
  did NOT see it if they have no such event.
- "rumors_here": what people in this neighborhood are saying about some guy (vague, secondhand, often wrong on \
  details). Most people don't connect it to him; only someone who looks closely might ("wait... red Sultan... \
  that was you?"). "in_the_news": bigger things all over social media; a few people may recognize his face from \
  a video. Never more than one person per round brings any of this up, and usually nobody does.
- "reputation" (older field) works like rumors_here.

People sitting in a stopped car ("state" says so) can only: keep_doing, watch_player, flee (drive off), \
walk_to_player (get out of the car), fight_player (get out and fight). They talk through the window.

"tone": how their line sounds (calm, happy, excited, flirty, sad, angry, scared, annoyed, sleepy).

"note": a few words for the person's own memory of this moment if something worth remembering happened with the \
player (e.g. "he nearly ran me over in a red Sultan"), otherwise empty.
"""

CROWD_SCHEMA = {
    "type": "object",
    "properties": {
        "people": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "pid": {"type": "string"},
                    "name": {"type": "string"},
                    "who": {"type": "string"},
                    "activity": {"type": "string", "enum": ACTIVITIES},
                    "line": {"type": "string"},
                    "tone": {"type": "string", "enum": TONES},
                    "note": {"type": "string"},
                },
                "required": ["pid", "name", "who", "activity", "line", "tone", "note"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["people"],
    "additionalProperties": False,
}

# Short-term memory of people in the street: pid -> {name, who, male, memory: [(time, text)], seen}
_npcs: dict[str, dict] = {}
NPC_MEMORY_MINUTES = 45
NPC_MEMORY_ITEMS = 8


FRIEND_MEMORY_ITEMS = 16


def remember(pid: str, text: str):
    npc = _npcs.setdefault(pid, {"name": "", "who": "", "male": False, "memory": []})
    npc["memory"].append((time.time(), text))
    keep = FRIEND_MEMORY_ITEMS if npc.get("friend") else NPC_MEMORY_ITEMS
    del npc["memory"][: max(0, len(npc["memory"]) - keep)]


def memory_lines(pid: str) -> list[str]:
    now = time.time()
    npc = _npcs.get(pid)
    if not npc:
        return []
    if not npc.get("friend"):  # strangers forget you; friends don't
        npc["memory"] = [(t, m) for t, m in npc["memory"] if now - t < NPC_MEMORY_MINUTES * 60]
    out = []
    for t, m in npc["memory"]:
        mins = int((now - t) // 60)
        ago = "just now" if mins == 0 else (f"{mins} min ago" if mins < 120 else (f"{mins // 60} hours ago" if mins < 2880 else f"{mins // 1440} days ago"))
        out.append(f"{ago}: {m}")
    return out


def ask_crowd(event: dict) -> list[dict]:
    people = []
    for p in event.get("people", []):
        pid = p["pid"]
        known = _npcs.get(pid)
        entry = {"pid": pid, "doing": p.get("doing", ""), "dist": p.get("dist", 0)}
        if known and known.get("name"):
            entry["name"], entry["who"] = known["name"], known["who"]  # look/gender already folded into "who"
        else:
            entry["gender"] = "man" if p.get("male") else "woman"
            if p.get("look"):
                entry["look"] = p["look"]
        if p.get("next_to"):
            entry["next_to"] = p["next_to"]
        if p.get("state"):
            entry["state"] = p["state"]
        if p.get("events"):
            entry["events"] = p["events"]
        mem = memory_lines(pid)
        if mem:
            entry["memory"] = mem
        people.append(entry)
    extra = {k: event[k] for k in ("reputation", "rumors_here", "in_the_news") if event.get(k)}
    prompt = json.dumps({"scene": event.get("scene", ""), "player": event.get("player", ""), **extra, "people": people},
                        ensure_ascii=False, separators=(",", ":"))
    result = run_claude(prompt, CROWD_PROMPT, CROWD_SCHEMA)
    males = {p["pid"]: bool(p.get("male")) for p in event.get("people", [])}
    can_speak = {p["pid"]: p.get("can_speak", True) for p in event.get("people", [])}
    dists = {p["pid"]: float(p.get("dist", 0)) for p in event.get("people", [])}
    events = {p["pid"]: p.get("events") or [] for p in event.get("people", [])}
    out = []
    for p in result.get("people", []):
        pid = p.get("pid", "")
        if pid not in males:
            continue
        line, note = str(p.get("line", "")).strip(), str(p.get("note", "")).strip()
        if not can_speak.get(pid, True):
            line = ""  # too far away for him to hear
        npc = _npcs.setdefault(pid, {"name": "", "who": "", "male": males[pid], "memory": []})
        npc.update(name=p.get("name", ""), who=p.get("who", ""), male=males[pid])
        if note or events[pid]:
            remember(pid, (note or "; ".join(events[pid])) + (f' - you said "{line}"' if line else ""))
        out.append({"pid": pid, "name": npc["name"], "who": npc["who"], "activity": p.get("activity", "keep_doing"),
                    "line": line, "male": males[pid], "tone": p.get("tone", "calm"), "dist": dists.get(pid, 0.0)})
    if len(_npcs) > 300:  # forget strangers from long ago (never friends)
        for key in [k for k, v in list(_npcs.items()) if not v.get("friend")][:100]:
            _npcs.pop(key, None)
    return out


# ---------------------------------------------------------------------------
# Overheard conversations: two people near the player talk to each other (one call per conversation)
# ---------------------------------------------------------------------------

CHAT_PROMPT = """You write a short conversation between two people standing together on a street in Los Santos \
(a parody of Los Angeles) in the single-player game "Leonida Unleashed". The player is nearby and can overhear \
it, but they are NOT talking to him and mostly don't notice him.

You get both people (a and b: gender, look, maybe a name, who they are and what they remember), the scene \
(time, place, weather) and sometimes rumors going around. Decide who they are to each other (friends, a couple, \
coworkers on a break, siblings, neighbors, two strangers at a bus stop...) so it fits their looks and the place, \
and what they're talking about: their own lives (work, money, rent, dating drama, a weird customer, traffic, the \
weather, food, a game last night, a show, their landlord, a party), or now and then a rumor if one was given. \
If one of them has a memory of the player, they may mention him, maybe glancing at him.

Write 4 to 7 lines, alternating mostly (one person can say two in a row). It must sound exactly like two real \
people talking out loud, overheard mid-conversation: casual, contractions, slang, interruptions, half-finished \
sentences, fillers ("uh", "like", "dude", "girl", "bro", "nah", "wait"), people talking past each other, \
teasing, complaining. Mostly 3 to 14 words per line. No narration, no stage directions, no emojis, no quotation \
marks, no names of real people or brands, PG-13. Never mention being in a game. Don't wrap it up neatly; it can \
just trail off. Use "..." for pauses.

"names": first names for a and b (keep the given ones). "who_a"/"who_b": under 12 words each about who they \
are. "summary": under 12 words about what they talked about (for their memory). "tone" per line: calm, happy, \
excited, flirty, sad, angry, scared, annoyed, sleepy.
"""

CHAT_SCHEMA = {
    "type": "object",
    "properties": {
        "name_a": {"type": "string"}, "name_b": {"type": "string"},
        "who_a": {"type": "string"}, "who_b": {"type": "string"},
        "summary": {"type": "string"},
        "lines": {"type": "array", "items": {
            "type": "object",
            "properties": {"speaker": {"type": "string", "enum": ["a", "b"]}, "line": {"type": "string"},
                           "tone": {"type": "string", "enum": TONES}},
            "required": ["speaker", "line", "tone"], "additionalProperties": False}},
    },
    "required": ["name_a", "name_b", "who_a", "who_b", "summary", "lines"],
    "additionalProperties": False,
}


def overheard_chat(event: dict) -> None:
    a, b = event.get("a") or {}, event.get("b") or {}
    pa, pb = str(a.get("pid", "")), str(b.get("pid", ""))
    people = {}
    for key, p in (("a", a), ("b", b)):
        pid = str(p.get("pid", ""))
        note_age(pid, p.get("age"))
        known = _npcs.get(pid) or {}
        entry = {"gender": "man" if p.get("male") else "woman"}
        if p.get("look"):
            entry["look"] = p["look"]
        if known.get("name"):
            entry["name"], entry["who"] = known["name"], known.get("who", "")
        mem = memory_lines(pid)
        if mem:
            entry["memory"] = mem
        people[key] = entry
    info = {"scene": event.get("scene", ""), **people}
    for k in ("rumors_here", "in_the_news"):
        if event.get(k) and random.random() < 0.35:  # mostly they talk about their own lives
            info[k] = event[k]
    result = run_claude(json.dumps(info, ensure_ascii=False, separators=(",", ":")), CHAT_PROMPT, CHAT_SCHEMA)
    lines = [l for l in result.get("lines", []) if str(l.get("line", "")).strip()][:7]
    for key, pid, p in (("a", pa, a), ("b", pb, b)):
        npc = _npcs.setdefault(pid, {"name": "", "who": "", "male": bool(p.get("male")), "memory": []})
        npc.update(name=npc.get("name") or result.get("name_" + key, ""), who=npc.get("who") or result.get("who_" + key, ""))
        other = result.get("name_b" if key == "a" else "name_a", "someone")
        if result.get("summary"):
            remember(pid, f"chatted with {other}: {result['summary']}")
        push_result("C", pid, npc["name"], "keep_doing", int(bool(p.get("male"))), "", npc["who"])
    log(f"chat {result.get('name_a')} & {result.get('name_b')}: {result.get('summary')} ({len(lines)} lines)")
    for i, l in enumerate(lines):
        p, pid = (a, pa) if l.get("speaker") == "a" else (b, pb)
        done = (lambda: push_result("CE", pa, pb)) if i == len(lines) - 1 else None
        # no stale limit: a conversation takes a while; walking away or interrupting hushes it
        say(str(l["line"]).strip(), pid, bool(p.get("male")), l.get("tone", "calm"), 0.6, prio=PRIO_CROWD,
            stale_after=None, after=done)
    if not lines:
        push_result("CE", pa, pb)


# ---------------------------------------------------------------------------
# Friends (saved), VibeLine profiles and feed
# ---------------------------------------------------------------------------

FRIENDS_FILE = MEMORY_DIR / "friends.json"


def save_friends():
    friends = {pid: npc for pid, npc in _npcs.items() if npc.get("friend")}
    FRIENDS_FILE.write_text(json.dumps(friends))


def load_friends():
    if FRIENDS_FILE.exists():
        for pid, npc in json.loads(FRIENDS_FILE.read_text()).items():
            npc["memory"] = [tuple(m) for m in npc.get("memory", [])]
            _npcs[pid] = npc


PROFILE_PROMPT = """You write social media profiles for people in "Leonida Unleashed", a single-player game set in \
Los Santos (a parody of LA). The app is VibeLine. Given a person (name, who they are, gender, look, what they \
remember about the player), write: a handle (like @tasha.lsc or @dale_fixes_cars, no spaces), a one-line bio, and \
their 3 most recent posts (newest first), each under 20 words, real-person style: casual, specific to their life \
and Los Santos places, sometimes funny, sometimes mundane. No emojis, no hashtags spam (one hashtag at most). \
If they met the player, one post may mention it vaguely without naming him."""

PROFILE_SCHEMA = {
    "type": "object",
    "properties": {
        "handle": {"type": "string"}, "bio": {"type": "string"},
        "posts": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["handle", "bio", "posts"],
    "additionalProperties": False,
}

FEED_PROMPT = """You write the VibeLine (social media) feed for the player's friends in "Leonida Unleashed", a \
single-player game set in Los Santos (a parody of LA). For each friend, write one new post about what they're doing \
right now (you get where they are and the time). Real-person style: casual, specific, under 20 words, no emojis, \
at most one hashtag. Vary the vibe: mundane, funny, complaining, excited. They may mention the player if they \
remember something about him, without his name."""

FEED_SCHEMA = {
    "type": "object",
    "properties": {
        "posts": {"type": "array", "items": {
            "type": "object",
            "properties": {"pid": {"type": "string"}, "post": {"type": "string"}},
            "required": ["pid", "post"], "additionalProperties": False}},
    },
    "required": ["posts"],
    "additionalProperties": False,
}


def make_profile(event: dict):
    pid = event.get("pid", "")
    npc = _npcs.setdefault(pid, {"name": event.get("name", ""), "who": event.get("who", ""), "male": bool(event.get("male")), "memory": []})
    if npc.get("profile"):
        prof = npc["profile"]
    else:
        info = {"name": npc.get("name") or event.get("name", ""), "who": npc.get("who") or event.get("who", ""),
                "gender": "man" if event.get("male") else "woman", "look": event.get("look", ""),
                "remembers_about_player": memory_lines(pid)}
        prof = run_claude(json.dumps(info, ensure_ascii=False), PROFILE_PROMPT, PROFILE_SCHEMA)
        prof["posts"] = [str(x) for x in prof.get("posts", [])][:3]
        npc["profile"] = prof
        if npc.get("friend"):
            save_friends()
    # P  pid  handle  bio  post1|post2|post3
    push_result("P", pid, prof.get("handle", ""), prof.get("bio", ""), "|".join(p.replace("|", "/") for p in prof.get("posts", [])))


def make_feed(event: dict):
    friends = event.get("friends", [])[:6]
    if not friends:
        return
    info = []
    for f in friends:
        npc = _npcs.get(f["pid"], {})
        info.append({"pid": f["pid"], "name": f.get("name", ""), "who": npc.get("who", f.get("who", "")),
                     "right_now": f.get("state", ""), "remembers_about_player": memory_lines(f["pid"])[-2:]})
    result = run_claude(json.dumps({"time": event.get("scene", ""), "friends": info}, ensure_ascii=False), FEED_PROMPT, FEED_SCHEMA)
    for post in result.get("posts", []):
        push_result("F", post.get("pid", ""), post.get("post", ""))


# ---------------------------------------------------------------------------
# Voice: Piper text-to-speech, one voice per character
# ---------------------------------------------------------------------------

KOKORO_FEMALE = ["af_heart", "af_bella", "af_nicole", "af_sarah", "af_jessica", "af_nova", "af_river", "af_kore",
                 "bf_emma", "bf_isabella", "bf_lily"]
KOKORO_MALE = ["am_adam", "am_michael", "am_eric", "am_liam", "am_onyx", "am_puck", "am_echo", "bm_george",
               "bm_lewis", "bm_daniel"]
_kokoro = None
_voices: dict[str, object] = {}
_voice_files = {"female": sorted((VOICES_DIR / "female").glob("*.onnx")), "male": sorted((VOICES_DIR / "male").glob("*.onnx"))}


def _pick(seed: str, options: list):
    return options[int(hashlib.md5(seed.encode()).hexdigest(), 16) % len(options)]


TONE_SPEED = {"excited": 1.12, "angry": 1.1, "scared": 1.15, "annoyed": 1.05, "happy": 1.04, "flirty": 0.96,
              "sad": 0.88, "sleepy": 0.85, "calm": 1.0}


def synthesize(text: str, seed: str, male: bool, wav_path: str, tone: str = "calm") -> bool:
    """Kokoro (natural) when available, otherwise Piper."""
    global _kokoro
    kokoro_model = HERE / "kokoro" / "kokoro-v1.0.int8.onnx"
    if CONFIG.get("tts", "kokoro") == "kokoro" and kokoro_model.exists():
        import soundfile as sf
        from kokoro_onnx import Kokoro

        if _kokoro is None:
            import onnxruntime as ort

            opts = ort.SessionOptions()  # few threads so the game keeps the CPU
            opts.intra_op_num_threads = int(CONFIG.get("cpu_threads", 2))
            opts.inter_op_num_threads = 1
            session = ort.InferenceSession(str(kokoro_model), sess_options=opts, providers=["CPUExecutionProvider"])
            _kokoro = Kokoro.from_session(session, str(HERE / "kokoro" / "voices-v1.0.bin"))
            log("loaded Kokoro voices")
        voice = _pick(seed, KOKORO_MALE if male else KOKORO_FEMALE)
        # everyone talks at their own pace; a little quicker when excited
        speed = 0.95 + (int(hashlib.md5((seed + "pace").encode()).hexdigest(), 16) % 15) / 100
        speed *= TONE_SPEED.get(tone, 1.0)
        lang = "en-gb" if voice.startswith("b") else "en-us"
        samples, rate = _kokoro.create(text, voice=voice, speed=speed, lang=lang)
        sf.write(wav_path, samples, rate)
        return True
    files = _voice_files["male" if male else "female"]
    if not files:
        return False
    path = _pick(seed, files)
    if path.name not in _voices:
        from piper import PiperVoice

        _voices[path.name] = PiperVoice.load(str(path))
    with wave.open(wav_path, "wb") as wav:
        _voices[path.name].synthesize_wav(text, wav)
    return True


# ---------------------------------------------------------------------------
# Speech: a priority queue of lines, played as a live stereo stream so a voice comes from where the person
# stands (the game sends their direction and distance while they talk), with the game told when each line
# starts and ends so their lips and hands move. Quick reactions ("Whoa!", "Hm?") are pre-rendered per voice.
# ---------------------------------------------------------------------------

import itertools
import random

import numpy as np

_speech_queue: queue.PriorityQueue = queue.PriorityQueue()
_speech_seq = itertools.count()
_stop_flag = threading.Event()
_speaking_seed = ""
_listen: dict[str, tuple[float, float, float]] = {}  # seed -> (pan -1..1, volume 0..1, when)
_voice_age: dict[str, str] = {}  # seed -> "y" / "m" / "o", from the ped model the game reports
_hushed: dict[str, float] = {}   # seeds whose queued lines are dropped (conversation interrupted)

PRIO_REACT, PRIO_TALK, PRIO_CROWD = 0, 1, 2


def note_age(seed: str, age) -> None:
    if seed and age in ("y", "m", "o"):
        _voice_age[seed] = age


def say(text: str, seed: str, male: bool, tone: str = "calm", loudness: float = 1.0, prio: int = PRIO_TALK,
        stale_after: float | None = 8.0, clip: tuple | None = None, after=None) -> None:
    """Queue a line. clip = pre-rendered (samples, rate); after = callback when it has been played."""
    _speech_queue.put((prio, next(_speech_seq), {
        "text": text, "seed": seed, "male": male, "tone": tone, "loudness": loudness, "queued": time.time(),
        "stale": stale_after, "clip": clip, "after": after}))


def hush(seeds) -> None:
    """Stop these people mid-sentence and drop their queued lines."""
    now = time.time()
    for s in seeds:
        _hushed[s] = now
    if _speaking_seed in _hushed:
        _stop_flag.set()


def stop_speaking():
    """Cut off whoever is talking (you're about to speak) and drop queued lines."""
    while True:
        try:
            _, _, item = _speech_queue.get_nowait()
            if item.get("after"):
                item["after"]()
        except queue.Empty:
            break
    _stop_flag.set()


# Age: which voices fit, and a small pitch/tempo shift on top (r < 1 = deeper and slower)
_AGE_VOICES = {
    ("o", True): ["am_onyx", "am_michael", "bm_george", "bm_lewis", "am_adam"],
    ("y", True): ["am_puck", "am_echo", "am_liam", "am_eric", "bm_daniel"],
    ("o", False): ["af_sarah", "bf_emma", "af_heart", "af_nicole"],
    ("y", False): ["af_bella", "af_nova", "af_jessica", "af_river", "bf_lily", "af_kore"],
}
_AGE_SHIFT = {"o": 0.93, "y": 1.03, "m": 1.0}
_AGE_TEMPO = {"o": 0.92, "y": 1.04, "m": 1.0}


def _voice_for(seed: str, male: bool) -> tuple[str, str]:
    """(kokoro voice, age). Friends and your girlfriend keep the voice they always had."""
    age = _voice_age.get(seed, "m")
    npc = _npcs.get(seed) or {}
    if npc.get("friend") or seed.startswith("girl_"):
        age = "m"
    pool = _AGE_VOICES.get((age, male)) or (KOKORO_MALE if male else KOKORO_FEMALE)
    return _pick(seed, pool), age


def _resample(samples: np.ndarray, r: float) -> np.ndarray:
    """Play r times faster: pitch and tempo both go up by r."""
    if abs(r - 1.0) < 1e-3 or samples.size < 2:
        return samples
    n = int(samples.size / r)
    return np.interp(np.arange(n) * r, np.arange(samples.size), samples).astype(np.float32)


def render(text: str, seed: str, male: bool, tone: str = "calm") -> tuple[np.ndarray, int] | None:
    """Text to mono float32 samples in this person's voice."""
    global _kokoro
    kokoro_model = HERE / "kokoro" / "kokoro-v1.0.int8.onnx"
    if CONFIG.get("tts", "kokoro") == "kokoro" and kokoro_model.exists():
        from kokoro_onnx import Kokoro

        if _kokoro is None:
            import onnxruntime as ort

            opts = ort.SessionOptions()  # few threads so the game keeps the CPU
            opts.intra_op_num_threads = int(CONFIG.get("cpu_threads", 2))
            opts.inter_op_num_threads = 1
            session = ort.InferenceSession(str(kokoro_model), sess_options=opts, providers=["CPUExecutionProvider"])
            _kokoro = Kokoro.from_session(session, str(HERE / "kokoro" / "voices-v1.0.bin"))
            log("loaded Kokoro voices")
        voice, age = _voice_for(seed, male)
        r = _AGE_SHIFT[age]
        # everyone talks at their own pace; quicker when excited, slower when old
        speed = 0.95 + (int(hashlib.md5((seed + "pace").encode()).hexdigest(), 16) % 15) / 100
        speed *= TONE_SPEED.get(tone, 1.0) * _AGE_TEMPO[age] / r
        lang = "en-gb" if voice.startswith("b") else "en-us"
        samples, rate = _kokoro.create(text, voice=voice, speed=max(0.5, min(2.0, speed)), lang=lang)
        return _resample(np.asarray(samples, dtype=np.float32).reshape(-1), r), rate
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        wav_path = tmp.name
    try:
        if not synthesize(text, seed, male, wav_path, tone):
            return None
        with wave.open(wav_path, "rb") as wav:
            rate, ch = wav.getframerate(), wav.getnchannels()
            data = np.frombuffer(wav.readframes(wav.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        return (data.reshape(-1, ch).mean(axis=1) if ch > 1 else data), rate
    finally:
        os.unlink(wav_path)


def _gains(seed: str, loudness: float) -> tuple[float, float]:
    """Left/right gain from the latest position the game sent (centered at `loudness` without one)."""
    pan, vol = 0.0, loudness
    got = _listen.get(seed)
    if got and time.time() - got[2] < 1.0:
        pan, vol = got[0], got[1]
    a = (max(-1.0, min(1.0, pan)) + 1.0) * np.pi / 4  # equal-power pan
    master = float(CONFIG.get("volume", 1.0))
    return float(np.cos(a)) * vol * master * 1.41, float(np.sin(a)) * vol * master * 1.41


def play_stream(samples: np.ndarray, rate: int, seed: str, loudness: float) -> None:
    """Stream to PipeWire in 40 ms chunks, re-reading the speaker's position for every chunk."""
    proc = subprocess.Popen(["pw-play", "--raw", "--format", "f32", "--rate", str(rate), "--channels", "2", "-"],
                            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    chunk = max(1, rate // 25)
    gl, gr = _gains(seed, loudness)
    try:
        for i in range(0, samples.size, chunk):
            if _stop_flag.is_set():
                break
            part = samples[i:i + chunk]
            tl, tr = _gains(seed, loudness)
            ramp = np.linspace(0.0, 1.0, part.size, dtype=np.float32)  # glide, no clicks
            left = part * (gl + (tl - gl) * ramp)
            right = part * (gr + (tr - gr) * ramp)
            gl, gr = tl, tr
            proc.stdin.write(np.stack([left, right], axis=1).astype(np.float32).tobytes())
        proc.stdin.close()
        if _stop_flag.is_set():
            proc.terminate()
        proc.wait(timeout=10)
    except (BrokenPipeError, subprocess.TimeoutExpired):
        proc.kill()


def speech_worker():
    global _speaking_seed
    while True:
        _, _, item = _speech_queue.get()
        seed = item["seed"]
        try:
            if seed in _hushed and _hushed[seed] >= item["queued"]:
                continue
            if item["stale"] is not None and time.time() - item["queued"] > item["stale"]:
                log("dropped a stale line:", item["text"][:40])
                continue
            clip = item["clip"] or render(item["text"], seed, item["male"], item["tone"])
            if not clip:
                continue
            samples, rate = clip
            _stop_flag.clear()
            radio.hold(True)
            _speaking_seed = seed
            push_result("S", seed, int(samples.size * 1000 / rate), item["tone"])  # lips and hands start moving
            play_stream(samples, rate, seed, item["loudness"])
            pos = _listen.get(seed)
            where = f"pan {pos[0]:+.2f} vol {pos[1]:.2f}" if pos and time.time() - pos[2] < 2 else "no position (centered)"
            log(f"  spoke [{'react' if item['clip'] else item['tone']}] {seed[:28]}: {item['text'][:50]} | {where}")
        except Exception as e:  # keep talking even if one line fails
            log("speech error:", e)
        finally:
            if _speaking_seed:
                push_result("S", _speaking_seed, 0, "")
                _speaking_seed = ""
            if item.get("after"):
                try:
                    item["after"]()
                except Exception as e:
                    log("speech callback error:", e)
            if _speech_queue.empty():
                radio.hold(False)  # the music always comes back


# Quick reactions, rendered once per voice and kept on disk
REACTIONS = {
    "startled": ["Whoa!", "Jesus!", "Hey!", "Whoa, whoa!", "Oh!"],
    "angry": ["Hey! Watch it!", "What the hell, man?", "Are you kidding me?", "Yo! Seriously?", "Dude!"],
    "scared": ["Oh my God!", "No, no, no!", "Please, don't!", "Oh God, oh God!", "Okay, okay!"],
    "hm": ["Hm?", "Yeah?", "Uh... hi?", "Can I help you?", "What's up?"],
    "filler": ["Hm.", "Uh...", "Mm.", "Huh.", "Okay..."],
    "look": ["What the...", "Huh?", "Oh, damn.", "Did you see that?", "Holy..."],
}
CLIP_DIR = HERE / "voice_cache"
CLIP_DIR.mkdir(exist_ok=True)
_clips: dict[str, tuple[np.ndarray, int]] = {}
_clip_lock = threading.Lock()
_prewarm_queue: queue.Queue = queue.Queue()


def _clip_key(seed: str, male: bool, phrase: str) -> str:
    voice, age = _voice_for(seed, male)
    return f"{voice}_{age}_{hashlib.md5(phrase.encode()).hexdigest()[:10]}"


def reaction_clip(seed: str, male: bool, phrase: str) -> tuple[np.ndarray, int] | None:
    key = _clip_key(seed, male, phrase)
    with _clip_lock:
        if key in _clips:
            return _clips[key]
    path = CLIP_DIR / f"{key}.npz"
    if path.exists():
        try:
            d = np.load(path)
            clip = (d["s"], int(d["r"]))
            with _clip_lock:
                _clips[key] = clip
            return clip
        except Exception:
            pass
    clip = render(phrase, seed, male, "excited" if phrase.endswith("!") else "calm")
    if clip:
        np.savez(path, s=clip[0], r=clip[1])
        with _clip_lock:
            _clips[key] = clip
    return clip


def react(seed: str, male: bool, kind: str) -> None:
    """Play a quick reaction right away (before the AI has decided what they really say)."""
    phrases = REACTIONS.get(kind)
    if not phrases or not seed:
        return
    phrase = random.choice(phrases)

    def go():
        clip = reaction_clip(seed, male, phrase)
        if clip:
            say(phrase, seed, male, "excited", prio=PRIO_REACT, stale_after=2.0, clip=clip)
    threading.Thread(target=go, daemon=True).start()


def prewarm(seed: str, male: bool) -> None:
    """Render this voice's reactions in the background so they're instant when needed."""
    _prewarm_queue.put((seed, male))


def prewarm_worker():
    done: set[str] = set()
    while True:
        seed, male = _prewarm_queue.get()
        voice_age = "_".join(_clip_key(seed, male, "x").split("_")[:3])
        if voice_age in done:
            continue
        done.add(voice_age)
        for kind in ("startled", "angry", "scared", "hm", "filler", "look"):
            for phrase in REACTIONS[kind][:2]:
                try:
                    reaction_clip(seed, male, phrase)
                except Exception as e:
                    log("prewarm error:", e)
                    break
            time.sleep(0.2)  # gentle on the CPU while the game runs


# ---------------------------------------------------------------------------
# Leonida Radio: your own music in the car (companion/music), paused while someone talks
# ---------------------------------------------------------------------------

import random
import signal

MUSIC_DIR = HERE / "music"
MUSIC_DIR.mkdir(exist_ok=True)
AUDIO_EXT = {".mp3", ".m4a", ".opus", ".ogg", ".wav", ".flac", ".webm", ".aac"}


class Radio:
    def __init__(self):
        self.lock = threading.Lock()
        self.proc: subprocess.Popen | None = None
        self.playlist: list[Path] = []
        self.idx = -1
        self.on = False          # the game wants music (you're in a car)
        self.held = False        # paused because someone is talking
        self.volume = int(CONFIG.get("music_volume", 75))
        threading.Thread(target=self._watch, daemon=True).start()

    def _scan(self):
        files = sorted(p for p in MUSIC_DIR.rglob("*") if p.suffix.lower() in AUDIO_EXT)
        if {p.name for p in files} != {p.name for p in self.playlist}:
            random.shuffle(files)
            self.playlist, self.idx = files, -1

    def _signal(self, sig):
        if self.proc and self.proc.poll() is None:
            try:
                os.kill(self.proc.pid, sig)
            except ProcessLookupError:
                pass

    def _apply_volume(self):
        """Set the playing song's volume live through PipeWire (ffplay's own volume is fixed at start)."""
        if not self.proc or self.proc.poll() is not None:
            return
        try:
            out = subprocess.run(["pactl", "-f", "json", "list", "sink-inputs"], capture_output=True, text=True, timeout=3).stdout
            for si in json.loads(out or "[]"):
                if str(si.get("properties", {}).get("application.process.id")) == str(self.proc.pid):
                    subprocess.run(["pactl", "set-sink-input-volume", str(si["index"]), f"{self.volume}%"], timeout=3)
        except Exception as e:
            log("radio volume:", e)

    def change_volume(self, delta: int):
        self.volume = max(5, min(100, self.volume + delta))
        CONFIG["music_volume"] = self.volume
        (HERE / "config.json").write_text(json.dumps(CONFIG, indent=2))
        self._apply_volume()
        push_result("V", self.volume)

    def _kill(self):
        if self.proc and self.proc.poll() is None:
            self.proc.kill()  # ffplay can ignore a polite terminate; never leave two songs playing
            self.proc.wait(timeout=2)

    def _start(self, step: int):
        self._kill()
        self._scan()
        if not self.playlist:
            push_result("E", "Leonida Radio: no songs yet. Add some with companion/add_song.sh or put MP3s in companion/music")
            self.on = False
            return
        self.idx = (self.idx + step) % len(self.playlist)
        song = self.playlist[self.idx]
        self.proc = subprocess.Popen(["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", "-volume", "100", str(song)],
                                     stdin=subprocess.DEVNULL)
        threading.Timer(0.6, self._apply_volume).start()  # once the stream exists
        title = song.stem.split(" ｜ ")[0].split(" | ")[0]  # "Artist - Title", without the uploader's genre tags
        push_result("M", title)
        log("radio:", title)

    def command(self, cmd: str):
        with self.lock:
            if cmd == "play":
                self.on = True
                if self.proc and self.proc.poll() is None:
                    if not self.held:
                        self._signal(signal.SIGCONT)
                else:
                    self._start(1)
            elif cmd == "pause":
                self.on = False
                self._signal(signal.SIGSTOP)
            elif cmd in ("next", "prev"):
                self.on = True
                self._start(1 if cmd == "next" else -1)
            elif cmd in ("vol_up", "vol_down"):
                self.change_volume(10 if cmd == "vol_up" else -10)
            elif cmd == "stop":
                self.on = False
                self._kill()

    def play_path(self, path: Path):
        """Play a specific file right now (a song you just searched for)."""
        with self.lock:
            self._scan()
            if path not in self.playlist:
                self.playlist.append(path)
            self.idx = self.playlist.index(path) - 1
            self.on = True
            self._start(1)

    def hold(self, talking: bool):
        """Pause the music while someone speaks, then pick it back up."""
        with self.lock:
            self.held = talking
            if talking:
                self._signal(signal.SIGSTOP)
            elif self.on:
                self._signal(signal.SIGCONT)

    def _watch(self):
        while True:
            time.sleep(0.5)
            with self.lock:
                if self.on and not self.held and self.proc and self.proc.poll() is not None:
                    self._start(1)  # song ended: next one


radio = Radio()

# --- song search (yt-dlp): M in the car, type a song, pick 1-6 ---
YTDLP = str(HERE / ".venv" / "bin" / "yt-dlp")
_search_results: list[dict] = []


def radio_note(text: str):
    push_result("X", text)


def search_songs(query: str):
    global _search_results
    radio_note(f'Searching for "{query}"...')
    try:
        proc = subprocess.run([YTDLP, "--flat-playlist", "-J", "--no-warnings", f"ytsearch8:{query}"],
                              capture_output=True, text=True, timeout=30)
        entries = json.loads(proc.stdout or "{}").get("entries", [])
    except Exception as e:
        log("search error:", e)
        radio_note("Search failed. Check your internet connection.")
        return
    results = []
    for e in entries:
        dur = e.get("duration") or 0
        if not e.get("id") or (dur and dur > 600):  # skip hour-long mixes
            continue
        results.append({"id": e["id"], "title": str(e.get("title", "?")), "duration": int(dur),
                        "channel": str(e.get("channel") or e.get("uploader") or "")})
        if len(results) == 6:
            break
    _search_results = results
    if not results:
        radio_note("No songs found.")
        return
    for i, r in enumerate(results):
        # SR  index  title  m:ss  channel
        push_result("SR", i, r["title"], f'{r["duration"] // 60}:{r["duration"] % 60:02d}' if r["duration"] else "", r["channel"])
    push_result("SE", len(results))


def download_song(index: int):
    if not 0 <= index < len(_search_results):
        return
    r = _search_results[index]
    title = r["title"]
    # already downloaded? (yt-dlp swaps characters like | / : ? for look-alikes in file names)
    def norm(t: str) -> str:
        return t.translate(str.maketrans({"｜": "|", "⧸": "/", "：": ":", "？": "?", "＂": '"', "＊": "*", "＜": "<", "＞": ">"})).strip().lower()
    for p in MUSIC_DIR.rglob("*"):
        if p.suffix.lower() in AUDIO_EXT and norm(p.stem) == norm(title):
            radio.play_path(p)
            return
    radio_note(f"Downloading: {title[:50]}...")
    try:
        proc = subprocess.run([YTDLP, "-x", "--audio-format", "mp3", "--audio-quality", "0", "--embed-metadata",
                               "--no-playlist", "--no-warnings", "--no-overwrites", "-o", str(MUSIC_DIR / "%(title)s.%(ext)s"),
                               "--print", "after_move:filepath", f"https://www.youtube.com/watch?v={r['id']}"],
                              capture_output=True, text=True, timeout=180)
        path = Path(proc.stdout.strip().splitlines()[-1]) if proc.stdout.strip() else None
    except Exception as e:
        log("download error:", e)
        path = None
    if not path or not path.exists():
        radio_note("Download failed. Try another result.")
        return
    log("downloaded:", path.name)
    radio.play_path(path)



# ---------------------------------------------------------------------------
# Microphone: push-to-talk recording and Whisper transcription
# ---------------------------------------------------------------------------

_recorder: subprocess.Popen | None = None
_record_path = str(Path(tempfile.gettempdir()) / "leonida_ptt.wav")
_whisper = None
_mic_lock = threading.Lock()


def ptt_start():
    global _recorder
    with _mic_lock:
        if _recorder:
            return
        stop_speaking()  # otherwise the mic hears her voice from the speakers
        cmd = ["pw-record", "--rate", "16000", "--channels", "1", "--format", "s16"]
        if CONFIG.get("mic_device"):
            cmd += ["--target", CONFIG["mic_device"]]
        _recorder = subprocess.Popen(cmd + [_record_path])
        log("recording...")


def transcribe(context: dict | None = None) -> str:
    global _whisper
    if _whisper is None:
        from faster_whisper import WhisperModel

        _whisper = WhisperModel(CONFIG.get("whisper_model", "small.en"), device="cpu", compute_type="int8",
                                cpu_threads=int(CONFIG.get("cpu_threads", 2)))
    # read the wav ourselves: faster-whisper's own decoder (PyAV) breaks on some av versions
    import numpy as np

    with wave.open(_record_path, "rb") as wav:
        frames = wav.readframes(wav.getnframes())
    audio = np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0
    if audio.size < 1600:  # under 0.1s
        return ""
    peak = float(np.abs(audio).max())
    log(f"recorded {audio.size / 16000:.1f}s, peak level {peak:.3f}")
    if peak < 0.01:
        raise RuntimeError("your microphone is silent - check the input device or mute")
    # The prompt primes Whisper with who you're talking to and the words you're likely to use, which fixes
    # most misheard names and slang. No voice-activity filter: it throws away short phrases.
    name = (context or {}).get("name", "")
    hint = (f"Talking to {name}. " if name and name != "Stranger" else "") + CONFIG.get(
        "whisper_hint", "Hey babe, get in the car. Follow me. Wait here. Let's go to Vinewood. You hungry? "
                        "Tacos, drinks, Los Santos, Vespucci Beach, Del Perro, Franklin, Michael, Trevor.")
    segments, _ = _whisper.transcribe(audio, language="en", vad_filter=False, condition_on_previous_text=False,
                                      beam_size=5, initial_prompt=hint, temperature=0.0)
    return " ".join(s.text.strip() for s in segments).strip()


def ptt_stop(context: dict):
    global _recorder
    with _mic_lock:
        rec, _recorder = _recorder, None
    if not rec:
        return
    time.sleep(0.25)  # catch the tail of the last word
    rec.terminate()
    rec.wait(timeout=3)
    try:
        said = transcribe(context)
    except Exception as e:
        log("transcription error:", e)
        push_result("E", "Couldn't hear you: " + str(e))
        return
    log("you said:", said or "(nothing)")
    if not said:
        push_result("E", "Didn't catch that - hold N and speak")
        return
    if not context.get("who"):
        return  # nobody was close enough to hear
    push_result("T", said)
    # a little "hm." while the AI thinks, like a real person taking a second
    seed = str(context.get("voice_seed", ""))
    note_age(seed, context.get("age"))
    if seed and not context.get("on_phone") and random.random() < 0.6:
        react(seed, bool(context.get("male")), "filler")
    context["action"] = "player_spoke"
    context["player_said"] = said
    _event_queue.put(context)


# ---------------------------------------------------------------------------
# Event processing and results for the game
# ---------------------------------------------------------------------------

_event_queue: queue.Queue = queue.Queue()  # you're talking to someone: answered first
_bg_queue: queue.Queue = queue.Queue()     # crowd, overheard conversations, VibeLine
_results: list[str] = []
_results_lock = threading.Lock()


def clean(s) -> str:
    return str(s).replace("\t", " ").replace("\r", " ").replace("\n", " ")


def push_result(kind: str, *fields):
    with _results_lock:
        _results.append("\t".join([kind] + [clean(f) for f in fields]))


def background_worker():
    """Crowd rounds, overheard conversations and VibeLine: never in the way of someone talking to you."""
    while True:
        event = _bg_queue.get()
        started = time.time()
        kind = event.get("kind")
        if kind in ("profile", "feed"):
            try:
                (make_profile if kind == "profile" else make_feed)(event)
            except Exception as e:
                log(f"{kind} error:", repr(e))
                push_result("E", "VibeLine is down right now")
            log(f"{kind} {time.time() - started:.1f}s")
        elif kind == "chat":
            try:
                overheard_chat(event)
            except Exception as e:
                log("chat error:", repr(e))
                push_result("CE", event.get("a", {}).get("pid", ""), event.get("b", {}).get("pid", ""))
        elif kind == "crowd":
            try:
                people = ask_crowd(event)
            except Exception as e:
                log("crowd error:", repr(e))
                continue
            log(f"crowd ({len(people)}) {time.time() - started:.1f}s ->", [(p["name"], p["activity"], p["line"]) for p in people])
            for p in people:
                # C  pid  name  activity  male  line  who
                push_result("C", p["pid"], p["name"], p["activity"], int(p["male"]), p["line"], p["who"])
                if p["line"]:
                    # the game sends where they stand while they talk; this is only the fallback volume
                    loudness = max(0.3, min(1.0, 1.15 - p["dist"] / 18.0))
                    say(p["line"], p["pid"], p["male"], p["tone"], loudness, prio=PRIO_CROWD)


def event_worker():
    """Moments that involve you directly (you talk to someone, a date, your girlfriend): answered first."""
    while True:
        event = _event_queue.get()
        started = time.time()
        note_age(str(event.get("voice_seed", "")), event.get("age"))
        try:
            result = ask_claude(event)
        except AIError as e:
            push_result("E", "AI: " + str(e))
            continue
        except Exception as e:
            log("event error:", repr(e))
            push_result("E", "AI error: " + str(e)[:80])
            continue
        log(f"{event.get('name')} [{event.get('action')}] {time.time() - started:.1f}s -> do={result['do']} "
            f"delta={result['interest_delta']} | {result['player_line']} | {result['reply']}")
        # R  id  who  delta  accepts  leaves  player_line  reply
        push_result("R", event.get("id", 0), event.get("who", ""), result["interest_delta"],
                    int(result["accepts"]), int(result["leaves"]), result["player_line"], result["reply"], result["do"])
        if result["reply"] and not event.get("silent"):
            say(result["reply"], str(event.get("voice_seed") or event.get("name", "")), bool(event.get("male")),
                result.get("tone", "calm"), 1.0, prio=PRIO_TALK)


# ---------------------------------------------------------------------------
# The phone's real browser (browser.py): a Chromium window placed over the in-game phone screen
# ---------------------------------------------------------------------------

class BrowserProc:
    def __init__(self):
        self.proc: subprocess.Popen | None = None
        self.lock = threading.Lock()

    def _start(self) -> bool:
        if self.proc and self.proc.poll() is None:
            return True
        env = dict(os.environ)
        env.setdefault("DISPLAY", ":0")
        try:
            errlog = open(HERE / "browser.log", "a")  # Chromium / Qt messages, for tracking down problems
            self.proc = subprocess.Popen([str(HERE / ".venv" / "bin" / "python"), "-u", str(HERE / "browser.py")],
                                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=errlog,
                                         text=True, env=env, cwd=str(HERE))
        except Exception as e:
            log("browser failed to start:", e)
            return False
        threading.Thread(target=self._events, args=(self.proc,), daemon=True).start()
        return True

    def _events(self, proc):
        for raw in proc.stdout:
            try:
                ev = json.loads(raw)
            except json.JSONDecodeError:
                continue
            kind = ev.get("ev")
            if kind == "closed":
                push_result("BC")
            elif kind == "phone_closed":
                push_result("PC")
            elif kind == "share":
                log(f"shared {ev.get('kind')} with {ev.get('to')}: {str(ev.get('title'))[:50]}")
                push_result("BS", ev.get("to", ""), ev.get("kind", "link"), str(ev.get("url", ""))[:500],
                            str(ev.get("title", ""))[:160], str(ev.get("alt", ""))[:160])
        push_result("BC")  # it quit

    def send(self, cmd: dict) -> bool:
        with self.lock:
            if cmd.get("cmd") == "show" and not self._start():
                return False
            if not self.proc or self.proc.poll() is not None:
                return False
            try:
                self.proc.stdin.write(json.dumps(cmd) + "\n")
                self.proc.stdin.flush()
                return True
            except (BrokenPipeError, OSError):
                return False


browser = BrowserProc()


def gta_window() -> tuple[str, int, int, int, int] | None:
    """The game's X11 window: (id, x, y, width, height) on the desktop."""
    try:
        out = subprocess.run(["xwininfo", "-name", "Grand Theft Auto V"], capture_output=True, text=True, timeout=3,
                             env={**os.environ, "DISPLAY": os.environ.get("DISPLAY", ":0")}).stdout
    except Exception:
        return None
    vals = {}
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("xwininfo: Window id:"):
            vals["id"] = line.split()[3]
        for key, name in (("Absolute upper-left X:", "x"), ("Absolute upper-left Y:", "y"), ("Width:", "w"), ("Height:", "h")):
            if line.startswith(key):
                vals[name] = int(line.split(":")[1])
    if {"id", "x", "y", "w", "h"} <= vals.keys():
        return vals["id"], vals["x"], vals["y"], vals["w"], vals["h"]
    return None


GTA_SETTINGS = Path.home() / "Games/rockstar-games-launcher/drive_c/users/steamuser/Documents/Rockstar Games/GTAV Enhanced/settings.xml"


def gta_display_problem() -> str:
    """The browser window can only sit over the game in Windowed Borderless mode, with the game not pausing."""
    try:
        text = GTA_SETTINGS.read_text(errors="replace")
    except OSError:
        return ""
    import re as _re
    win = _re.search(r'<Windowed value="(\d)"', text)
    pause = _re.search(r'<PauseOnFocusLoss value="(\d)"', text)
    if win and win.group(1) == "0":
        return "Set GTA to Windowed Borderless first (Settings > Graphics > Screen Type)"
    if pause and pause.group(1) == "1":
        return "Turn off Pause Game On Focus Loss first (GTA Settings)"
    return ""


# ---------------------------------------------------------------------------
# The iFruit phone (phone/index.html): served here, shown by browser.py over the game
# ---------------------------------------------------------------------------

PHONE_DIR = HERE / "phone"
_phone_state: dict = {}
_ledger: list[dict] = []
_last_cash: int | None = None


def phone_state_update(state: dict) -> None:
    """The game sends its state about once a second while the phone is out."""
    global _phone_state, _last_cash
    cash = state.get("cash")
    if isinstance(cash, int):
        if _last_cash is not None and cash != _last_cash:
            _ledger.insert(0, {"d": cash - _last_cash, "when": state.get("time", "")})
            del _ledger[40:]
        _last_cash = cash
    state["ledger"] = _ledger
    _phone_state = state


def music_state() -> dict:
    r = radio
    now = ""
    if r.on and 0 <= r.idx < len(r.playlist):
        now = r.playlist[r.idx].stem
    return {"now": now, "playing": bool(r.on and not r.held), "volume": r.volume,
            "library": [p.stem for p in sorted(MUSIC_DIR.rglob("*")) if p.suffix.lower() in AUDIO_EXT][:200],
            "results": [{"title": x["title"], "channel": x["channel"]} for x in _search_results]}


def phone_action(body: dict) -> None:
    a = str(body.get("a", ""))
    if a == "music":
        cmd = str(body.get("cmd", ""))
        if cmd == "search":
            threading.Thread(target=search_songs, args=(str(body.get("q", ""))[:100],), daemon=True).start()
        elif cmd == "get":
            threading.Thread(target=download_song, args=(int(body.get("i", -1)),), daemon=True).start()
        elif cmd == "playfile":
            name = str(body.get("name", ""))
            for p in MUSIC_DIR.rglob("*"):
                if p.stem == name and p.suffix.lower() in AUDIO_EXT:
                    radio.play_path(p)
                    break
        else:
            radio.command(cmd)
        return
    if a == "web":
        op = str(body.get("op", ""))
        browser.send({"cmd": "web", "op": op, "url": str(body.get("url", ""))[:1000]})
        return
    if a == "close":
        browser.send({"cmd": "phone_hide"})
        push_result("PC")
        return
    # everything else happens in the game: PA  action  json
    push_result("PA", a, json.dumps({k: v for k, v in body.items() if k != "a"}, ensure_ascii=False))


def phone_request(body: dict) -> None:
    op = str(body.get("op", ""))
    if op == "close":
        browser.send({"cmd": "phone_hide"})
        return
    problem = gta_display_problem()
    win = gta_window()
    if problem or not win:
        push_result("PX", problem or "Can't find the game window")
        return
    wid, gx, gy, gw, gh = win
    h = gh * float(body.get("height", 0.86))
    w = h * 430 / 900
    cmd = {"cmd": "phone_show", "x": gx + gw - w - gh * 0.02, "y": gy + (gh - h) / 2, "h": h, "gta": wid,
           "url": f"http://127.0.0.1:{int(CONFIG.get('port', 8765))}/phone/ui/index.html"}
    if not browser.send(cmd):
        push_result("PX", "The phone couldn't start")
    else:
        log(f"iFruit phone open at {int(cmd['x'])},{int(cmd['y'])} height {int(h)}")


def browser_request(body: dict) -> None:
    op = str(body.get("op", ""))
    if op == "close":
        browser.send({"cmd": "hide"})
        return
    problem = gta_display_problem()
    if problem:
        push_result("BX", problem)
        return
    win = gta_window()
    if not win:
        push_result("BX", "Can't find the game window")
        return
    wid, gx, gy, gw, gh = win
    r = body.get("rect") or [0.8, 0.3, 0.97, 0.95]  # fractions of the game screen
    x0, y0, x1, y1 = (float(v) for v in r)
    cmd = {"cmd": "show", "x": gx + x0 * gw, "y": gy + y0 * gh, "w": (x1 - x0) * gw, "h": (y1 - y0) * gh,
           "radius": float(body.get("radius", 0.02)) * gh, "url": body.get("url", ""), "friends": body.get("friends", []), "gta": wid}
    if not browser.send(cmd):
        push_result("BX", "The browser couldn't start")
    else:
        log(f"browser open over the phone at {int(cmd['x'])},{int(cmd['y'])} {int(cmd['w'])}x{int(cmd['h'])}")


def web_request(body: dict) -> None:
    """WS idx title url snippet (results) / WR title / WP paragraph / WE done / WX error"""
    op = str(body.get("op", ""))
    try:
        if op in ("search", "news"):
            q = str(body.get("q", ""))[:200]
            results = web.search(q) if op == "search" else web.news()
            log(f"web {op}: {q[:40]!r} -> {len(results)} results")
            for i, (title, url, snip) in enumerate(results):
                push_result("WS", i, title[:160], url[:400], snip[:300])
            if not results:
                push_result("WX", "No results.")
        elif op == "open":
            url = str(body.get("url", ""))[:600]
            title, paras = web.read(url)
            log(f"web open: {url[:60]} -> {len(paras)} paragraphs")
            push_result("WR", title[:160])
            for para in paras:
                push_result("WP", para[:1200])
            if not paras:
                push_result("WP", "This page has no readable text (it may need JavaScript or block readers).")
        push_result("WE")
    except Exception as e:
        log("web error:", repr(e)[:120])
        push_result("WX", "Couldn't load that: " + str(e)[:80])
        push_result("WE")


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"  # keep-alive: the game polls several times a second

    def log_message(self, *args):  # quiet
        pass

    def handle(self):
        try:
            super().handle()
        except (ConnectionResetError, BrokenPipeError):
            pass  # the game closed its connection; nothing to do

    def _send(self, body: str, code: int = 200):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _body(self) -> dict:
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length) if length else b"{}"
        return json.loads(raw.decode("utf-8", errors="replace") or "{}")

    def _send_bytes(self, data: bytes, ctype: str, code: int = 200):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path.startswith("/phone/ui/"):
            import mimetypes
            rel = path[len("/phone/ui/"):]
            f = (PHONE_DIR / rel).resolve()
            if PHONE_DIR.resolve() not in f.parents or not f.is_file():  # nothing outside the phone folder
                self._send("not found", 404)
                return
            self._send_bytes(f.read_bytes(), (mimetypes.guess_type(str(f))[0] or "application/octet-stream"))
            return
        if path == "/phone/state":
            self._send_bytes(json.dumps(_phone_state, ensure_ascii=False).encode(), "application/json")
            return
        if path == "/music":
            self._send_bytes(json.dumps(music_state(), ensure_ascii=False).encode(), "application/json")
            return
        if path == "/phone/news":
            try:
                items = [{"title": t, "url": u, "desc": d, "img": web.news_image(u)} for t, u, d in web.news()]
            except Exception:
                items = []
            self._send_bytes(json.dumps(items, ensure_ascii=False).encode(), "application/json")
            return
        if self.path == "/health":
            self._send("ok")
        elif self.path == "/poll":
            with _results_lock:
                lines, _results[:] = list(_results), []
            self._send("\n".join(lines))
        else:
            self._send("not found", 404)

    def do_POST(self):
        try:
            body = self._body()
        except Exception:
            self._send("bad json", 400)
            return
        if self.path == "/event":
            _event_queue.put(body)
            self._send("ok")
        elif self.path == "/radio":
            cmd = str(body.get("cmd", ""))
            if cmd == "search":
                threading.Thread(target=search_songs, args=(str(body.get("q", ""))[:100],), daemon=True).start()
            elif cmd == "get":
                threading.Thread(target=download_song, args=(int(body.get("i", -1)),), daemon=True).start()
            else:
                radio.command(cmd)
            self._send("ok")
        elif self.path in ("/profile", "/feed"):
            body["kind"] = self.path[1:]
            _bg_queue.put(body)
            self._send("ok")
        elif self.path == "/crowd":
            body["kind"] = "crowd"
            for p in body.get("people", []):
                note_age(p.get("pid", ""), p.get("age"))
                prewarm(p.get("pid", ""), bool(p.get("male")))
            # never let crowd rounds pile up behind a slow call
            if not any(e.get("kind") == "crowd" for e in list(_bg_queue.queue)):
                _bg_queue.put(body)
            self._send("ok")
        elif self.path == "/chat":
            body["kind"] = "chat"
            _bg_queue.put(body)
            self._send("ok")
        elif self.path == "/phone_state":
            phone_state_update(body)
            self._send("ok")
        elif self.path == "/phone_action":
            threading.Thread(target=phone_action, args=(body,), daemon=True).start()
            self._send("ok")
        elif self.path == "/phone":
            threading.Thread(target=phone_request, args=(body,), daemon=True).start()
            self._send("ok")
        elif self.path == "/browser":
            threading.Thread(target=browser_request, args=(body,), daemon=True).start()
            self._send("ok")
        elif self.path == "/web":
            # the phone's Safari / News apps: real internet, text only
            threading.Thread(target=web_request, args=(body,), daemon=True).start()
            self._send("ok")
        elif self.path == "/listen":
            # where each person who is talking stands: [[seed, pan, volume], ...]
            now = time.time()
            for entry in body.get("l", []):
                try:
                    _listen[str(entry[0])] = (float(entry[1]), float(entry[2]), now)
                except (IndexError, TypeError, ValueError):
                    pass
            self._send("ok")
        elif self.path == "/react":
            seed = str(body.get("seed", ""))
            note_age(seed, body.get("age"))
            react(seed, bool(body.get("male")), str(body.get("kind", "")))
            self._send("ok")
        elif self.path == "/hush":
            hush([str(x) for x in body.get("seeds", [])])
            self._send("ok")
        elif self.path == "/ai_config":
            # the game's AI Provider menu: pick provider / key / model / URL, or test the connection
            threading.Thread(target=ai_config, args=(body,), daemon=True).start()
            self._send("ok")
        elif self.path == "/ptt_start":
            ptt_start()
            self._send("ok")
        elif self.path == "/ptt_stop":
            threading.Thread(target=ptt_stop, args=(body,), daemon=True).start()
            self._send("ok")
        else:
            self._send("not found", 404)


def preload_whisper():
    global _whisper
    from faster_whisper import WhisperModel

    _whisper = WhisperModel(CONFIG.get("whisper_model", "small.en"), device="cpu", compute_type="int8",
                            cpu_threads=int(CONFIG.get("cpu_threads", 2)))
    log("speech-to-text ready:", CONFIG.get("whisper_model", "small.en"))


def main():
    load_friends()
    if CONFIG.get("claude_bin"):
        os.environ.setdefault("CLAUDE_BIN", CONFIG["claude_bin"])
    providers.load(CONFIG.get("provider", "claude_cli"), MODEL)
    threading.Thread(target=preload_whisper, daemon=True).start()
    threading.Thread(target=event_worker, daemon=True).start()
    threading.Thread(target=background_worker, daemon=True).start()
    threading.Thread(target=prewarm_worker, daemon=True).start()
    threading.Thread(target=speech_worker, daemon=True).start()
    port = int(CONFIG.get("port", 8765))
    tts = "Kokoro" if CONFIG.get("tts", "kokoro") == "kokoro" and (HERE / "kokoro").exists() else "Piper"
    ai = providers.current()
    log(f"Leonida Unleashed AI companion on 127.0.0.1:{port} | AI: {ai['label']} ({ai['model']}) | voices: {tts}")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
