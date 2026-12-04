# postlint

A linter for social media posts. Run it before you publish.

It checks one post against per-platform rules (TikTok, Instagram, X, YouTube) and flags things that hurt reach or get posts flagged: too many hashtags, links or phone numbers in a caption, a caption that starts with a hashtag, ALL-CAPS shouting, `!!!`, engagement-bait phrases, and length limits. Pure Python 3.10+, no dependencies.

## Run

```bash
git clone https://github.com/RGCAMER/postlint.git
cd postlint
python3 -m postlint examples/bad.txt -p tiktok
```

```text
[tiktok] FAIL
  error too-many-hashtags: 8 hashtags, limit is 5
  warn  duplicate-hashtag: repeated: #a
  warn  link-in-caption: links in captions can be flagged as spam; put it in the bio
  warn  phone-in-caption: phone number in caption; keep contact details in bio or a pinned comment
  warn  weak-hook: post starts with a hashtag; lead with the hook
  warn  shouting: three or more ALL-CAPS words
  warn  punctuation-spam: repeated !!! or ???
  error engagement-bait: engagement-trading phrases are against most platform rules
```

A clean post:

```bash
python3 -m postlint examples/good.txt -p tiktok     # [tiktok] PASS
```

Options: `-p PLATFORM` (repeat it; default is all), `--rules FILE`, `--json`, and `-` to read from stdin. Exit code is 1 if any platform has an error, 2 on bad input. That makes it usable as a pre-publish check in a script.

## Rules

Limits live in `postlint/data/rules.json`. They are **defaults**: platforms change limits often, so check them and edit the file, or pass your own with `--rules`. Each platform has:

| key | meaning |
| --- | --- |
| `max_caption` | hard character limit (error) |
| `max_hashtags` | hard hashtag limit (error) |
| `warn_hashtags_over` | soft limit (warning) |
| `allow_links` | if false, links and phone numbers in the caption raise a warning |
| `hook_chars` | characters shown before "more" |

Hashtags in any script work, including Arabic.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT
