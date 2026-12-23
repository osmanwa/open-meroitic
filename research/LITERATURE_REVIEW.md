# Literature review: computational study of Meroitic

Written 23 December 2026. Keys in square brackets refer to `research/references.csv`, which records how each reference was checked. Works known only through another author are marked "cited in" and are not in the CSV.

Page references to Rilly's 2003 lexicon are to the **printed** page. The OCR files in `vendor/ocr/` do not match those numbers one to one: up to file 057 the file number is the page plus 2, and from file 058 it is the page plus 1 (file 211 is p. 210).

## 1. Meroitic studies

### What is settled

**The script can be read.** Griffith worked out the sign values between 1909 and 1911 and published the Karanog and Shablul inscriptions in 1911 [griffith1911]. The script is an alphasyllabary of 23 signs plus a word divider. A plain consonant sign carries an inherent /a/, and a following vowel sign changes it [rilly2011; rilly2016]. Some values are still argued over. Rowan reads "initial a" as a glottal stop plus /a/ [rowan2015]. She also rejects the view, held by Hintze and Rilly, that *e* can mark the absence of a vowel [rowan2006, p. 190].

**The language is mostly not understood.** Rilly writes that "no more than a hundred words can be translated with some certainty" [rilly2016, p. 3]. No bilingual text of useful length exists. What is known came from the "philological method": reasoning from Egyptian loans, names and repeated formulas to the words around them [rilly2011, p. 14]. Because half of the published corpus is funerary, and epitaphs repeat one frame, knowledge is concentrated there.

**The nominal grammar is known in outline.** The determiner *-l*, plural *-leb*, genitive *-se*, locative *-te* and the copular clause are described by Hintze [hintze1979] and Rilly [rilly2003; rilly2016]. Rilly's thesis calls the grammar fairly precise for nouns but "embryonic in the verbal domain" [rilly2003v1, abstract].

**The size of the corpus.** The *Répertoire d'épigraphie méroïtique* has about 1,300 texts, with about 900 more unpublished in 2011 [rilly2011, p. 12]. Hallof's six-volume dictionary is advertised as covering 2,370 inscriptions, 23,900 words and 9,300 lexemes [hallof2022]. This repository's roughly 13,000 tokens are therefore a little over half of what one specialist has assembled. I have not seen the dictionary. It lists proposed translations, so it is the largest gap in any novelty check made from this repository.

### What is disputed

**Affiliation.** Three positions need to be kept apart.

1. *Northern East Sudanic (NES).* Trigger suggested East Sudanic in 1964 (cited in rilly2011, p. 15). Rilly built the case for a group made up of Meroitic, Nubian, Nara, Taman and Nyima from shared vocabulary, sound correspondences and morphology [rilly2010; rilly2016]. He regards the question as settled "by the present author" [rilly2020, p. 12]. Blench accepts the arguments for Meroitic as strong [blench2020], and Ferrandino and van Gerven Oei add a proposed cognate, *aleqese* with Old Nubian *alesin* [ferrandino2020].
2. *Afroasiatic.* Rowan argues that Meroitic verb roots avoid neighbouring consonants made at the same place of articulation, as Afroasiatic roots do, while Old Nubian does not [rowan2006]. She does not name a closest relative, and says she gives "observational results" rather than statistics because of the state of the evidence (p. 190). Lipiński reviewed Rilly's list of 43 words plus additions and offered Semitic, Egyptian or Cushitic comparisons for most of them [lipinski2011]. Yet he thought Rowan's own material "too slim to reach a firm conclusion" (p. 89).
3. *Promising but unproven.* Güldemann rejects East Sudanic as a whole by normal comparative standards. He calls the northern group including Meroitic "if not yet conclusive, the currently most promising larger hypothesis in the East Sudanic domain" [guldemann2022, p. 63].

NES is the leading view, but not a proven one, and it should not enter a model as a certainty. That two trained linguists can each find cognates for the same few dozen words in different families is the best argument for a formal chance test. I found no peer-reviewed one for Meroitic.

***yetmde*.** Rilly calls it "the most debated word in the Meroitic lexicon" [rilly2003, pp. 272-273, my translation]. Griffith had "kinsman". Hintze proposed a maternal-uncle relation (1974) and later widened it. Millet took it as a broad term of relationship. Macadam and Heyler thought of protection or vassalage, and Hofmann of clientship. Rilly has "nephew, niece", a junior in the maternal line. Lipiński keeps "niece", in a large sense, but derives it from Semitic "she-friend" [lipinski2011, p. 102].

***qo*.** Griffith's "the noble" was dropped by Rilly, who takes *qo* as a demonstrative and *-qo* as a predicative element [rilly2003, pp. 185-186]. Meeks had "living person" and Abdalla "soul" (both cited there). Rilly now adds a use as a third person pronoun [rilly2020, pp. 17-20].

**Verbs.** In 2016 Rilly described verb morphology as "still mostly unknown" and assumptions about it as "highly speculative" [rilly2016, p. 8]. His 2020 article is the fullest treatment I could read. It proposes:

- *(y)e-* as first person singular in royal narratives (pp. 40-47);
- *-x(e)*, plural *-bx(e)*, as an object pronoun that began as a verbal number marker (pp. 22-38), replacing his own earlier analyses and the older "verbal dative";
- *-te* and *-k(e)te* as second person endings in requests to the gods, singular and plural (pp. 52-56);
- *are* and *deb* as second person pronouns, resting on one text, REM 1293 (pp. 56-63).

He leaves *w-* unexplained (pp. 48-51) and says that some results are "still tentative" (p. 67). These are one author's proposals, and some depend on NES comparison. Using them to confirm NES would be circular.

**The addressee of the benedictions.** Hintze identified *-kete* as second person plural in 1979 but thought visitors to the tomb were addressed. Hofmann [hofmann1981, p. 194, as cited by Rilly] argued for the gods, which Rilly accepts [rilly2020, p. 13 and n. 6]. Earlier objections by Millet, Hofmann and Zibelius are listed in rilly2003, pp. 106-107.

### Other reference works and work since 2020

Rilly and de Voogt is the standard English handbook [rillydevoogt2012]. Török's handbook [torok1997] and the *Fontes Historiae Nubiorum* [fhn1998] cover history and the administrative titles. Since 2020, besides the works above, there are surveys by Rilly [rilly2019crai; rilly2021eaha; rilly2021ohan], his edition of the Naga Temple 200 inscriptions [rilly2021naga], and Ferrandino on Amanishakheto in the royal texts [ferrandino2024]. Miyagawa at Tsukuba has announced work on Meroitic with language models [miyagawa2026]. I found no published results from it.

## 2. Computational decipherment

### Restoration is not decipherment

Pythia, Ithaca and Aeneas predict missing letters, places and dates. Pythia had a 30.1% character error rate on Greek inscriptions, against 57.3% for human epigraphists [pythia2019]. Ithaca reached 62% accuracy alone, and historians using it rose from 25% to 72% [ithaca2022]. Aeneas is the 2025 successor work on contextualising ancient texts [aeneas2025]. The training languages were already understood, and the target is a known string.

A model can restore a damaged Meroitic formula correctly and know nothing about its meaning. Restoration accuracy should never be reported as evidence for a translation. It is still useful in its own right, because it can be scored on held-out signs.

### Decipherment

Knight and colleagues treated decipherment as finding the plaintext that best explains a ciphertext, given a model of the plaintext language [knight2006]. The Copiale cipher was solved partly this way, from about 75,000 characters [copiale2011]. Meroitic is the reverse problem: the sounds are known and the language is not. There is no plaintext model to supply.

The lost-language work needs a related language:

- Snyder, Barzilay and Knight mapped 29 of 30 Ugaritic letters and found the right Hebrew cognate for 60% of the words that had one [snyder2010]. They had 7,386 word types and a very close relative.
- Berg-Kirkpatrick and Klein obtained competitive results from word lists alone, by matching alphabets and lexicons together [bergkirkpatrick2011].
- Luo, Cao and Barzilay improved Ugaritic by 5.5 points and translated 67.3% of the cognates in Linear B [luo2019]. The Linear B test set was 919 pairs already known to be cognate.
- Tamburini later improved on these benchmarks with simulated annealing [tamburini2023].

Luo and colleagues then dropped the need for word breaks and a known relative [luo2021]. Their model identified relatives for Gothic and Ugaritic. For Iberian it "does not show strong evidence supporting Basque". This is the closest published design to the Meroitic affiliation question, and its informative result was a negative one. A survey of machine learning for ancient languages [sommerschield2023] and a review for the Aegean scripts [braovic2024] cover the wider field.

### Meroitic so far

Smith fitted Zipf curves to 25 texts and concluded that Meroitic has word frequencies like other languages [smith2007]. This is a weak test. He notes himself that such a plot is necessary but not sufficient, and that random typing can also give a power law. A second paper paired words by shared neighbours in three royal texts. It ranked *kdi* "woman" with *abr* "man", but the main weight was chosen because it gave that match, a circularity he acknowledges [smith2009].

Otten and Anastasopoulos released the first machine-readable corpus and aligned Meroitic with Late Egyptian word vectors [otten2025]. No model translated a word it had not been trained on, and at most 20% of the training words were aligned correctly. The same setup gave about 68% for French and English. Name swapping expanded 871 examples to 17,257 lines, so counts from the expanded file are not corpus frequencies.

Two public projects are not peer reviewed. Kovetsky reports that no reading survived checking [kovetsky2026]. In his blind tests, model readers were right in most trials when the true meaning was among the choices. When it was absent they still settled on a wrong one in 18 to 23% of trials (2 of 11, 3 of 13, 6 of 27). Against NES word lists he found no resemblance beyond the word series on which the family was argued in the first place (p = 0.49 on held-out words). Of 73 proposed grammar rules, 53 held on unseen texts, but 52 of these were already stated or partly stated in print.

Frąckiewicz (GitHub name KubaFracek) reports strong morphology scores and top ranks for NES, but the project's own cognate model failed its gate: its NES score was not significantly better than its Finnish control (q = 0.372) [frackiewicz2026]. Its embedding alignment also weakened when the corpus grew. I use it here only as a warning about running many experiments on one small corpus.

## 3. Low-resource methods

**Segmentation.** Morfessor induces a lexicon of word pieces from raw text and was designed for languages like Finnish [creutz2002; creutz2007]. Goldwater and colleagues showed that ignoring context makes a Bayesian segmenter merge common word sequences, and that a bigram model does better [goldwater2006; goldwater2009]. They used 33,399 words of child-directed speech, so the scale is comparable to Meroitic. The variety is not: a fixed formula looks like one long word to a unigram model. Known suffixes from Hintze and Rilly give a gold standard for scoring.

**Chance resemblance.** Ringe set out the problem of calculating chance similarity between languages [ringe1992], and his method drew published criticism [baxter1996]. Kessler's book developed significance tests for word lists [kessler2001]. Kassian, Zhivlov and Starostin compared two 50-item lists by consonant class, found 7 matches, and tested this by permutation (p = 1.9% or 0.5%, depending on the classes) [kassian2015]. The lesson for Meroitic is procedural: fix the word list, the meanings and the matching rule before looking, and permute meanings to get the null. With so few secure basic words, power will be low. Failure to reject chance would not be evidence against NES.

**Embeddings.** Unsupervised alignment assumes that two vector spaces have nearly the same shape. Søgaard and colleagues showed that it degrades for morphologically rich languages and different text domains [sogaard2018]. Vulić and colleagues traced much of the failure to small corpora and short training [vulic2020]. Their charts start around 10 million tokens, several hundred times more than Meroitic has. "Weak supervision" in this literature can mean 500 seed pairs [karan2020], about five times the known Meroitic vocabulary.

## 4. Which methods apply

