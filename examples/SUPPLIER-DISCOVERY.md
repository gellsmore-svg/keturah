# Read-only supplier discovery

Run with Keturah, Tirzah at `babfe782310999b296ee456c62e8b6709cbd90de` and
Milcah at `4f4480ca6178541b0f048c8c59d302976c729265` on PYTHONPATH.

```sh
python -m pytest -q tests examples/check_supplier_discovery.py
```

The catalogue exposes a host-bound read of an actual Tirzah JSON source and
Milcah's actual specialist-request validation. It exercises zero invocations
on listing, an exact namespaced tool identity, a declaration change that
preserves previously accepted fixture input, and the authorised host's
projection of denied, unserved or absent tools. Milcah's validator does not
execute a model. A host such as Deborah can independently pin a discovered
declaration and then use its own dispatch authority.

47 tests passed. SCL main 43cc3498f4f9282beab76a14ded3b5e464e2609a validated
proposal revision `0124931636a2d1add7e10ec090a1b8be68f1d714065600e1993891e6f854e76e`
with zero findings. OQ-003 remains collective.
