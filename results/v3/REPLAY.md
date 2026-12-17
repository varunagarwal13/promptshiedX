# Replay the Phase 3 evaluation

From the repository root on the original workstation, run:

```powershell
..\.psx2-env\Scripts\python.exe -B -m psx3.replay
```

Replay checks the two historical catalogs and the Phase 3 catalog, verifies the Ed25519 signature chain and regenerates the tables, figures, statistics and Markdown report in a temporary directory. It compares each regenerated file with the committed version by SHA-256. It makes zero model calls and does not require a GPU. Use `--verify-only` for the integrity checks alone or `--deep` to repeat both development overlap searches on the retained data.

A checkout without the local source bytes or weights can use `--portable`. That mode verifies the published commitments and replays the derived results. Verification of local source, checkpoint and staging bytes requires the original workspace. The raw score and label ledgers in this checkout contain identifiers, scores and structural metadata. Their commitments and the data access constraints are described in the evaluation report.

The original interpreter is Python 3.11.7. The statistical path uses NumPy 2.3.5, SciPy 1.16.3, RapidFuzz 3.14.3, Cryptography 51.0.1 and rfc8785 0.1.4. PyArrow 23.0.1, PyMuPDF 1.27.2 and lxml 6.0.2 are used for optional local verification. The complete original environment appears in [Phase 2's lock](../../reports/v2/environment.lock.txt). Use the same Python/zlib and ReportLab 4.4.10 for byte-identical gzip and PDF outputs. The replay automatically finds the bundled ReportLab interpreter on this workstation. Set `PSX_REPORT_PYTHON` to the path of an interpreter with that ReportLab version for other installations.

The immutable score journal is covered by the catalog. Treat the comparison as a read-only study under the [registered protocol](REGISTRATION.md). The archived inputs require no network requests for reproduction.
