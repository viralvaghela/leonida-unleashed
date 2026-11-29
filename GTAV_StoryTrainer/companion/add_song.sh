#!/usr/bin/env bash
# Adds songs to Leonida Radio (the in-car music player).
# Only download music you have the right to: your own uploads, or royalty-free / Creative Commons
# sources such as NoCopyrightSounds, the YouTube Audio Library, Free Music Archive or Jamendo.
# Usage: ./add_song.sh <url> [<url> ...]      (playlist links work too)
cd "$(dirname "$0")"
mkdir -p music
exec .venv/bin/yt-dlp -x --audio-format mp3 --audio-quality 0 --embed-metadata \
     -o "music/%(title)s.%(ext)s" "$@"
