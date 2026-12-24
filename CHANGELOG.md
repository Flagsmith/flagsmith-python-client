# Changelog

## [6.7.1](https://github.com/Flagsmith/flagsmith-python-client/compare/v6.7.0...v6.7.1) (2026-12-24)

### CI

- add explicit GITHUB_TOKEN permissions to workflows
  ([#300](https://github.com/Flagsmith/flagsmith-python-client/issues/300))
  ([9f71526](https://github.com/Flagsmith/flagsmith-python-client/commit/9f715263ba023c744eb7b1d8afc9c6308231cc89))
- Publish from a protected environment and pin actions
  ([#301](https://github.com/Flagsmith/flagsmith-python-client/issues/301))
  ([310a613](https://github.com/Flagsmith/flagsmith-python-client/commit/310a613695e9846768f680dc6dc14596f3282d8e))
- Remove Engineering project workflow ([#295](https://github.com/Flagsmith/flagsmith-python-client/issues/295))
  ([808ce20](https://github.com/Flagsmith/flagsmith-python-client/commit/808ce20c241ea1e19fc1adb7ee1094577162ee4e))
- Update sdk-spec to v0.10.1 ([#302](https://github.com/Flagsmith/flagsmith-python-client/issues/302))
  ([84c732a](https://github.com/Flagsmith/flagsmith-python-client/commit/84c732a11bf4218102546897f4ca5579bb2a82a8))

### Dependency Updates

- **Security:** Update the flag engine, taking semver with it [SECURITY]
  ([#309](https://github.com/Flagsmith/flagsmith-python-client/issues/309))
  ([02982c2](https://github.com/Flagsmith/flagsmith-python-client/commit/02982c24b6652805cd881a3bae4894f3ffac2286))
- Update dependency flagsmith-flag-engine to v11.1.3
  ([#296](https://github.com/Flagsmith/flagsmith-python-client/issues/296))
  ([6165a08](https://github.com/Flagsmith/flagsmith-python-client/commit/6165a08a3d5bdc0b00faae3803863990c12a3345))
- Update python Docker tag to v3.15 ([#264](https://github.com/Flagsmith/flagsmith-python-client/issues/264))
  ([cce1cf5](https://github.com/Flagsmith/flagsmith-python-client/commit/cce1cf53c86026590acdaf3925215160d441d4fe))

### Other

- remove release-please workflow ([#293](https://github.com/Flagsmith/flagsmith-python-client/issues/293))
  ([9a050f8](https://github.com/Flagsmith/flagsmith-python-client/commit/9a050f8fc7f6140d14dc202e67b0e91af68260ba))
- Use the shared Renovate preset ([#298](https://github.com/Flagsmith/flagsmith-python-client/issues/298))
  ([a5afafe](https://github.com/Flagsmith/flagsmith-python-client/commit/a5afafe2ca1a881188fc13fc5d6697b46a3450cc))

## [6.7.0](https://github.com/Flagsmith/flagsmith-python-client/compare/v6.6.0...v6.7.0) (2026-11-20)

### Features

- Every SDK includes `reason` in responses for identity and environment flags
  ([#288](https://github.com/Flagsmith/flagsmith-python-client/issues/288))
  ([ca3032a](https://github.com/Flagsmith/flagsmith-python-client/commit/ca3032ae00a3ca29eecc93f102b63ae94611cc37))

## [6.6.0](https://github.com/Flagsmith/flagsmith-python-client/compare/v6.5.1...v6.6.0) (2026-11-16)

### Features

- Retry event delivery and flush on close ([#283](https://github.com/Flagsmith/flagsmith-python-client/issues/283))
  ([14a8f5e](https://github.com/Flagsmith/flagsmith-python-client/commit/14a8f5e281ec4c847b72f80917ca4f23a52441c0))

## [6.5.1](https://github.com/Flagsmith/flagsmith-python-client/compare/v6.5.0...v6.5.1) (2026-11-11)

### CI

- pre-commit autoupdate ([#258](https://github.com/Flagsmith/flagsmith-python-client/issues/258))
  ([aefd8e2](https://github.com/Flagsmith/flagsmith-python-client/commit/aefd8e2955a89a77207633ab102c7b6c01b48e7e))

### Other

- **deps-dev:** bump virtualenv from 21.5.1 to 21.7.13
  ([#256](https://github.com/Flagsmith/flagsmith-python-client/issues/256))
  ([34efdd7](https://github.com/Flagsmith/flagsmith-python-client/commit/34efdd7d6b5e94a1e5737f845295eae36604e5c6))
- **deps:** bump certifi from 2026.6.17 to 2026.10.18
  ([#271](https://github.com/Flagsmith/flagsmith-python-client/issues/271))
  ([37dc185](https://github.com/Flagsmith/flagsmith-python-client/commit/37dc185846d4ebbf7d7ee9a15f10064a6defb101))

## [6.5.0](https://github.com/Flagsmith/flagsmith-python-client/compare/v6.4.0...v6.5.0) (2026-11-06)

### Features

- Record exposures under local evaluation ([#276](https://github.com/Flagsmith/flagsmith-python-client/issues/276))
  ([4a25d50](https://github.com/Flagsmith/flagsmith-python-client/commit/4a25d5071114c6e5e50b7e848f615bf7d8f730f5))

### Dependency Updates

- update dependency flagsmith-flag-engine to v11.1.2
  ([#277](https://github.com/Flagsmith/flagsmith-python-client/issues/277))
  ([dbf4554](https://github.com/Flagsmith/flagsmith-python-client/commit/dbf45544492c514f46f9eb7720017de088f3455d))

### Other

- Let Renovate keep updating spec bumps the webhook handler commits to
  ([#279](https://github.com/Flagsmith/flagsmith-python-client/issues/279))
  ([f47856d](https://github.com/Flagsmith/flagsmith-python-client/commit/f47856d498cc712b9756a410a516a23af8014ad8))

## [6.4.0](https://github.com/Flagsmith/flagsmith-python-client/compare/v6.3.0...v6.4.0) (2026-10-30)

### Features

- **CI:** Set up CodSpeed ([#272](https://github.com/Flagsmith/flagsmith-python-client/issues/272))
  ([701e8e5](https://github.com/Flagsmith/flagsmith-python-client/commit/701e8e5f1aaa25661e24714dbd934d61e3ecdd4c))
- **Flag Dependency:** Evaluate flags that depend on other flags
  ([#267](https://github.com/Flagsmith/flagsmith-python-client/issues/267))
  ([ab669bb](https://github.com/Flagsmith/flagsmith-python-client/commit/ab669bbec8ab8ea091e6a75e86f1d3bea5d20c78))

### CI

- Label Renovate's SDK spec bump PRs ([#265](https://github.com/Flagsmith/flagsmith-python-client/issues/265))
  ([a7dccd0](https://github.com/Flagsmith/flagsmith-python-client/commit/a7dccd024092925771efba5c0dec2b03592d0a79))
- pre-commit autoupdate ([#248](https://github.com/Flagsmith/flagsmith-python-client/issues/248))
  ([cdbc47f](https://github.com/Flagsmith/flagsmith-python-client/commit/cdbc47ffaad41228648a18f31463bbf3c0aefc71))
- pre-commit autoupdate ([#254](https://github.com/Flagsmith/flagsmith-python-client/issues/254))
  ([23c881d](https://github.com/Flagsmith/flagsmith-python-client/commit/23c881d806e7c8bc87c0a9240c9378eabce87eeb))
- Run CodSpeed benchmarks in simulation on GitHub-hosted runners
  ([#274](https://github.com/Flagsmith/flagsmith-python-client/issues/274))
  ([4d5c27f](https://github.com/Flagsmith/flagsmith-python-client/commit/4d5c27f39fbc10c77dd76eafc417406840457077))
- Run the Flagsmith SDK behavioural spec ([#263](https://github.com/Flagsmith/flagsmith-python-client/issues/263))
  ([adddf47](https://github.com/Flagsmith/flagsmith-python-client/commit/adddf470f1280705e6db0471290a024a1937dcb6))

### Dependency Updates

- bump flagsmith-engine to 11.1.1 ([#259](https://github.com/Flagsmith/flagsmith-python-client/issues/259))
  ([6227271](https://github.com/Flagsmith/flagsmith-python-client/commit/62272713fb70eb378b348b724bae3da4a8ac796b))
- update dependency flagsmith-flag-engine to v11.1.0
  ([#252](https://github.com/Flagsmith/flagsmith-python-client/issues/252))
  ([ed65702](https://github.com/Flagsmith/flagsmith-python-client/commit/ed657025a2f0aed1386e9f51e54e7a32d44541d4))
- update dependency flagsmith/sdk-spec to v0.6.0
  ([#270](https://github.com/Flagsmith/flagsmith-python-client/issues/270))
  ([b1a41c5](https://github.com/Flagsmith/flagsmith-python-client/commit/b1a41c5d8b8ebf7ca0d64e894406a11da2f79d46))

### Performance Improvements

- Map identity overrides, evaluate environment flags once per document refresh
  ([#262](https://github.com/Flagsmith/flagsmith-python-client/issues/262))
  ([4fafcd9](https://github.com/Flagsmith/flagsmith-python-client/commit/4fafcd9c3a95ddd0beea1de63efb2f37e6898909))

### Other

- **deps:** bump urllib3 from 2.7.0 to 2.8.0 ([#255](https://github.com/Flagsmith/flagsmith-python-client/issues/255))
  ([6e48b82](https://github.com/Flagsmith/flagsmith-python-client/commit/6e48b82c6c0e4f31db01765d770015427d0e4a90))

## [6.3.0](https://github.com/Flagsmith/flagsmith-python-client/compare/v6.2.3...v6.3.0) (2026-09-23)

### Features

- Flag.experiment and exposure gated on in_experiment
  ([#249](https://github.com/Flagsmith/flagsmith-python-client/issues/249))
  ([62eceb2](https://github.com/Flagsmith/flagsmith-python-client/commit/62eceb2a7dec559f38fd55d8be4d23077aa89a77))

### Bug Fixes

- skip exposure event when in-experiment flag has no variant
  ([#251](https://github.com/Flagsmith/flagsmith-python-client/issues/251))
  ([0f5af28](https://github.com/Flagsmith/flagsmith-python-client/commit/0f5af280ecfb4189553477ec214de30d5a72b561))

## [6.2.3](https://github.com/Flagsmith/flagsmith-python-client/compare/v6.2.2...v6.2.3) (2026-08-31)

### Bug Fixes

- send correct SDK user agent in analytics events
  ([#246](https://github.com/Flagsmith/flagsmith-python-client/issues/246))
  ([aa7d7be](https://github.com/Flagsmith/flagsmith-python-client/commit/aa7d7befd2e5685ec1f468d534c8dd78e05bf672))

## [6.2.2](https://github.com/Flagsmith/flagsmith-python-client/compare/v6.2.1...v6.2.2) (2026-08-31)

### CI

- pre-commit autoupdate ([#238](https://github.com/Flagsmith/flagsmith-python-client/issues/238))
  ([fa12392](https://github.com/Flagsmith/flagsmith-python-client/commit/fa123927063e81d11b54b6af6f6c46499194345a))

### Dependency Updates

- update dependency flagsmith-flag-engine to v11
  ([#243](https://github.com/Flagsmith/flagsmith-python-client/issues/243))
  ([e93bca9](https://github.com/Flagsmith/flagsmith-python-client/commit/e93bca9395e685892ab0b3db3019f87b99a08b71))

## [6.2.1](https://github.com/Flagsmith/flagsmith-python-client/compare/v6.2.0...v6.2.1) (2026-08-14)

### Bug Fixes

- Identity overrides silently lost during local evaluation
  ([#240](https://github.com/Flagsmith/flagsmith-python-client/issues/240))
  ([17e243b](https://github.com/Flagsmith/flagsmith-python-client/commit/17e243b22b833172201c2e1d4bc7e80568b67997))

## [6.2.0](https://github.com/Flagsmith/flagsmith-python-client/compare/v6.1.0...v6.2.0) (2026-08-07)

### Features

- Surface engine evaluation reason on flags ([#236](https://github.com/Flagsmith/flagsmith-python-client/issues/236))
  ([71128a4](https://github.com/Flagsmith/flagsmith-python-client/commit/71128a4c0d6af6ba5ca473fd69a0d321db56976b))

### Bug Fixes

- Exposure events sent without a variant and duplicated within a flush interval
  ([#233](https://github.com/Flagsmith/flagsmith-python-client/issues/233))
  ([2c5e20e](https://github.com/Flagsmith/flagsmith-python-client/commit/2c5e20e4c39d4f51563d3c6b473cca69d8ba23c3))

## [6.1.0](https://github.com/Flagsmith/flagsmith-python-client/compare/v6.0.0...v6.1.0) (2026-07-14)

### Features

- add analytics_url to send flag analytics to a different host
  ([#215](https://github.com/Flagsmith/flagsmith-python-client/issues/215))
  ([2da1a5e](https://github.com/Flagsmith/flagsmith-python-client/commit/2da1a5ec79d309e7789aef681d56479baf335496))

### CI

- pre-commit autoupdate ([#230](https://github.com/Flagsmith/flagsmith-python-client/issues/230))
  ([896390d](https://github.com/Flagsmith/flagsmith-python-client/commit/896390dcae3352bb429ba89ddc9a79572d0d60b7))

## [6.0.0](https://github.com/Flagsmith/flagsmith-python-client/compare/v5.5.0...v6.0.0) (2026-06-26)

### ⚠ BREAKING CHANGES

- drop Python 3.9 support to allow urllib3 >=2.7.0
  ([#227](https://github.com/Flagsmith/flagsmith-python-client/issues/227))

### Features

- only track exposure when experiment feature is enabled
  ([#226](https://github.com/Flagsmith/flagsmith-python-client/issues/226))
  ([30112aa](https://github.com/Flagsmith/flagsmith-python-client/commit/30112aa187af66c00171000b199e158c88142b7c))

### Bug Fixes

- Background threads leaking across tests ([#229](https://github.com/Flagsmith/flagsmith-python-client/issues/229))
  ([0615a9d](https://github.com/Flagsmith/flagsmith-python-client/commit/0615a9d760b047ae8a02dec8ac412f171e9e7f5e))

### CI

- pre-commit autoupdate ([#219](https://github.com/Flagsmith/flagsmith-python-client/issues/219))
  ([134e6b6](https://github.com/Flagsmith/flagsmith-python-client/commit/134e6b65ebe11e89a37ae2d1c98b487871d5a216))

### Dependency Updates

- drop Python 3.9 support to allow urllib3 &gt;=2.7.0
  ([#227](https://github.com/Flagsmith/flagsmith-python-client/issues/227))
  ([814e67e](https://github.com/Flagsmith/flagsmith-python-client/commit/814e67ef1e1e5905dfcfdfd3e629cdf3fc7855e6))

### Other

- **deps-dev:** bump pytest from 7.4.4 to 9.0.3
  ([#228](https://github.com/Flagsmith/flagsmith-python-client/issues/228))
  ([f00eff9](https://github.com/Flagsmith/flagsmith-python-client/commit/f00eff954527e5d031789be7a33466c05f9d1adb))
- **deps:** bump idna from 3.10 to 3.15 ([#218](https://github.com/Flagsmith/flagsmith-python-client/issues/218))
  ([4d71722](https://github.com/Flagsmith/flagsmith-python-client/commit/4d71722421d3692af07d68bbf71216b4de1b2eed))

## [5.5.0](https://github.com/Flagsmith/flagsmith-python-client/compare/v5.4.0...v5.5.0) (2026-06-09)

### Features

- surface the selected variant on flags ([#221](https://github.com/Flagsmith/flagsmith-python-client/issues/221))
  ([7fc7224](https://github.com/Flagsmith/flagsmith-python-client/commit/7fc722421e4036820fa656e7a4c38c11f0bd62f3))
- use the variant as the exposure event value ([#222](https://github.com/Flagsmith/flagsmith-python-client/issues/222))
  ([1438708](https://github.com/Flagsmith/flagsmith-python-client/commit/14387080a1836b7f5b9e368d7b3f125447752e16))

## [5.4.0](https://github.com/Flagsmith/flagsmith-python-client/compare/v5.3.1...v5.4.0) (2026-06-01)

### Features

- experimentation surface — track_event, track_exposure_event, get_experiment_flag
  ([#220](https://github.com/Flagsmith/flagsmith-python-client/issues/220))
  ([7307b83](https://github.com/Flagsmith/flagsmith-python-client/commit/7307b835b65d100ccb753fec5b89d68a7d86f999))

### CI

- pre-commit autoupdate ([#216](https://github.com/Flagsmith/flagsmith-python-client/issues/216))
  ([57dc7f4](https://github.com/Flagsmith/flagsmith-python-client/commit/57dc7f4ec6471949e12eba2ed9e17bd8b2dc7609))

## [5.3.1](https://github.com/Flagsmith/flagsmith-python-client/compare/v5.3.0...v5.3.1) (2026-05-06)

### CI

- disable github-actions manager in renovate ([#211](https://github.com/Flagsmith/flagsmith-python-client/issues/211))
  ([0d601c4](https://github.com/Flagsmith/flagsmith-python-client/commit/0d601c47e1317d43eb7a54bcb0939f6ee886b457))
- migrated dependabot to renovate ([#205](https://github.com/Flagsmith/flagsmith-python-client/issues/205))
  ([f205538](https://github.com/Flagsmith/flagsmith-python-client/commit/f20553833f9dc95179ffe3e21efec098b96af274))

### Dependency Updates

- update actions/checkout action to v6 ([#209](https://github.com/Flagsmith/flagsmith-python-client/issues/209))
  ([b1f5a7e](https://github.com/Flagsmith/flagsmith-python-client/commit/b1f5a7ea8a745b588c4a95464dcc97b0bbdeb67d))
- update dependency flagsmith-flag-engine to v10.1.0
  ([#212](https://github.com/Flagsmith/flagsmith-python-client/issues/212))
  ([1b77e1d](https://github.com/Flagsmith/flagsmith-python-client/commit/1b77e1df47a1caa9dbba8fe7d80f43f5331ea629))

## [5.3.0](https://github.com/Flagsmith/flagsmith-python-client/compare/v5.2.0...v5.3.0) (2026-04-28)

### Features

- Lazy identity-flag evaluation in local-eval mode
  ([#200](https://github.com/Flagsmith/flagsmith-python-client/issues/200))
  ([f7750bb](https://github.com/Flagsmith/flagsmith-python-client/commit/f7750bbd4d3548fe5446a7e3e3a54c702ab9247d))

### CI

- pre-commit autoupdate ([#192](https://github.com/Flagsmith/flagsmith-python-client/issues/192))
  ([51852fe](https://github.com/Flagsmith/flagsmith-python-client/commit/51852fe5875b917b834a57113ff97231a4bbb1ca))

### Other

- **deps:** bump urllib3 from 2.6.0 to 2.6.3 ([#190](https://github.com/Flagsmith/flagsmith-python-client/issues/190))
  ([0a4490f](https://github.com/Flagsmith/flagsmith-python-client/commit/0a4490fdaebe90811ef4bd4570ec1ec6027263bc))

## [5.2.0](https://github.com/Flagsmith/flagsmith-python-client/compare/v5.1.1...v5.2.0) (2026-04-15)

### Features

- support-evaluation-tracking-api ([#196](https://github.com/Flagsmith/flagsmith-python-client/issues/196))
  ([e9be90f](https://github.com/Flagsmith/flagsmith-python-client/commit/e9be90f9f1e6e14c5a00c495acbb917eb3bb1eb1))

### Other

- **deps-dev:** bump virtualenv from 20.34.0 to 20.36.1
  ([#191](https://github.com/Flagsmith/flagsmith-python-client/issues/191))
  ([0aa4231](https://github.com/Flagsmith/flagsmith-python-client/commit/0aa423183e6e665e0532a85019fbb40e625b1b5b))
- Remove amannn/action-semantic-pull-request workflow
  ([#194](https://github.com/Flagsmith/flagsmith-python-client/issues/194))
  ([ccced7f](https://github.com/Flagsmith/flagsmith-python-client/commit/ccced7f0f36dadba1a4d75d8aa363d23be1bfea8))

## [5.1.1](https://github.com/Flagsmith/flagsmith-python-client/compare/v5.1.0...v5.1.1) (2026-01-05)

### Bug Fixes

- use-typing-extension ([#188](https://github.com/Flagsmith/flagsmith-python-client/issues/188))
  ([a636536](https://github.com/Flagsmith/flagsmith-python-client/commit/a636536162f94589bd7337090dad493fb3745ef0))

## [5.1.0](https://github.com/Flagsmith/flagsmith-python-client/compare/v5.0.3...v5.1.0) (2026-01-05)

### Features

- added-trait-model-type ([#186](https://github.com/Flagsmith/flagsmith-python-client/issues/186))
  ([5c865ce](https://github.com/Flagsmith/flagsmith-python-client/commit/5c865cefd90d0ab8dc139e5d608809c3d03105a7))

### CI

- pre-commit autoupdate ([#180](https://github.com/Flagsmith/flagsmith-python-client/issues/180))
  ([cafb3e2](https://github.com/Flagsmith/flagsmith-python-client/commit/cafb3e209491afa66f9b84e6b8aeb81c2b220a07))
- pre-commit autoupdate ([#185](https://github.com/Flagsmith/flagsmith-python-client/issues/185))
  ([ef13716](https://github.com/Flagsmith/flagsmith-python-client/commit/ef13716013313ab5eaaaf4de3ca577707ea82a75))

### Other

- **deps:** bump urllib3 from 2.5.0 to 2.6.0 ([#184](https://github.com/Flagsmith/flagsmith-python-client/issues/184))
  ([efd43fd](https://github.com/Flagsmith/flagsmith-python-client/commit/efd43fd01d0b591ee3583a3ebf13846cc129f5e9))

## [5.0.3](https://github.com/Flagsmith/flagsmith-python-client/compare/v5.0.2...v5.0.3) (2025-11-25)

### Bug Fixes

- `get_environment_flags` includes segments in evaluation context
  ([#179](https://github.com/Flagsmith/flagsmith-python-client/issues/179))
  ([470c4e3](https://github.com/Flagsmith/flagsmith-python-client/commit/470c4e3e71be55795387ab023b4fe6f7623d6aec))

### Dependency Updates

- Bump `flagsmith-flag-engine` to 10.0.3 ([#182](https://github.com/Flagsmith/flagsmith-python-client/issues/182))
  ([cf54be5](https://github.com/Flagsmith/flagsmith-python-client/commit/cf54be555b3d3178cd1494e8fc775b0283ad1ee9))

### Other

- Standardize engine metadata ([#177](https://github.com/Flagsmith/flagsmith-python-client/issues/177))
  ([c0d57ec](https://github.com/Flagsmith/flagsmith-python-client/commit/c0d57ec4cd208b79908298e6cf9a3504e5d42fda))

## [5.0.2](https://github.com/Flagsmith/flagsmith-python-client/compare/v5.0.1...v5.0.2) (2025-10-30)

### Dependency Updates

- Bump `flagsmith-flag-engine` to 10.0.2 ([#173](https://github.com/Flagsmith/flagsmith-python-client/issues/173))
  ([9a0fc58](https://github.com/Flagsmith/flagsmith-python-client/commit/9a0fc58dc4e7eb590271a76e62a29078cf54b01b))

## [5.0.1](https://github.com/Flagsmith/flagsmith-python-client/compare/v5.0.0...v5.0.1) (2025-10-28)

### Bug Fixes

- TypeError: 'NoneType' object is not subscriptable (Python 3.11)
  ([#170](https://github.com/Flagsmith/flagsmith-python-client/issues/170))
  ([c20f543](https://github.com/Flagsmith/flagsmith-python-client/commit/c20f54385390677657edcafc8c38204c5197e736))
- ValueError: Invalid isoformat string on Python 3.10
  ([#168](https://github.com/Flagsmith/flagsmith-python-client/issues/168))
  ([29dee4d](https://github.com/Flagsmith/flagsmith-python-client/commit/29dee4de219754ec9874e2db39287f065b2dc166))

### Dependency Updates

- Bump `flagsmith-flag-engine` to 10.0.1 ([#171](https://github.com/Flagsmith/flagsmith-python-client/issues/171))
  ([ab093bd](https://github.com/Flagsmith/flagsmith-python-client/commit/ab093bd71bf870461a153864eb2b9ea08533f852))

## [5.0.0](https://github.com/Flagsmith/flagsmith-python-client/compare/v4.0.1...v5.0.0) (2025-10-24)

### ⚠ BREAKING CHANGES

- Restore v3 `OfflineHandler` interface ([#162](https://github.com/Flagsmith/flagsmith-python-client/issues/162))

### Features

- Restore v3 `OfflineHandler` interface ([#162](https://github.com/Flagsmith/flagsmith-python-client/issues/162))
  ([374e292](https://github.com/Flagsmith/flagsmith-python-client/commit/374e29293aca44eafadda672907d9b701b8414fc))
- Support feature metadata ([#163](https://github.com/Flagsmith/flagsmith-python-client/issues/163))
  ([1bbbdf8](https://github.com/Flagsmith/flagsmith-python-client/commit/1bbbdf8d98054ea4317a1ba3bd95f437a7edbf0e))
- Support variant priority ([#161](https://github.com/Flagsmith/flagsmith-python-client/issues/161))
  ([4f84044](https://github.com/Flagsmith/flagsmith-python-client/commit/4f84044ea87a9d284f6731ff4cfe4835d5f99fa4))

### Bug Fixes

- `get_identity_segments` tries to return identity override segments
  ([#159](https://github.com/Flagsmith/flagsmith-python-client/issues/159))
  ([68d44a1](https://github.com/Flagsmith/flagsmith-python-client/commit/68d44a15feae75905d08103ff8dba53c605377fd))

### CI

- pre-commit autoupdate ([#158](https://github.com/Flagsmith/flagsmith-python-client/issues/158))
  ([e2fe6eb](https://github.com/Flagsmith/flagsmith-python-client/commit/e2fe6eb01ba61a2477d54e75abc636c00c7f1e10))

### Dependency Updates

- Bump `flagsmith-flag-engine` to 10.0.0 ([#165](https://github.com/Flagsmith/flagsmith-python-client/issues/165))
  ([68c40b5](https://github.com/Flagsmith/flagsmith-python-client/commit/68c40b554d4cbc9d7e3b5e31f7238de253648db1))
- bump urllib3 from 2.2.3 to 2.5.0 ([#157](https://github.com/Flagsmith/flagsmith-python-client/issues/157))
  ([5de9650](https://github.com/Flagsmith/flagsmith-python-client/commit/5de965027d94cd4cd62178615c7e6d14c5340b70))

## [4.0.1](https://github.com/Flagsmith/flagsmith-python-client/compare/v4.0.0...v4.0.1) (2025-09-19)

### Bug Fixes

- Environment name not mapped to evaluation context
  ([#153](https://github.com/Flagsmith/flagsmith-python-client/issues/153))
  ([3fcae7c](https://github.com/Flagsmith/flagsmith-python-client/commit/3fcae7c13fb36428ad8137195916f102e39e9453))
- Feature state `django_id` fields are not handled
  ([#156](https://github.com/Flagsmith/flagsmith-python-client/issues/156))
  ([860b630](https://github.com/Flagsmith/flagsmith-python-client/commit/860b6303cb310166d4bc740fcd8213f4c92164dd))

## [4.0.0](https://github.com/Flagsmith/flagsmith-python-client/compare/v3.10.1...v4.0.0) (2025-09-02)

### ⚠ BREAKING CHANGES

- Engine V7 compatibility ([#150](https://github.com/Flagsmith/flagsmith-python-client/issues/150))

### Features

- Engine V7 compatibility ([#150](https://github.com/Flagsmith/flagsmith-python-client/issues/150))
  ([5ecb078](https://github.com/Flagsmith/flagsmith-python-client/commit/5ecb0788b6c2903826210e0c453d68769220d250))
- Standardised `User-Agent` ([#152](https://github.com/Flagsmith/flagsmith-python-client/issues/152))
  ([a0e96c9](https://github.com/Flagsmith/flagsmith-python-client/commit/a0e96c907f3401eb9fd801af05400e4ce92f8feb))

### Other

- Add `CODEOWNERS` ([#148](https://github.com/Flagsmith/flagsmith-python-client/issues/148))
  ([a55a921](https://github.com/Flagsmith/flagsmith-python-client/commit/a55a92136699af06390a6570850d45464dcad7aa))

## [3.10.1](https://github.com/Flagsmith/flagsmith-python-client/compare/v3.10.0...v3.10.1) (2025-08-21)

### CI

- pre-commit autoupdate ([#137](https://github.com/Flagsmith/flagsmith-python-client/issues/137))
  ([0372818](https://github.com/Flagsmith/flagsmith-python-client/commit/0372818c9717021c583b561816f54d62eb8be88e))

### Other

- replacing-deprecated-methods ([#143](https://github.com/Flagsmith/flagsmith-python-client/issues/143))
  ([03715ab](https://github.com/Flagsmith/flagsmith-python-client/commit/03715abc403eeface2bd4d3d472b6da97d7d0e77))

## [3.10.0](https://github.com/Flagsmith/flagsmith-python-client/compare/v3.9.2...v3.10.0) (2025-08-06)

### Features

- Support SDK metrics ([#136](https://github.com/Flagsmith/flagsmith-python-client/issues/136))
  ([441c46a](https://github.com/Flagsmith/flagsmith-python-client/commit/441c46a0ae72f1ecb8d6e0b4b82f24706c34f942))

### Other

- bump-flagsmith-engine-version ([#139](https://github.com/Flagsmith/flagsmith-python-client/issues/139))
  ([2cd2435](https://github.com/Flagsmith/flagsmith-python-client/commit/2cd2435d4f3872ea399ebeacadaee8c943707a1a))

## [3.9.2](https://github.com/Flagsmith/flagsmith-python-client/compare/v3.9.1...v3.9.2) (2025-07-08)

### CI

- pre-commit autoupdate ([#128](https://github.com/Flagsmith/flagsmith-python-client/issues/128))
  ([62c55a9](https://github.com/Flagsmith/flagsmith-python-client/commit/62c55a996c5b3929ff1a710b95d1289482d85cd3))

### Docs

- removing hero image from SDK readme ([#131](https://github.com/Flagsmith/flagsmith-python-client/issues/131))
  ([80af1d8](https://github.com/Flagsmith/flagsmith-python-client/commit/80af1d8d4cc848029963d1f5fc55fe1e0feced0e))

### Other

- **actions:** Move project id to a var ([#126](https://github.com/Flagsmith/flagsmith-python-client/issues/126))
  ([3bd7943](https://github.com/Flagsmith/flagsmith-python-client/commit/3bd7943439e880b270d7c1303f1606c9504cf402))
- Add workflow to add new issues to engineering project
  ([#124](https://github.com/Flagsmith/flagsmith-python-client/issues/124))
  ([b67f9a6](https://github.com/Flagsmith/flagsmith-python-client/commit/b67f9a6c13467c12b476093362a8606b978f7456))
- **ci:** show all sections in release please config
  ([#132](https://github.com/Flagsmith/flagsmith-python-client/issues/132))
  ([e684919](https://github.com/Flagsmith/flagsmith-python-client/commit/e684919ba7a8ab93de0fc8b7214d1e8abe664157))
- **deps:** bump requests from 2.32.3 to 2.32.4
  ([#129](https://github.com/Flagsmith/flagsmith-python-client/issues/129))
  ([3019636](https://github.com/Flagsmith/flagsmith-python-client/commit/30196369bcfb55647f1456daee9e4f6da49963a7))
- **deps:** update flagsmith-flag-engine ([#133](https://github.com/Flagsmith/flagsmith-python-client/issues/133))
  ([bfcd454](https://github.com/Flagsmith/flagsmith-python-client/commit/bfcd454851a2b7b772e7937b94ccf4b1cdaba401))

## [3.9.1](https://github.com/Flagsmith/flagsmith-python-client/compare/v3.9.0...v3.9.1) (2025-04-29)

### Bug Fixes

- Fix HTTP requests not timing out
  ([7d61a47](https://github.com/Flagsmith/flagsmith-python-client/commit/7d61a47d0e7ec500b77bec15403f655a159e01fa))

## [3.9.0](https://github.com/Flagsmith/flagsmith-python-client/compare/v3.8.0...v3.9.0) (2025-04-01)

### Features

- Add utility functions for webhooks
  ([3d8df11](https://github.com/Flagsmith/flagsmith-python-client/commit/3d8df11ddf4656c5f20c0f558e1d7a3af412b960))

## [3.8.0](https://github.com/Flagsmith/flagsmith-python-client/compare/v3.7.0...v3.8.0) (2024-08-12)

### Features

- Support transient identities and traits ([#93](https://github.com/Flagsmith/flagsmith-python-client/issues/93))
  ([0a11db5](https://github.com/Flagsmith/flagsmith-python-client/commit/0a11db5a1010c177856716e6b90292651fa5889b))

### Bug Fixes

- Flaky `test_offline_mode__local_evaluation__correct_fallback`
  ([#103](https://github.com/Flagsmith/flagsmith-python-client/issues/103))
  ([a2136d7](https://github.com/Flagsmith/flagsmith-python-client/commit/a2136d7cb73e819da8a7a08ab98a3c7bfaa52df9))
- Offline handler not used as fallback for local evaluation mode during init
  ([#100](https://github.com/Flagsmith/flagsmith-python-client/issues/100))
  ([6f6d595](https://github.com/Flagsmith/flagsmith-python-client/commit/6f6d5950bc3a6befd953dc1a24ef497a4a018c7b))
- Package version not bumped during automatic release
  ([#102](https://github.com/Flagsmith/flagsmith-python-client/issues/102))
  ([840bc0e](https://github.com/Flagsmith/flagsmith-python-client/commit/840bc0e33803a66af2342ec7ff0053744ada603d))

## [v3.7.0](https://github.com/Flagsmith/flagsmith-python-client/releases/tag/v3.7.0) - 17 Jul 2024

### What's Changed

- Bump black from 23.12.1 to 24.3.0 by [@dependabot](https://github.com/dependabot) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/81
- chore: update github actions by [@dabeeeenster](https://github.com/dabeeeenster) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/82
- Remove pytz and replace usage with core python modules by [@MerijnBol](https://github.com/MerijnBol) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/80
- docs: misc README improvements by [@rolodato](https://github.com/rolodato) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/84
- Bump idna from 3.6 to 3.7 by [@dependabot](https://github.com/dependabot) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/83
- Bump requests from 2.31.0 to 2.32.0 by [@dependabot](https://github.com/dependabot) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/85
- Bump urllib3 from 2.2.1 to 2.2.2 by [@dependabot](https://github.com/dependabot) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/87
- Bump certifi from 2024.2.2 to 2024.7.4 by [@dependabot](https://github.com/dependabot) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/89
- Bump setuptools from 69.1.1 to 70.0.0 by [@dependabot](https://github.com/dependabot) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/90
- fix: Add a custom exception for invalid features by [@tushar5526](https://github.com/tushar5526) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/86
- chore: Bump package, fix README by [@khvn26](https://github.com/khvn26) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/92

### New Contributors

- [@MerijnBol](https://github.com/MerijnBol) made their first contribution in
  https://github.com/Flagsmith/flagsmith-python-client/pull/80
- [@rolodato](https://github.com/rolodato) made their first contribution in
  https://github.com/Flagsmith/flagsmith-python-client/pull/84

**Full Changelog**: https://github.com/Flagsmith/flagsmith-python-client/compare/v3.6.0...v3.7.0

[Changes][v3.7.0]

<a name="v3.6.0"></a>

## [v3.6.0](https://github.com/Flagsmith/flagsmith-python-client/releases/tag/v3.6.0) - 14 Mar 2024

### What's Changed

- [##61](https://github.com/Flagsmith/flagsmith-python-client/issues/61) SSE streaming manager by
  [@bne](https://github.com/bne) in https://github.com/Flagsmith/flagsmith-python-client/pull/73
- chore: remove examples by [@dabeeeenster](https://github.com/dabeeeenster) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/75
- feat: Add identity overrides to local evaluation mode by [@khvn26](https://github.com/khvn26) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/72
- feat: strict typing by [@tushar5526](https://github.com/tushar5526) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/70 and
  https://github.com/Flagsmith/flagsmith-python-client/pull/71
- ci: run pytest on push to main by [@matthewelwell](https://github.com/matthewelwell) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/78
- fix: Set the environment for local evaluation mode on init by [@zachaysan](https://github.com/zachaysan) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/76
- chore: version bump to 3.6.0 by [@matthewelwell](https://github.com/matthewelwell) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/79

### New Contributors

- [@tushar5526](https://github.com/tushar5526) made their first contribution in
  https://github.com/Flagsmith/flagsmith-python-client/pull/71
- [@bne](https://github.com/bne) made their first contribution in
  https://github.com/Flagsmith/flagsmith-python-client/pull/73
- [@zachaysan](https://github.com/zachaysan) made their first contribution in
  https://github.com/Flagsmith/flagsmith-python-client/pull/76

**Full Changelog**: https://github.com/Flagsmith/flagsmith-python-client/compare/v3.5.0...v3.6.0

[Changes][v3.6.0]

<a name="v3.5.0"></a>

## [Version 3.5.0 (v3.5.0)](https://github.com/Flagsmith/flagsmith-python-client/releases/tag/v3.5.0) - 23 Nov 2023

### Compatibility Notes

Flagsmith Python SDK 3.5.0 brings the new version of Flagsmith engine that depends on Pydantic V2. If you're still using
Pydantic V1 in your project, consider doing one of the following:

- Change your `pydantic` imports to `pydantic.v1`.
- Use the [bump-pydantic](https://github.com/pydantic/bump-pydantic) tool to migrate your code semi-automatically.

Refer to the [Pydantic V2 migration guide](https://docs.pydantic.dev/latest/migration/) for more info.

### What's Changed

- Bump `flagsmith-flag-engine` to 5.0.0 by [@khvn26](https://github.com/khvn26) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/69
- Ensure polling thread is resilient to errors and exceptions by [@goncalossilva](https://github.com/goncalossilva) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/60
- Bump certifi from 2023.5.7 to 2023.7.22 by [@dependabot](https://github.com/dependabot) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/56
- Bump urllib3 from 2.0.4 to 2.0.7 by [@dependabot](https://github.com/dependabot) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/64

### New Contributors

- [@goncalossilva](https://github.com/goncalossilva) made their first contribution in
  https://github.com/Flagsmith/flagsmith-python-client/pull/60

**Full Changelog**: https://github.com/Flagsmith/flagsmith-python-client/compare/v3.4.0...v3.5.0

[Changes][v3.5.0]

<a name="v3.4.0"></a>

## [Version 3.4.0 (v3.4.0)](https://github.com/Flagsmith/flagsmith-python-client/releases/tag/v3.4.0) - 31 Jul 2023

### What's Changed

- Implementation of offline mode (single client class) by [@matthewelwell](https://github.com/matthewelwell) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/50

**Full Changelog**: https://github.com/Flagsmith/flagsmith-python-client/compare/v3.3.0...v3.4.0

[Changes][v3.4.0]

<a name="v3.3.0"></a>

## [Version 3.3.0 (v3.3.0)](https://github.com/Flagsmith/flagsmith-python-client/releases/tag/v3.3.0) - 27 Jul 2023

### What's Changed

- Update flag-engine by [@matthewelwell](https://github.com/matthewelwell) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/49

### New Contributors

- [@khvn26](https://github.com/khvn26) made their first contribution in
  https://github.com/Flagsmith/flagsmith-python-client/pull/52

**Full Changelog**: https://github.com/Flagsmith/flagsmith-python-client/compare/v3.2.2...v3.3.0

[Changes][v3.3.0]

<a name="v3.2.2"></a>

## [Version 3.2.2 (v3.2.2)](https://github.com/Flagsmith/flagsmith-python-client/releases/tag/v3.2.2) - 07 Jul 2023

### What's Changed

- Use daemon argument to ensure that polling manager is killed by [@matthewelwell](https://github.com/matthewelwell) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/47

**Full Changelog**: https://github.com/Flagsmith/flagsmith-python-client/compare/v3.2.1...v3.2.2

[Changes][v3.2.2]

<a name="v3.2.1"></a>

## [Version 3.2.1 (v3.2.1)](https://github.com/Flagsmith/flagsmith-python-client/releases/tag/v3.2.1) - 19 May 2023

### What's Changed

- Bump flask from 2.0.2 to 2.2.5 in /example by [@dependabot](https://github.com/dependabot) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/44
- Bump certifi from 2021.10.8 to 2022.12.7 by [@dependabot](https://github.com/dependabot) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/36
- improvement/general-housekeeping by [@dabeeeenster](https://github.com/dabeeeenster) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/43
- chore/bump-version by [@dabeeeenster](https://github.com/dabeeeenster) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/45

### New Contributors

- [@dependabot](https://github.com/dependabot) made their first contribution in
  https://github.com/Flagsmith/flagsmith-python-client/pull/44

**Full Changelog**: https://github.com/Flagsmith/flagsmith-python-client/compare/v3.2.0...v3.2.1

[Changes][v3.2.1]

<a name="v3.2.0"></a>

## [Version 3.2.0 (v3.2.0)](https://github.com/Flagsmith/flagsmith-python-client/releases/tag/v3.2.0) - 13 Jan 2023

### What's Changed

- Add proxies option to Flagsmith by [@matthewelwell](https://github.com/matthewelwell) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/39
- Release 3.2.0 by [@matthewelwell](https://github.com/matthewelwell) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/38

**Full Changelog**: https://github.com/Flagsmith/flagsmith-python-client/compare/v3.1.0...v3.2.0

[Changes][v3.2.0]

<a name="v3.1.0"></a>

## [Version 3.1.0 (v3.1.0)](https://github.com/Flagsmith/flagsmith-python-client/releases/tag/v3.1.0) - 01 Nov 2022

### What's Changed

- Upgrade engine (2.3.0) by [@matthewelwell](https://github.com/matthewelwell) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/34
- Release 3.1.0 by [@matthewelwell](https://github.com/matthewelwell) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/33

**Full Changelog**: https://github.com/Flagsmith/flagsmith-python-client/compare/v3.0.1...v3.1.0

[Changes][v3.1.0]

<a name="v3.0.1"></a>

## [Version 3.0.1 (v3.0.1)](https://github.com/Flagsmith/flagsmith-python-client/releases/tag/v3.0.1) - 13 Jul 2022

### What's Changed

- Use feature name instead of feature id by [@matthewelwell](https://github.com/matthewelwell) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/29
- Release 3.0.1 by [@matthewelwell](https://github.com/matthewelwell) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/30

**Full Changelog**: https://github.com/Flagsmith/flagsmith-python-client/compare/v3.0.0...v3.0.1

[Changes][v3.0.1]

<a name="v3.0.0"></a>

## [Version 3.0.0 (v3.0.0)](https://github.com/Flagsmith/flagsmith-python-client/releases/tag/v3.0.0) - 07 Jun 2022

### What's Changed

- Feature/rewrite for client side eval by [@matthewelwell](https://github.com/matthewelwell) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/17
- Refactor default flag logic by [@matthewelwell](https://github.com/matthewelwell) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/22
- Expose segments by [@matthewelwell](https://github.com/matthewelwell) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/24
- Prevent initialisation with local evaluation without server key by [@matthewelwell](https://github.com/matthewelwell)
  in https://github.com/Flagsmith/flagsmith-python-client/pull/25
- Update default url to point to edge by [@matthewelwell](https://github.com/matthewelwell) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/27
- Release 3.0.0 by [@matthewelwell](https://github.com/matthewelwell) in
  https://github.com/Flagsmith/flagsmith-python-client/pull/16

**Full Changelog**: https://github.com/Flagsmith/flagsmith-python-client/compare/v1.0.1...v3.0.0

[Changes][v3.0.0]

<a name="v3.0.0-alpha.2"></a>

## [Version 3.0.0 alpha 2 (v3.0.0-alpha.2)](https://github.com/Flagsmith/flagsmith-python-client/releases/tag/v3.0.0-alpha.2) - 30 May 2022

[Changes][v3.0.0-alpha.2]

<a name="v3.0.0-alpha.1"></a>

## [Version 3.0.0 - Alpha 1 (v3.0.0-alpha.1)](https://github.com/Flagsmith/flagsmith-python-client/releases/tag/v3.0.0-alpha.1) - 17 May 2022

First alpha release of v3.0.0

[Changes][v3.0.0-alpha.1]

[v3.7.0]: https://github.com/Flagsmith/flagsmith-python-client/compare/v3.6.0...v3.7.0
[v3.6.0]: https://github.com/Flagsmith/flagsmith-python-client/compare/v3.5.0...v3.6.0
[v3.5.0]: https://github.com/Flagsmith/flagsmith-python-client/compare/v3.4.0...v3.5.0
[v3.4.0]: https://github.com/Flagsmith/flagsmith-python-client/compare/v3.3.0...v3.4.0
[v3.3.0]: https://github.com/Flagsmith/flagsmith-python-client/compare/v3.2.2...v3.3.0
[v3.2.2]: https://github.com/Flagsmith/flagsmith-python-client/compare/v3.2.1...v3.2.2
[v3.2.1]: https://github.com/Flagsmith/flagsmith-python-client/compare/v3.2.0...v3.2.1
[v3.2.0]: https://github.com/Flagsmith/flagsmith-python-client/compare/v3.1.0...v3.2.0
[v3.1.0]: https://github.com/Flagsmith/flagsmith-python-client/compare/v3.0.1...v3.1.0
[v3.0.1]: https://github.com/Flagsmith/flagsmith-python-client/compare/v3.0.0...v3.0.1
[v3.0.0]: https://github.com/Flagsmith/flagsmith-python-client/compare/v3.0.0-alpha.2...v3.0.0
[v3.0.0-alpha.2]: https://github.com/Flagsmith/flagsmith-python-client/compare/v3.0.0-alpha.1...v3.0.0-alpha.2
[v3.0.0-alpha.1]: https://github.com/Flagsmith/flagsmith-python-client/tree/v3.0.0-alpha.1

<!-- Generated by https://github.com/rhysd/changelog-from-release v3.7.2 -->
