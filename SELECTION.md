# Paper selection

Speed-first shortlist: 2 candidates, checked in order, the first that passes the feasibility gate is taken. Candidates came from the OpenAlex works list for author A5054060679 (Bonnie Jean Dorr), 2023 onward, filtered by eye for released corpora and CPU-scale models.

## Candidate 1: The Effect of Data Partitioning Strategy on Model Generalizability: A Case Study of Morphological Segmentation

- Venue and year: NAACL 2024 (long papers), pages 2851 to 2864 of the proceedings.
- Authors: Zoey Liu (Department of Linguistics, University of Florida) and Bonnie J. Dorr (CISE and Florida Institute for National Security, University of Florida). Dorr is second and last author of 2. Verified from the paper's first page.
- Open access: https://aclanthology.org/2024.naacl-long.157.pdf
- Code: the paper releases no code of its own. Its CRF models use python-crfsuite (pip, version 0.9.12, MIT License, read from https://raw.githubusercontent.com/scrapinghub/python-crfsuite/master/LICENSE.txt). The CRF feature set, BMES labelling and the random and Wasserstein-adversarial splits are described in Sections 3.2 to 3.4 and must be reimplemented. The fairseq seq2seq models are out of scope.
- Data: 19 languages. The paper states all are public except Hupa. The English, German and Indonesian files at https://github.com/ryancotterell/canonical-segmentation (commit 427be91b8cc9f15c043261645e43445d09031dd9) have no LICENSE file and no license statement in the README. The Mexican polysynthetic data host named in the source paper (http://turing.iimas.unam.mx/wix/MexSeg) returned HTTP 503 on 2026-12-02. The German data derive from CELEX, which is a licensed database.
- Feasibility gate:
  - Authorship: pass (Dorr co-author, UF affiliation on the paper).
  - Access: pass (ACL Anthology PDF, CC BY 4.0 per the Anthology).
  - Artifact: partial. No released code; the CRF branch is a short reimplementation on a pip library.
  - Data: conditional pass. Public downloads exist but carry no license, so the data stay in cache/ and private/, are not redistributed, and only derived aggregate scores are published. German (CELEX-derived) is excluded.
  - Compute fit: pass. Appendix A reports CRF compute of "less than a minute for Hupa, to around 20m for Zulu" per sample size and strategy on a cluster; one non-Zulu language at 2 sample sizes and 3 resamples is estimated under 10 minutes on a laptop CPU. Not yet measured.
  - Scale: the paper's headline CRF gap (Table 4, adversarially derived new test samples: random 0.65 vs adversarial 0.59 F1 on new test data) is large enough to show at reduced resample counts if the per-language pattern holds; Table 8 per-language standard deviations of 0.14 to 0.21 F1 for Mexicanero, Nahuatl and Yorem Nokki mean small languages need several resamples.
  - Result: pass, with the data-license condition above.
- Substance scores: scientific value 22/30 (evaluation-methodology claim that random splits generalize better than adversarial ones, which runs against Søgaard et al. 2021), centrality 17/25 (Dorr is co-author; the work is closer to the first author's line), headroom 15/20 (the CRF-only, single-language check and the split-metric choice can be tested), scale invariance 11/15 (split effect should not depend on cluster scale), application and fit 7/10 (CPU CRF, public corpus re-scoring). Total 72/100.

## Candidate 2: Balancing Transparency and Accuracy: A Comparative Analysis of Rule-Based and Deep Learning Models in Political Bias Classification

- Venue and year: Workshop on Social Influence in Conversations (SICon) 2024.
- Authors: Manuel Nunez Martinez, Sonja Schmer-Galunder, Zoey Liu, Sangpil Youm, Chathuri Jayaweera, Bonnie J. Dorr, all University of Florida. Dorr is last author of 6. Verified from the paper's first page.
- Open access: https://aclanthology.org/2024.sicon-1.7.pdf
- Code: no repository named in the paper; a Keras CNN listing appears in the appendix (TensorFlow, Apache 2.0).
- Data: news articles queried under "an educational license intended for research of non-commercial use" (paper text). Not public.
- Feasibility gate: authorship pass, access pass, artifact fail (no released code), data fail (licensed, not public), compute fit not assessed. Result: fail.
- Substance scores: not scored after the data fail.

## Chosen

Chosen paper: The Effect of Data Partitioning Strategy on Model Generalizability: A Case Study of Morphological Segmentation (Liu and Dorr, NAACL 2024). It is the first candidate and passed the gate; candidate 2 fails on data access. The reproduction scope is the CRF branch on one or two public, non-CELEX languages, random versus adversarial residual splits, F1 on eval sets versus new test samples (Tables 3 and 4). The unlicensed data condition and the open question on which file matches the paper's surface segmentation are carried into reading notes.
