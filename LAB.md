# CI runner lab

This repo is a copy of [ripgrep 14.1.1](https://github.com/BurntSushi/ripgrep) (MIT/Unlicense) used as a realistic Rust CI job to compare GitHub-hosted runners with self-hosted runners on DigitalOcean Droplets.

Write-up: https://dev.to/remdore/moving-a-ci-job-off-githubs-runners-and-onto-droplets-152l

- `.github/workflows/ci.yml` - the job: release build + full test suite with PCRE2. Inputs pick the runner label, `actions/cache`, `actions/checkout`'s `clean`, and a one-file edit to simulate a commit.
- `rust-toolchain.toml` - pinned to 1.88; newer cargo's build-dir layout breaks ripgrep 14.1.1's integration tests.
- `lab/collect.py` - reads queue time, job time and build/test seconds for every run from the GitHub API.
- `lab/ephemeral.py` + `lab/userdata.tpl` - one job on a throwaway Droplet: single-use JIT runner config, Droplet created with it in user data, deleted when the run completes.
- `lab/results_*.jsonl` - the raw measurements behind the post.

No runners are registered on this repo any more. Don't attach a self-hosted runner to a public repo: anyone can open a pull request that runs on it.
