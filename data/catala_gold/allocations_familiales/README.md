# Allocations familiales (France)

This dataset adapts [`allocations_familiales`](https://github.com/CatalaLang/catala-examples/tree/cf4c5ea4143f9f9c759628dd4bf94fd29bcdc4f0/allocations_familiales) from CatalaLang's `catala-examples` at commit `cf4c5ea4143f9f9c759628dd4bf94fd29bcdc4f0`. The upstream source files and tests are preserved. The `modules/` directory contains the upstream `France`, `Bmaf`, `Smic`, and `Prestations_familiales` dependencies from the same commit.

`Definitions.catala_fr` describes the factual inputs. `Api.catala_fr` adds the `InférenceAllocationsFamiliales` endpoint, which returns the monthly `montant_versé` from `InterfaceAllocationsFamiliales`.

Build from this directory with `clerk start` followed by `catala Typecheck -I . -I modules Api.catala_fr` using a French-capable Catala toolchain.
