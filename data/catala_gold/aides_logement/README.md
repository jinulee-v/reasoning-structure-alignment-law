# Aides au logement (France)

This dataset adapts [`aides_logement`](https://github.com/CatalaLang/catala-examples/tree/cf4c5ea4143f9f9c759628dd4bf94fd29bcdc4f0/aides_logement) from CatalaLang's `catala-examples` at commit `cf4c5ea4143f9f9c759628dd4bf94fd29bcdc4f0`. The upstream source files and tests are preserved. The `modules/` directory contains the upstream `France`, `Bmaf`, `Smic`, , `Prestations_familiales`, and `Allocations_familiales` dependencies from the same commit.

`Definitions.catala_fr` describes the four factual inputs. `Api.catala_fr` adds the `InférenceAidesLogement` endpoint, which returns `éligible` and `montant_aide`. The latter applies the upstream final treatment to the amount selected by `CalculetteAidesAuLogement`.

The legal-source files use `rsa-document-id` and `rsa-block-id` HTML comments to link executable Catala blocks to provisions. A block is marked only when it translates an article without subclauses or one identifiable leaf clause. Comment-only blocks, introductory parent clauses, and blocks combining several leaf clauses have no provision marker. In particular, R821-5 is currently only a non-cumulation note, while R821-6 is explicitly left outside the program; neither is marked as an implemented translation.

Build from this directory with `clerk start` followed by `catala Typecheck -I . -I modules -I modules/allocations_familiales Api.catala_fr` using a French-capable Catala toolchain.
