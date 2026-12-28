# Releasing a stable version

Every version published to `stable` has its README visuals checked first. `release.test` (in [`pilotage.json`](../pilotage.json)) refuses to publish until that is recorded.

Before preparing or publishing a milestone:

1. Compare each image and the GIF in [`docs/img/`](img) with the page of the version to publish. Also look for a new feature that needs its own visual.
2. Retake what no longer matches: the real page, desktop only, on a throwaway Hermes home with fictional data. Point every store at that home and check the resolved paths before writing anything. Look at each result before committing it.
3. Write the version from `plugin.yaml` into [`docs/img/VERSION`](img/VERSION) and into the version badge of the README, also when no image changed.
4. Commit and push, then publish that commit (`pilotage draft … --commit <sha>` if the milestone was prepared on an earlier one).

```sh
python tests/check_release_visuals.py
```

The check only compares version numbers: it cannot tell whether an image is out of date, so step 1 is yours.
