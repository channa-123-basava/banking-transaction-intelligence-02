# Demo Sample Reference Directory (`demo/data/sample/`)

The default end-to-end demonstration (`python demo/run_demo.py`) executes directly on the canonical hackathon datasets stored in `Data/Raw/` (`320` customers, `420` accounts, `12` branches, `1,503` transactions) and validates parity against `final_handover/`.

Isolated synthetic edge-case datasets for unit and rule testing are intentionally kept separate in `data/test_fixtures/` so synthetic test rows never mix with the primary hackathon datasets.
