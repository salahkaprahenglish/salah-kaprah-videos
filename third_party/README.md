Third-party skills vendored into .claude/skills (MIT):
- nikhilbhansali/youtube-data-skills: youtube-trending-scanner, youtube-topic-researcher, youtube-competitor-analyzer,
  youtube-title-tag-optimizer, youtube-comment-miner, youtube-own-channel-analyzer (key: env YT_API_KEY).
- Mohcen56/ytb-research-skills: outlier-pulse, hook-machine, breakout-detector + tools/yt.py
  (patched to also read env YT_API_KEY). Its transcript/watch commands need youtube.com access, which this
  cloud environment does not allow: use titles, descriptions, stats and comments (googleapis.com) instead.
Licenses: see LICENSE-* in this folder.
