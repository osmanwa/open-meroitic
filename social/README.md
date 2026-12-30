# Routine posts for X

The Open Meroitic account on X posts a few things every week without anyone reviewing them. This folder builds those posts from the data in the repository and schedules them through Buffer.

## What goes out unreviewed

A post is routine only if all four hold:

1. A template in `templates.py` filled from committed data. No free text.
2. The verb follows the evidence class. Class A "means". Class B and C "may mean". Class D and unknown are "not yet read".
3. It names or tags no person or institution. A candidate that does is skipped and left for a person to write.
4. It passes `tests/test_social.py`.

Everything else (the launch thread, replies, anything addressed to a specialist, results of a research round) is written by a person.

## The week

| Day | Post | Card |
|---|---|---|
| Monday | A word with a meaning (class A or B), most frequent first | yes |
| Wednesday | A text with a printed or checked reading and a known find site; sites take turns | yes |
| Thursday, even weeks | A closed route with the reason it was closed | no |
| Friday | An unread word, or an open task from the board, in alternate weeks | words only |
| 1st of the month | The score toward the goal | no |

Posts go out at 15:00 UTC (the score at 17:00). Nothing repeats within 26 weeks. If nothing fit to post is left for a slot, the slot stays empty.

## Run it

```
.venv/bin/python social/build_queue.py                      # dry run: prints the next 4 weeks, writes cards to social/out/
.venv/bin/python social/build_queue.py --start 2027-02-01 --weeks 8
```

A dry run sends nothing and makes no network call. Only the `social` workflow sends: every Sunday it runs the tests, schedules the coming week in Buffer and commits `history.json`.

## Off switch

While `social/PAUSED` exists, nothing is sent. Delete the file to switch posting on; add it back to stop. Posts already scheduled stay in Buffer until they are deleted there.

## Files

- `templates.py`: the wording, the length count, the link tags for Google Analytics.
- `cards.py`: the image cards. Most phones have no Meroitic font, so the script is sent as a picture, with alt text.
- `build_queue.py`: which post goes in which slot, the checks, the dry run, the send.
- `buffer.py`: the Buffer calls (find the channel, upload a card, schedule a post).
- `config.json`: the handle and the posting hour.
- `history.json`: what was scheduled. The no-repeat rule reads it.

## Setup, once

- A Buffer account with the X channel connected, and an API key with the scopes `posts:write`, `account:read`, `assets:read`, `assets:write`.
- The key as the repository secret `BUFFER_API_KEY`.
- The handle in `config.json` matching the channel.

Buffer's free plan holds 10 scheduled posts per channel. A week here is at most 5.