| Method | Needs | Applicable to Meroitic (~13k noisy tokens, ~100 known words, no bilingual)? | Reason |
|---|---|---|---|
| Cipher-style decoding [knight2006] | Unknown sign values, model of the plaintext language | No | Signs are already read, and there is no plaintext model |
| Cognate decipherment, close relative [snyder2010; luo2019] | Thousands of word types, a close relative with a large lexicon | No, not for meanings | No close relative; NES is deep and poorly documented |
| Language closeness without word breaks [luo2021] | Texts, phonetic values, several candidate lexicons | Partly | Usable as a ranking test with unrelated controls; a null result is likely and informative |
| Permutation test on word lists [kassian2015; kessler2001] | 30 to 100 secure basic meanings per language | Yes, low power | Few secure basic words, some found with NES in mind |
| Unsupervised cross-lingual embeddings [sogaard2018] | Millions of tokens, similar domains | No | Failed directly [otten2025] |
| Monolingual distributional classes [smith2009] | Repeated contexts | Yes, for word class | Gives the kind of word (title, place, kin term), rarely the meaning |
| Morfessor or Bayesian segmentation [creutz2007; goldwater2009] | Raw word list or text | Yes | Known affixes allow scoring; formulas must be de-duplicated |
| Restoration model [pythia2019; ithaca2022] | Large corpus of similar texts | Limited | Formulas only; n-gram baselines may do as well; says nothing about meaning |
| Formula alignment and slot analysis | Parallel monolingual texts | Yes, best fit | Hundreds of epitaphs share one frame, with sex, title and place as covariates |
| Language models proposing glosses | Any text, with blind controls | Only as a source of hypotheses | They choose a wrong meaning when the right one is absent, and may have read the literature |

## 5. Known proposals to check novelty against

A word being "unknown" in a glossary does not mean that nobody has proposed a meaning. The table gives the earlier proposals I could read directly. Unless stated, pages are in rilly2003, which cites the original authors. "R20" is rilly2020.

| Item | Existing proposals | Where |
|---|---|---|
| Benediction A, *he* | "drink" (Griffith, Millet); "pour" (Zyhlarz); "bring" (Török). Rilly glosses *pso-he-* "drink" | p. 91; R20 pp. 22, 52 |
| Benediction B, *xr*, *xe* | "eat" or "procure" (Griffith); "feed" (Rilly); noun *\*xre* "food, meal" | pp. 84, 87; R20 pp. 22, 52 |
| Benedictions C, C', D, E, *hol* | "grant" or "procure" (Griffith); "present" (Rilly) | p. 92; R20 pp. 22, 37 |
| *tx*, variants *the*, *tk*, *tke* | "grant, give (?)"; "present" | pp. 235-236; R20 p. 22 |
| *ps-*, *pso-*, *psi-*, *bs-* | Optative with vowel harmony (Hintze 1979, pp. 69-72, 76); sound-conditioned rather than grammatical variation (Trigger 1970, p. 51); causative, compared with Old Nubian *pes-*, "requires further study" (Rilly) | pp. 177-178; R20 pp. 45-46 |
| *p-* | Possible optative auxiliary (Rilly); probably causative (Lipiński) | rilly2016 p. 8; lipinski2011 p. 99 |
| *-kete* | Second person plural (Hintze 1979); objections from Millet, Hofmann, Zibelius; optative plural addressed to gods (Rilly) | pp. 106-107; R20 pp. 13, 52-56 |
| *-kese*, *-ketese* | *-kete* + *-se*; northern assimilated and southern unassimilated forms. *-se* is an optional emphatic (Hintze 1979, p. 75) | pp. 106-107, 202; R20 p. 55 |
| *mlomrse* | "notable" (Priese); "citizen, free man" or "inhabitant" (Hofmann); general honorific (Hintze 1999); "of good repute" (Haycock); "good in favour" (Millet); "blessed in" (Trigger) | pp. 133-134, 140-141 |
| *womnise* | "priest of Amun (?)"; rejected by Hofmann (1981e, pp. 15-17); nilometer official (Zyhlarz). Compare *womnith* "first priest of Amun" | pp. 258-259 |
| *qorene* | "agent" or "scribe" (Griffith); "royal scribe (?)" (Heyler, Leclant); "belonging to the king" (Priese); Demotic *qrny*. Philae graffito 410 separates it from "royal scribes" | pp. 191-192; R20 p. 21 |
| *ssimete* | Cavalry officer, from Egyptian (Hofmann; Rilly doubts it strongly); "steward or the like" (Millet); economic office (Török); Demotic *ssmst*, *ssmt* | p. 220; R20 n. 26, p. 77 |
| *xrpxe* | "command", verb or noun (Priese 1971; Hofmann); Egyptian *ḥrp*. *xrpxne*: "governor" (Griffith), "mayor" (Török) | pp. 87-88 |
| *pelmos* | "general, strategos", from Egyptian *pꜣ mr-mšꜥ*; with *atolise* "of the water", *adblise* "of the land". Settled | pp. 167-168 |
| *sleqene* (*sleqel*) | Title in both temple and civil service; governor of the province between the Third and Second Cataracts (Török) | pp. 210-211 |
| *beloloke*, *beliloke* ("belileke") | Important priestly title in the cult of Amanap; "keeper of the belé" (Haycock); more honorific than priestly (Török) | pp. 57-58 |
| *apote* | "envoy", from Egyptian *wpwty*. Settled, though "tribal chief" is wondered about for REM 1003 | p. 31; R20 n. 70, p. 83 |

