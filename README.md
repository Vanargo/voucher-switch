# Voucher Switch

[Русская версия](README.ru.md) · [Interactive results](examples/lazada.html) · [All 63 comparisons](examples/results.csv) · [Study design](docs/study.md)

**Should a store change who gets a voucher if the number of offers stays fixed?** One rule (P) selects people most likely to respond with a voucher. Another (U) selects the largest predicted change between receiving a voucher and going without one. R gives the expected result of random selection at the same budget.

With 18,166 offers the lists would replace **8,197 recipients**. Under the primary assumption the estimated change is **−1.49 responses per 10,000 test records**. The interval spans −12.44 to +9.45. Neither rule has a demonstrated advantage at this budget. The [full results](docs/results.md) explain why the comparison remains conditional. These are archival estimates, with no live campaign, purchase or profit claim.

## Explore offline

Download [the summary](examples/lazada.html) and open it in a browser. Switch language, inspect the range around zero and filter the tables by scenario of interest. For a known-answer example open [the synthetic report](examples/demo/report.html). Neither page requires a server. Detailed real-data groups remain local.

Run the commands below from the repository root in PowerShell. Tested with Windows x64, Python 3.12.0 and [these versions](requirements.txt). The initial install requires package access. Once installed, the demo needs neither a network nor an archive.

```powershell
py -3.12 -m venv .venv
$p = ".\.venv\Scripts\python.exe"
& $p -m pip install -r requirements.txt
& $p -m pip check
& $p -m unittest discover -s tests -v
& $p -m voucher_switch demo --out runs/demo
& $p -m voucher_switch verify --run runs/demo
```

Open `runs/demo/report.html`. Four offers produce two replacements. The apparent difference of 5,000 per 10,000 is based on eight artificial observations. There are too few informative events to pick a winner. [Manual values and acceptance criteria](docs/design.md#L29).

## Reproduce the study

Download the original ZIP from the [authors' dataset page](https://github.com/kailiang-zhong/DESCN/tree/main/data/Lazada_dataset) into `data/lzd_data_public.zip`. Keep it zipped alongside its [license](https://github.com/kailiang-zhong/DESCN/blob/main/data/Lazada_dataset/LICENSE). Use a clean Git clone with local commit identity configured. Every output directory must be new. Stop if a command fails. Do not evaluate until the checksums have been committed locally or preserved in an immutable copy. The program checks the supplied seal. The timing of this action remains the operator's responsibility.

```powershell
$p = ".\.venv\Scripts\python.exe"
$zip = "data\lzd_data_public.zip"
& $p -m voucher_switch check --archive $zip --out runs/check
& $p -m voucher_switch rank --archive $zip --out runs/rank
& $p tools/seal.py runs/rank my-freeze.json
git add -- my-freeze.json
git commit --only -m "Record ranking before comparison" -- my-freeze.json
& $p -m voucher_switch evaluate --archive $zip --rank runs/rank --plan --seal my-freeze.json --out runs/plan
& $p -m voucher_switch verify --run runs/plan
& $p -m voucher_switch.export runs/plan runs/summary.html
& $p -m voucher_switch evaluate --archive $zip --rank runs/rank --coupons 5000 --out runs/custom
```

- **check** validates the archive and both tables against the [data contract](docs/study.md#data-contract). Read `audit.json` and the local LICENSE.
- **rank** repeats validation, then prepares both model pairs and the reduced population. Keep `scores.csv` private. Compare its SHA-256 with the scores field in [the reference record](docs/freeze-1.1.json). Your run manifest varies with time and machine.
- **evaluate** accepts either the full plan or one integer budget from 0 to 181669. A custom run is exploratory even at the primary count. The HTML, results and group counts share a run manifest. [Output schema](docs/results.md#files).
- **verify** reads a completed demo or evaluation without retraining. It reconstructs the estimates using separate arithmetic on grouped counts. Successful verification does not authenticate the original operator, validate the assumptions or replace an external review.
- **export** writes a standalone copy of a verified full study without the detailed cell counts. Keep individual records and raw scores out of source control.

Exit 0 includes valid inconclusive results. On 2 check arguments, archive and unused destination. On 3 restore original files and check the recorded versions. On 4 check available memory, disk and model convergence. Preserve unfinished folders marked INCOMPLETE. Repeat from the last verified step using a new destination. [Runtime decisions and limits](docs/decisions.md).

## Evidence

[Research, assumptions and equations](docs/study.md) · [Original protocol](docs/protocol.md) · [Release changes](docs/revision.md) · [Checks and findings](docs/results.md) · [Tests](tests)

Data credit goes to [Zhong et al., KDD 2022](https://arxiv.org/abs/2207.09920v3). The public archive and individual predictions are excluded. The archive license applies separately to its contents.

## License

The original Voucher Switch code is available under the [MIT License](LICENSE). The [Lazada dataset license](https://github.com/kailiang-zhong/DESCN/blob/main/data/Lazada_dataset/LICENSE) governs the separate data archive.
