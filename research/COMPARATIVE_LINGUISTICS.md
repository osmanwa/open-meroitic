# Comparison with other languages

## Question

Rilly places Meroitic in Northern East Sudanic, with Nubian, Nara, Taman and Nyima. If that is right, can the related languages supply meanings?

## Test

Fourteen Meroitic words of known meaning were compared with the same meanings in 11,540 word lists (ASJP), using classes of similar consonants. The meanings were then shuffled to see how much resemblance chance gives.

| Group | Average score (0 = chance) | Rank among language groups |
|---|---|---|
| Nubian | 0.62 | 134 of 471 |
| Taman | 0.40 | 178 |
| Nara | -0.07 | 266 |
| Nyimang | -0.44 | 343 |
| All four | 0.13 | p = 0.51 against random groups |

Beja, a neighbour rather than a proposed relative, scores -1.2 on 8 words. The Egyptian and Coptic lists hold only 3 of the words and could not be tested.

**Could the test have found a link?** With the same 14 meanings it detects 7 of 9 pairs of languages from different branches of this family. So a link as close as those would probably have shown. Meroitic could still be a more distant member, and 14 words is few.

**On reconstructed lists** the result differs: Proto-Nubian scores 2.7 (p = 0.007, 20 words). Those reconstructions were partly made with Meroitic in view, so this is not an independent check. Proto-Taman (p = 0.44) and Proto-Nyima (p = 0.89) show nothing.

## Can the relatives supply a meaning?

Each known word was treated as unknown and matched against 100 meanings in the four groups. The true meaning came first once in 14 (*wle* "dog"). Random sets of languages do as well (p = 0.76).

**So no meaning was taken from a look-alike word.** `data/proposed_cognates.csv` lists 46 published comparisons with the rank of the correct meaning. Only "dog", "brother" and "cow" fall in the closest 5% for their list, which is about what chance gives for 46 tries.

This does not refute Rilly, whose case also rests on grammar and regular sound correspondences that a word-list test cannot weigh.

Run: `python -m src.comparative.relatives` and `python -m src.comparative.power`