**Added after the adversarial review.** Schenkel already explained *-hte* as *-ke-te* with its *k* assimilated, using the mismatch between the water and bread verbs of one text and the loss after final *h* and *x* [schenkel1973]. I checked this in the scan of the article.

Three consequences follow. First, most of these items have several competing proposals, so the useful question is which proposal the evidence favours, not what the word means. Second, *-kete*/*-kese* and the split into northern and southern forms are already described, so finding them again validates a method but is not a discovery. Third, a claim of novelty made from this repository can only be "not found in the sources we hold", because Hintze 1979, Hofmann 1981, Rilly 2007 and 2010, and Hallof 2022 have not been read.

## 6. Points for the study design

- Collapse duplicate and near-duplicate texts, and split training from test data by formula family and site, not by line.
- Include trials in which the true answer is missing, and report how often a wrong one is chosen.
- Keep NES comparison out of any step whose output is later used to support NES. Run unrelated languages through the same pipeline.
- Record hypotheses, scores and stopping rules before testing, and correct for the number of tests.
- Report restoration, segmentation, word class and meaning as separate results.

## 7. Not verified

These are wanted but were not opened, and their details were not confirmed at source. They are not in the CSV and should not be cited until checked.

- Trigger 1964, "Meroitic and Eastern Sudanic: a linguistic relationship?"
- Rowan's SOAS doctoral thesis on Meroitic phonology (dated 2006 by Lipiński, later elsewhere)
- Rilly 2022, "Meroitic Writing", UCLA Encyclopedia of Egyptology (the eScholarship page would not load)
- Rilly 2017, "Upon Hintze's Shoulders"
- Millet 1968 thesis, and Millet 1973 and 2003 on the Kharamadoye inscription
- Hintze 1955, 1974, 1989 and 1999; Priese 1971; Schenkel 1972; Meeks 1973; Abdalla 1999
- Heyler and Leclant's articles in *Meroitic Newsletter*; Trigger and Heyler 1970, on Arminna West
- Starostin 2015 and 2017 on Nubian, Nara and Tama (quoted in guldemann2022, pp. 62-63)
- Güldemann 2018, on Nilo-Saharan classification
- Hallof's editions of the Qasr Ibrim texts
- Ouellette and Longpre 1999 (cited in otten2025)

Some works in the CSV were confirmed only as metadata. They exist as cited, but nothing in this review depends on their contents beyond what a named secondary source says.
