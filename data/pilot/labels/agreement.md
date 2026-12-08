# Agreement between the automatic scorer and hand labels

| Pair | Items | What | Agree | Kappa |
|---|---|---|---|---|
| scorer vs labeler A | 40 | any critical error | 95% | 0.89 |
| scorer vs labeler A | 40 | number | 95% | 0.90 |
| scorer vs labeler A | 40 | decimal | 100% | 1.00 |
| scorer vs labeler A | 40 | sign_operator | 90% | 0.78 |
| scorer vs labeler A | 40 | fraction_exponent | 100% | 1.00 |
| scorer vs labeler A | 40 | unit_currency | 100% | 1.00 |
| scorer vs labeler B | 40 | any critical error | 95% | 0.89 |
| scorer vs labeler B | 40 | number | 95% | 0.90 |
| scorer vs labeler B | 40 | decimal | 100% | 1.00 |
| scorer vs labeler B | 40 | sign_operator | 85% | 0.68 |
| scorer vs labeler B | 40 | fraction_exponent | 100% | 1.00 |
| scorer vs labeler B | 40 | unit_currency | 90% | 0.75 |
| labeler A vs labeler B | 40 | any critical error | 100% | 1.00 |
| labeler A vs labeler B | 40 | number | 100% | 1.00 |
| labeler A vs labeler B | 40 | decimal | 100% | 1.00 |
| labeler A vs labeler B | 40 | sign_operator | 95% | 0.89 |
| labeler A vs labeler B | 40 | fraction_exponent | 100% | 1.00 |
| labeler A vs labeler B | 40 | unit_currency | 90% | 0.75 |

Items where labeler A and the scorer disagree on "any critical error": 13, 39

Items where labeler B and the scorer disagree on "any critical error": 13, 39
