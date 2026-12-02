# OpenExempt provision alignment review

`StatuteRules.catala_en` places the pinned source paragraph immediately before
each Catala parameter and independent-valuation function. `ALIGNMENT.json`
indexes all 72 source records by file, record index, citation, and description
hash. Fifty-three records have executable numeric functions. The federal
domicile provision and two state opt-out provisions concern AE, which is
supplied as input to this EV/NA/OE port. The remaining 16 contextual records
have no standalone Catala rule.

This is a **partial semantic alignment**. The 53 functions translate
OpenExempt's structured JSON fields; matching the Python oracle does not prove
that every condition in the prose is represented.

The oracle checker supplies saved AE jurisdiction choices and EC asset
classifications as Catala inputs and compares only EV, NA, and OE. The saved
case fact patterns do not expose every condition needed to derive EC.

## Conditions still outside the executable input model

| Provision | Source condition | Current treatment |
| --- | --- | --- |
| 11 U.S.C. § 522(d)(3) | Household items must be held primarily for personal, family, or household use. | Asset applicability is supplied as an input annotation. |
| 735 Ill. Comp. Stat. 5/12-901 | Homestead must be occupied as a residence; co-owners' proportionate shares matter. | Amount and item count are modeled; residence and ownership shares are not inputs. |
| 735 Ill. Comp. Stat. 5/12-906 | Sale proceeds are exempt for one year after receipt. | Amount is modeled; proceeds receipt and filing dates are not inputs. |
| Ariz. Rev. Stat. § 33-1101(A) | Claimant age and residence type are conditions. | Amount is modeled; those facts are not inputs. |
| 735 Ill. Comp. Stat. 5/12-1001 | Personal property must be used for personal rather than business purposes. | No rule checks this contextual condition. |
| Ariz. Rev. Stat. § 33-1126(A)(9) | $5,000 must be held in a single account at one financial institution. | The joint two-claim oracle parameter does not track account identity or institution. |
| 11 U.S.C. § 522(d)(5) | Carryover depends on the *unused* part of paragraph (1). | The estate-wide optimizer tracks usage, while independent EV reports the hypothetical maximum with full carryover unused. |

EV, NA, and OE are conditional on supplied AE/EC results. Their numeric rules
and allocation semantics still require review against each provision's
structured parameters. A separate AE/EC formalization would require more
facts and executable eligibility rules.
