"""Re-read saved outputs and repeat validation in the saved dedup TF-IDF space."""
import argparse
import json
from pathlib import Path

import numpy as np

from prepare_cail import validate, vectorizer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    options = parser.parse_args()
    report = json.loads((options.output / "data_report.json").read_text(encoding="utf-8"))
    if report["status"] != "success":
        raise SystemExit("Preparation did not succeed; inspect data_report.json")
    args = argparse.Namespace(**report["parameters"])
    vec = None
    if (options.output / "dedup_tfidf.json").exists():
        saved = json.loads((options.output / "dedup_tfidf.json").read_text(encoding="utf-8"))
        vec = vectorizer(args)
        vec.set_params(vocabulary=saved["vocabulary"])
        vec.fit(["初始化验证空间"])
        vec.idf_ = np.asarray(saved["idf"], dtype=np.float32)
    print(json.dumps(validate(options.output, args, vec), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
