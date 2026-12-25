# Understanding your score

Each applicable category receives a 0–100 value. The overall value is the sum of category values times their configured weights divided by the sum of applicable weights, rounded to one decimal. For example, without preferred skills or comparable years, the remaining weights become 45/70, 15/70 and 10/70. With no measurable category, zero is explicitly flagged as a placeholder.

| Signal | Weight | Calculation |
|---|---:|---|
| Required | 45 | Supported distinct skills divided by required skills |
| Preferred | 10 | Supported distinct skills divided by preferred skills |
| Keywords | 15 | Fraction of the first 60 distinct recognized job terms found |
| Experience | 20 | Stated years divided by requested years, capped at 1 |
| Similarity | 10 | Cosine of two TF-IDF vectors on normalized professional vocabulary |

Ratios are multiplied by 100. The separate technical match combines required and preferred counts without weighting. The checklist has no effect on compatibility. It checks extracted text for headings, replacement characters and bullets. It cannot predict how an employer parses a layout.

Word boundaries prevent Java matching JavaScript. Aliases map ReactJS and React.js to React, for example. Rule-based heading context classifies requirements. Unclassified job skills have no direct skill weight. Ambiguous resume references such as learning a tool do not earn confirmed skill credit but can still match a keyword. Missing means no recognized mention. Confirm all suggestions yourself.

The vocabulary is English and oriented toward technology roles. Mixed requirements, negation, ambiguous tool names and sentence boundaries can mislead it. Experience uses the largest explicit years statement in relevant sections and the largest non-preferred years threshold, without inferring dates or linking tenure to particular tools. Scores have no hiring-outcome calibration.
