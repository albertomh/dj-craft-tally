# Changelog

## [0.13.0](https://github.com/albertomh/dj-craft-tally/compare/0.12.0...0.13.0) (2026-12-19)


### Features

* **i18n:** Localise standard unit names for the active language ([#149](https://github.com/albertomh/dj-craft-tally/issues/149)) ([5395c7f](https://github.com/albertomh/dj-craft-tally/commit/5395c7fd7338f734cd153310b9cc5f93bd2562b1))

## [0.12.0](https://github.com/albertomh/dj-craft-tally/compare/0.11.1...0.12.0) (2026-12-17)


### Features

* **i18n:** Add German translations and enable them in the demo ([#146](https://github.com/albertomh/dj-craft-tally/issues/146)) ([6d33f16](https://github.com/albertomh/dj-craft-tally/commit/6d33f16e7f02f06be1201e06e7400216068401b2))

## [0.11.1](https://github.com/albertomh/dj-craft-tally/compare/0.11.0...0.11.1) (2026-12-16)


### Bug Fixes

* **i18n:** Translate workshop, status and stock validation messages ([#144](https://github.com/albertomh/dj-craft-tally/issues/144)) ([1081814](https://github.com/albertomh/dj-craft-tally/commit/1081814df34a087a78e9cce51e076209a7a974d6))
* Restrict global dashboard access to superusers by default ([#139](https://github.com/albertomh/dj-craft-tally/issues/139)) ([227bf71](https://github.com/albertomh/dj-craft-tally/commit/227bf71ee6a7369f21a825ce816bbe60c49856c7))
* Serialize project status history on the write database ([#141](https://github.com/albertomh/dj-craft-tally/issues/141)) ([f8391f8](https://github.com/albertomh/dj-craft-tally/commit/f8391f80eeae2af93ab01725371dabc78c30fa13))
* Validate workshop links on edits and inventory posting ([#140](https://github.com/albertomh/dj-craft-tally/issues/140)) ([8df3cbc](https://github.com/albertomh/dj-craft-tally/commit/8df3cbcc7b5db25e1a5de8adc4314b6f41b46367))


### Performance Improvements

* Batch posted stock reads and limit dashboard costing ([#142](https://github.com/albertomh/dj-craft-tally/issues/142)) ([259b5d7](https://github.com/albertomh/dj-craft-tally/commit/259b5d7ae6aaf2c83729e1971dd0349af9dadce2))

## [0.11.0](https://github.com/albertomh/dj-craft-tally/compare/0.10.0...0.11.0) (2026-12-15)


### Features

* **i18n:** Translate admin labels (es_ES, fr_FR) ([#137](https://github.com/albertomh/dj-craft-tally/issues/137)) ([fa2a5df](https://github.com/albertomh/dj-craft-tally/commit/fa2a5df5fbc163c4054426b90c804fed811546ed))


### Bug Fixes

* Include prior year expenses in the weekly report ([#134](https://github.com/albertomh/dj-craft-tally/issues/134)) ([9fbcfa5](https://github.com/albertomh/dj-craft-tally/commit/9fbcfa52dafeba0915e375dbd38f50a710cbfc59))
* Protect stock units used by reservations and equipment ([#133](https://github.com/albertomh/dj-craft-tally/issues/133)) ([06789ac](https://github.com/albertomh/dj-craft-tally/commit/06789ac0e6dd52f5ff71f882953f6d92c5f2570e))
* Record project status only when persisted ([#132](https://github.com/albertomh/dj-craft-tally/issues/132)) ([fbf3032](https://github.com/albertomh/dj-craft-tally/commit/fbf30323aca618be57843709df73cf5eb0be8300))
* Require change permission to post inventory in admin ([#131](https://github.com/albertomh/dj-craft-tally/issues/131)) ([fe10d35](https://github.com/albertomh/dj-craft-tally/commit/fe10d355db4901008a7105b6cab840fac487b67d))

## [0.10.0](https://github.com/albertomh/dj-craft-tally/compare/0.9.0...0.10.0) (2026-12-14)


### Features

* Support planned activity start times ([#128](https://github.com/albertomh/dj-craft-tally/issues/128)) ([b84bddb](https://github.com/albertomh/dj-craft-tally/commit/b84bddbbc35e57dd03d10028bc5f9686e9fbd833))

## [0.9.0](https://github.com/albertomh/dj-craft-tally/compare/0.8.0...0.9.0) (2026-12-09)


### Features

* **equipment:** Record an optional acquisition or first-use date ([#124](https://github.com/albertomh/dj-craft-tally/issues/124)) ([2a89adf](https://github.com/albertomh/dj-craft-tally/commit/2a89adff0940d34aac726f977ffb28e5a879d110))

## [0.8.0](https://github.com/albertomh/dj-craft-tally/compare/0.7.0...0.8.0) (2026-12-06)


### Features

* Add imperial measurement units ([#120](https://github.com/albertomh/dj-craft-tally/issues/120)) ([7b9fc80](https://github.com/albertomh/dj-craft-tally/commit/7b9fc8014a6c9f3eaafa22f64edd262f6b8dcb37))

## [0.7.0](https://github.com/albertomh/dj-craft-tally/compare/0.6.0...0.7.0) (2026-12-05)


### Features

* **activities:** Record attribution for activities and feedback ([#117](https://github.com/albertomh/dj-craft-tally/issues/117)) ([0eb8d0d](https://github.com/albertomh/dj-craft-tally/commit/0eb8d0d9702106d1b392fb06a9cab3f67927de34))


### Bug Fixes

* **ci:** Synchronize release lockfile in release-please commit ([#119](https://github.com/albertomh/dj-craft-tally/issues/119)) ([c7d4c9c](https://github.com/albertomh/dj-craft-tally/commit/c7d4c9ca1387d91b0cc20f5403816a341281ad2d))

## [0.6.0](https://github.com/albertomh/dj-craft-tally/compare/0.5.0...0.6.0) (2026-12-03)


### Features

* Require unique project names per workshop ([#114](https://github.com/albertomh/dj-craft-tally/issues/114)) ([5ca66af](https://github.com/albertomh/dj-craft-tally/commit/5ca66afb0b079a8e684c7ef71907fb5da7378d59))

## [0.5.0](https://github.com/albertomh/dj-craft-tally/compare/0.4.0...0.5.0) (2026-12-01)


### Features

* **admin:** Link related records in change lists ([#110](https://github.com/albertomh/dj-craft-tally/issues/110)) ([38982a7](https://github.com/albertomh/dj-craft-tally/commit/38982a77aa740200a9ba04fb3e9629c0cea4aaa5))
* Record project and activity feedback ([#103](https://github.com/albertomh/dj-craft-tally/issues/103)) ([adcfe99](https://github.com/albertomh/dj-craft-tally/commit/adcfe99d5e85f928674eaf12c50ef17013c6000c))


### Documentation

* Expand feature guides ([#106](https://github.com/albertomh/dj-craft-tally/issues/106)) ([de55e23](https://github.com/albertomh/dj-craft-tally/commit/de55e2336f21aa556ec2ed194bd20358097bed65))

## [0.4.0](https://github.com/albertomh/dj-craft-tally/compare/0.3.0...0.4.0) (2026-11-28)


### Features

* Define unit base relationships ([#96](https://github.com/albertomh/dj-craft-tally/issues/96)) ([33c5eb9](https://github.com/albertomh/dj-craft-tally/commit/33c5eb9b3f7145c1c4b6d45f0e401cbc110742a1))


### Bug Fixes

* **i18n:** Ship compiled translation catalogs in distributions ([#99](https://github.com/albertomh/dj-craft-tally/issues/99)) ([905000d](https://github.com/albertomh/dj-craft-tally/commit/905000dbdabe735a299700f537f6dcc5741b3ce7))
* Limit transaction precision for SQLite ([#100](https://github.com/albertomh/dj-craft-tally/issues/100)) ([6e99479](https://github.com/albertomh/dj-craft-tally/commit/6e99479eb352b7d05f21adf9c27d38ea718afa2d))

## [0.3.0](https://github.com/albertomh/dj-craft-tally/compare/0.2.0...0.3.0) (2026-11-22)


### Features

* Add 'brand' field to material model ([#81](https://github.com/albertomh/dj-craft-tally/issues/81)) ([6cd93da](https://github.com/albertomh/dj-craft-tally/commit/6cd93da1b90f4745eefb3d76efe775361a00aafa))
* Add consumable replenishment forecasts ([#84](https://github.com/albertomh/dj-craft-tally/issues/84)) ([f42c34c](https://github.com/albertomh/dj-craft-tally/commit/f42c34c111722fe5d5cfc29af572bcb2317e0615))
* Associate materials with equipment ([#80](https://github.com/albertomh/dj-craft-tally/issues/80)) ([1a2c6c2](https://github.com/albertomh/dj-craft-tally/commit/1a2c6c23a29346937e340434af997376c158e90c))
* Reserve stock for scheduled projects ([#85](https://github.com/albertomh/dj-craft-tally/issues/85)) ([d8e61a0](https://github.com/albertomh/dj-craft-tally/commit/d8e61a04714445130d42c5656b517e5c797289cf))


### Bug Fixes

* **admin:** Display quantities consistently ([#90](https://github.com/albertomh/dj-craft-tally/issues/90)) ([0582d31](https://github.com/albertomh/dj-craft-tally/commit/0582d31a4f0af7b580c3466b1e3db1db42d14259))
* **admin:** Inline date/time controls ([#89](https://github.com/albertomh/dj-craft-tally/issues/89)) ([c0d3f24](https://github.com/albertomh/dj-craft-tally/commit/c0d3f24795ef2b0e4f1aadaa71dd1871cb1706ac))
* Update uv lock on release PR refresh ([#87](https://github.com/albertomh/dj-craft-tally/issues/87)) ([2b0a548](https://github.com/albertomh/dj-craft-tally/commit/2b0a5486abf0328fbcd94bedd81ec7a773c13b1e))

## [0.2.0](https://github.com/albertomh/dj-craft-tally/compare/0.1.0...0.2.0) (2026-11-20)


### Features

* Add es_ES & fr_FR translations ([#72](https://github.com/albertomh/dj-craft-tally/issues/72)) ([30c0476](https://github.com/albertomh/dj-craft-tally/commit/30c04767594ff1f9e257688d515bfcd9f4cecfdf))
* Add expenditure reporting service ([#67](https://github.com/albertomh/dj-craft-tally/issues/67)) ([944fef6](https://github.com/albertomh/dj-craft-tally/commit/944fef6fafbe7b7b4c3e15b62055ace1f98b5569))
* Estimate blueprint material cost per output ([#73](https://github.com/albertomh/dj-craft-tally/issues/73)) ([6442a9d](https://github.com/albertomh/dj-craft-tally/commit/6442a9d29ed89b1a537deee8cb69793073c2f4c5))
* Link workshop expenses to materials and equipment ([#75](https://github.com/albertomh/dj-craft-tally/issues/75)) ([82ca45f](https://github.com/albertomh/dj-craft-tally/commit/82ca45fb557b50ebd1fd5c186f0a91f8dc561d75))
* Model reusable processes and production activities ([#74](https://github.com/albertomh/dj-craft-tally/issues/74)) ([7a9c155](https://github.com/albertomh/dj-craft-tally/commit/7a9c1559ab9f50217b6948e5ae8725057fca90be))
* Record material lot purchase costs ([#66](https://github.com/albertomh/dj-craft-tally/issues/66)) ([1f00700](https://github.com/albertomh/dj-craft-tally/commit/1f007006f0f37437ec68bec8e874fe0182ad6e43))

## 0.1.0 (2026-11-15)


### Features

* Add 'Kind' (Input/Intermediate/Output) to Material ([#58](https://github.com/albertomh/dj-craft-tally/issues/58)) ([b3f8fab](https://github.com/albertomh/dj-craft-tally/commit/b3f8fab1cdb92c049e0c082bced4d84bbc16aa39))
* Add AppConfig entrypoint ([#6](https://github.com/albertomh/dj-craft-tally/issues/6)) ([4ec56cb](https://github.com/albertomh/dj-craft-tally/commit/4ec56cb98bb22990ce5103887465dc81b9a19206))
* Add Blueprint & related models ([#26](https://github.com/albertomh/dj-craft-tally/issues/26)) ([0c67bbc](https://github.com/albertomh/dj-craft-tally/commit/0c67bbcb2de50a58f79c9292110092bad0492432))
* Add Equipment model to workshop ([#25](https://github.com/albertomh/dj-craft-tally/issues/25)) ([2a574c5](https://github.com/albertomh/dj-craft-tally/commit/2a574c527449f58ecacedf7bf3e328e1cdddf528))
* Add global unit catalogue ([#22](https://github.com/albertomh/dj-craft-tally/issues/22)) ([d2fc3e6](https://github.com/albertomh/dj-craft-tally/commit/d2fc3e6462b4c364834807cf09d2872689081c77))
* Add inventory ledger ([#29](https://github.com/albertomh/dj-craft-tally/issues/29)) ([908dab0](https://github.com/albertomh/dj-craft-tally/commit/908dab059c3388ac164f95aa02e829204b9c44ca))
* Add local demo Django project ([#45](https://github.com/albertomh/dj-craft-tally/issues/45)) ([d172163](https://github.com/albertomh/dj-craft-tally/commit/d1721635326c82838e003b11314501035397cf90))
* Add Material, MaterialLot models ([#24](https://github.com/albertomh/dj-craft-tally/issues/24)) ([f269d8e](https://github.com/albertomh/dj-craft-tally/commit/f269d8e45c74a398842625a1572aa02945e234be))
* Add project steps ([#28](https://github.com/albertomh/dj-craft-tally/issues/28)) ([adf4f9d](https://github.com/albertomh/dj-craft-tally/commit/adf4f9d9eb008fefe9a46886cd276456ddde9768))
* Add projects and status history ([#27](https://github.com/albertomh/dj-craft-tally/issues/27)) ([edcfc05](https://github.com/albertomh/dj-craft-tally/commit/edcfc05a2e0716a849f7bf9e3ce14d98887df89e))
* Add pyproject.toml and src & tests directories ([#4](https://github.com/albertomh/dj-craft-tally/issues/4)) ([f8493c6](https://github.com/albertomh/dj-craft-tally/commit/f8493c65652e27436fe8330d77bdb8877b0d4aa3))
* Add UUIDv7 identifier foundation ([#21](https://github.com/albertomh/dj-craft-tally/issues/21)) ([70158f9](https://github.com/albertomh/dj-craft-tally/commit/70158f95e5a5d6dd6f4cc065187a3fa585bca8df))
* Add workshop & workshop membership ([#23](https://github.com/albertomh/dj-craft-tally/issues/23)) ([c8a6e3a](https://github.com/albertomh/dj-craft-tally/commit/c8a6e3a905dcc0757e9578065c874d9c16cd2b33))
* App dashboard under /admin/crafttally/ ([#56](https://github.com/albertomh/dj-craft-tally/issues/56)) ([fff372f](https://github.com/albertomh/dj-craft-tally/commit/fff372fbd26c56693f20b36467195a36f4b9c442))
* **demo:** Display datetimes as ISO8601, set timezone ([#54](https://github.com/albertomh/dj-craft-tally/issues/54)) ([5da6c12](https://github.com/albertomh/dj-craft-tally/commit/5da6c12b72310220aa5b7914bf9eaaf6f635d61b))
* Display stock using unit precision  ([#51](https://github.com/albertomh/dj-craft-tally/issues/51)) ([18c8cd6](https://github.com/albertomh/dj-craft-tally/commit/18c8cd607caa8b201bc5a97058c21476dbadf365))
* Post and protect inventory transactions ([#48](https://github.com/albertomh/dj-craft-tally/issues/48)) ([fe443f2](https://github.com/albertomh/dj-craft-tally/commit/fe443f2314fad489c44404ea2e3fafdd5f9255cb))
* Record material lot receipts  ([#49](https://github.com/albertomh/dj-craft-tally/issues/49)) ([ccd7767](https://github.com/albertomh/dj-craft-tally/commit/ccd7767d8287eda9033d8688f679fe477ec4151d))
* Refine blueprint admin forms  ([#52](https://github.com/albertomh/dj-craft-tally/issues/52)) ([d2242f4](https://github.com/albertomh/dj-craft-tally/commit/d2242f45829157dbf5b62f0332dbac89a9f5e60f))
* Show stock balances and blueprint capacity  ([#46](https://github.com/albertomh/dj-craft-tally/issues/46)) ([dd80fe8](https://github.com/albertomh/dj-craft-tally/commit/dd80fe8c361281f03d0586200c29d32fa1422194))


### Documentation

* Add sections on prerequisites & installation to README ([#7](https://github.com/albertomh/dj-craft-tally/issues/7)) ([bb5d60e](https://github.com/albertomh/dj-craft-tally/commit/bb5d60e28f719d36cee7a44381a6c1f65b9556fd))
* Add Zensical GitHub Pages site ([#20](https://github.com/albertomh/dj-craft-tally/issues/20)) ([a8a32e8](https://github.com/albertomh/dj-craft-tally/commit/a8a32e8ffff5b6d3459d6ec69607e139c98a08bf))
* Flesh out README - install, development ([#13](https://github.com/albertomh/dj-craft-tally/issues/13)) ([4d1aeb5](https://github.com/albertomh/dj-craft-tally/commit/4d1aeb5ba7c96e24b244076d791a5d71bc551dcc))
* Link to hosted Zensical docs in README ([#43](https://github.com/albertomh/dj-craft-tally/issues/43)) ([90a441e](https://github.com/albertomh/dj-craft-tally/commit/90a441e381954ffb96b0504c6cbec1afe69ae26c))
