"""Read every JSON artifact and export a few deterministic query/reference examples."""
import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    files = {}
    cache = {}
    for path in sorted(args.output.iterdir()):
        if path.suffix == ".jsonl":
            rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
            files[path.name] = len(rows)
            cache[path.stem] = rows
        elif path.suffix == ".json":
            json.loads(path.read_text(encoding="utf-8"))
            files[path.name] = "valid_json"
    refs = {r["case_id"]:r for r in cache["reference_pool"]}
    examples = []
    for split, count in (("dev",2),("test",1)):
        labels = {r["case_id"]:r for r in cache[split+"_labels"]}
        matches = {r["case_id"]:r for r in cache[split+"_references"]}
        for query in cache[split+"_inputs"][:count]:
            examples.append({"split":split, "query":query, "query_labels_for_audit_only":labels[query["case_id"]],
                             "references":[{**match,"reference":refs[match["reference_id"]]} for match in matches[query["case_id"]]["references"]]})
    result = {"all_json_artifacts_readable":True,"artifact_counts":files,"examples":examples}
    destination = args.output/"sample_review.json"
    destination.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
