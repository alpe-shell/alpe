# Contributing to alpe

Base focused changes on `main` and open a pull request. Write in English or German.

## Report a problem

Open an [issue](https://github.com/alpe-shell/alpe/issues). Check the [known limitations](docs/bekannte-grenzen.md#english) first. Include the output of `alpe version`, your environment, the steps, the expected result and what happened. For visual issues include the viewport, text scale, theme and input method. Use invented data and crop unrelated content. Follow [SECURITY.md](SECURITY.md) for sensitive reports.

## Propose a change

Keep one behaviour per patch. Explain how to reproduce the old behaviour and add a focused regression test. For QML, check keyboard navigation, focus after resizing, light and dark colours and large text. A component test cannot establish that the whole desktop works.

The source tree contains Go tests in [core](core/) and JavaScript tests in [shell/tests](shell/tests/). For example, with Node.js 26 at the repository root, run `node --test shell/tests/dgop-disk-mounts.test.mjs`. Use isolated fixtures for device and service interactions.

## Public contributions

Use a public-safe identity you are entitled to use. Inspect authors, committers, messages, trailers and every intermediate revision. Keep personal account details, host names, private paths, profiles, logs and identifying image metadata out of submissions. Do not remove required third-party credits. Include source and redistribution terms for each asset.

Review [LICENSE](LICENSE) and [NOTICE](NOTICE). Distribution of the project artwork does not grant an additional artwork licence.
