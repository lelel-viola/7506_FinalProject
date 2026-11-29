"""Bounded, CPU-only CAIL2018 preparation. See README.md for methodology."""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import math
import random
import re
import sys
import time
import unicodedata
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import scipy
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer

OFFICIAL_URL = "https://cail.oss-cn-qingdao.aliyuncs.com/CAIL2018_ALL_DATA.zip"
BINS = ((1, 6), (7, 12), (13, 36), (37, 60), (61, 120))


def normalized(text):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", text))


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def accusation(text):
    text = unicodedata.normalize("NFKC", text).strip()
    return text[:-1] if text.endswith("罪") else text


def log(message):
    print(time.strftime("%H:%M:%S"), message, flush=True)


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def write_jsonl(path, rows):
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")


def term_bin(months):
    for lo, hi in BINS:
        if lo <= months <= hi:
            return f"{lo}-{hi}"
    return "outside_standard_bins"


def distribution(rows):
    result = {f"{lo}-{hi}": 0 for lo, hi in BINS}
    result.update(Counter(term_bin(r["imprisonment"]) for r in rows))
    return result


def leakage(fact):
    """Conservative rules: historical convictions remain, ambiguous text is quarantined."""
    findings = []
    for sentence in re.split(r"[。！？\n]", unicodedata.normalize("NFKC", fact)):
        matches = list(re.finditer(r"判处|判决如下|决定执行|(?<!判)处以?有期徒刑|(?<!判)处以?拘役|(?<!判)处以?管制|量刑建议|建议判(?:处)?", sentence))
        previous_end = 0
        for match in matches:
            prefix = sentence[max(previous_end, match.start() - 100):match.start()]
            tail = sentence[match.start():match.start() + 100]
            dated = bool(re.search(r"(?:19|20)\d{2}年", prefix))
            history_cue = bool(re.search(r"另查明|还查明|前科|刑事判决书|刑满释放|原判", prefix + tail))
            historic = bool(re.search(r"曾|前因", prefix)) or (dated and history_cue)
            explicit_current = bool(re.search(r"判决如下|本案|本次|本院判|现判|应判|决定执行|应当|应予|建议|请求|提请", prefix + tail[:4]))
            # Do not treat a past-conviction clause as permission for a later current judgment.
            if historic and not explicit_current and not re.search(r"[;；]", prefix):
                status = "historical_sentence"
            elif re.search(r"判决如下|决定执行|(?:判处|处以?)(?:被告人.{0,20})?(?:有期徒刑|拘役|管制|死刑|无期徒刑)", tail) and not re.search(r"建议|请求|指控|应当", prefix[-25:] + tail[:4]):
                status = "current_judgment_leakage"
            else:
                status = "uncertain_sentence_review"
            findings.append({"status": status, "excerpt": sentence[max(0,match.start()-150):match.start()+350]})
            previous_end = match.end()
    if any(f["status"] == "current_judgment_leakage" for f in findings):
        return "current_judgment_leakage", findings
    if any(f["status"] == "uncertain_sentence_review" for f in findings):
        return "uncertain_sentence_review", findings
    return None, findings


def filter_record(obj, args):
    if not isinstance(obj, dict):
        return "invalid_record", None, []
    fact, meta = obj.get("fact"), obj.get("meta")
    if not isinstance(fact, str) or not fact.strip():
        return "invalid_fact", None, []
    if not isinstance(meta, dict):
        return "invalid_meta", None, []
    labels = meta.get("accusation")
    if not isinstance(labels, list) or not labels or any(not isinstance(x, str) or not x.strip() for x in labels):
        return "invalid_accusation", None, []
    if {accusation(x) for x in labels} != {accusation(args.target)}:
        return "not_single_target_accusation", None, []
    if "criminals" not in meta:
        return "missing_criminals", None, []
    criminals = meta["criminals"]
    if not isinstance(criminals, list) or len(criminals) != 1 or not isinstance(criminals[0], str) or not criminals[0].strip():
        return "not_one_valid_defendant", None, []
    term = meta.get("term_of_imprisonment")
    if not isinstance(term, dict) or term.get("death_penalty") is not False or term.get("life_imprisonment") is not False:
        return "death_life_not_explicit_false", None, []
    months = term.get("imprisonment")
    if isinstance(months, bool) or not isinstance(months, (int, float)) or not math.isfinite(months):
        return "invalid_imprisonment", None, []
    if not args.min_months <= months <= args.max_months:
        return "imprisonment_out_of_range", None, []
    if len(fact) < args.min_chars:
        return "fact_too_short", None, []
    if len(fact) > args.max_chars:
        return "fact_too_long", None, []
    articles = meta.get("relevant_articles")
    if not isinstance(articles, list) or not articles or any(isinstance(x, bool) or not ((isinstance(x, int) and x > 0) or (isinstance(x, str) and x.isdigit() and int(x) > 0)) for x in articles):
        return "invalid_articles", None, []
    reason, findings = leakage(fact)
    if reason:
        return reason, None, findings
    row = {"fact": fact, "accusation": list(dict.fromkeys(labels)), "relevant_articles": articles,
           "imprisonment": months, "criminals": criminals, "text_hash": digest(normalized(fact))}
    return None, row, findings


@contextlib.contextmanager
def source_stream(source):
    if "member" in source:
        with zipfile.ZipFile(source["path"]) as archive:
            with archive.open(source["member"]) as stream:
                yield stream
    else:
        with open(source["path"], "rb") as stream:
            yield stream


def scan(source, args, audit):
    start = time.perf_counter()
    rng = random.Random(args.seed + source["seed_offset"])
    rows, excluded = [], Counter()
    scanned = qualified = 0
    capped = False
    with source_stream(source) as stream:
        for line_no, raw in enumerate(stream, 1):
            if line_no > source["scan_limit"]:
                capped = True
                break
            scanned += 1
            location = {"source_file": source["path"], "source_member": source.get("member"), "source_line": line_no, "official_split": source["split"]}
            try:
                obj = json.loads(raw.decode("utf-8-sig"))
                reason, row, findings = filter_record(obj, args)
            except (ValueError, UnicodeError):
                reason, row, findings = "invalid_json", None, []
            if findings:
                audit.write(json.dumps({**location, "reason": reason or "historical_sentence_kept", "findings": findings}, ensure_ascii=False) + "\n")
            if reason:
                excluded[reason] += 1
            else:
                qualified += 1
                row.update(location)
                # Identity depends on source content, line, and annotations; never on output destination.
                row["case_id"] = "cail_" + digest(json.dumps([source["split"], line_no, obj], ensure_ascii=False, sort_keys=True))[:24]
                if len(rows) < source["candidate_limit"]:
                    rows.append(row)
                else:
                    index = rng.randrange(qualified)
                    if index < source["candidate_limit"]:
                        rows[index] = row
            if scanned % 10000 == 0:
                log(f"{source['split']}: scanned={scanned}, qualified={qualified}, reservoir={len(rows)}")
    rows.sort(key=lambda x: x["case_id"])
    report = {**source, "scanned": scanned, "scan_limit_reached": capped, "qualified_in_scan": qualified,
              "retained_candidates": len(rows), "reservoir_discarded": qualified-len(rows), "exclusions_first_reason": dict(excluded),
              "candidate_term_distribution": distribution(rows), "seconds": time.perf_counter()-start}
    log(f"{source['split']}: scanned={scanned}, qualified={qualified}, retained={len(rows)}")
    return rows, report


def label_key(row):
    return json.dumps([sorted({accusation(x) for x in row["accusation"]}), sorted({str(x) for x in row["relevant_articles"]}), row["imprisonment"]], ensure_ascii=False)


def exact_dedup(rows, custom, audit):
    groups = defaultdict(list)
    for row in rows:
        groups[row["text_hash"]].append(row)
    result, counts = [], Counter()
    for group in groups.values():
        reason = None
        if len({label_key(r) for r in group}) > 1:
            reason = "exact_label_conflict"
        elif not custom and len({r["official_split"] for r in group}) > 1:
            reason = "exact_cross_official_split"
        if reason:
            counts[reason] += len(group)
            audit.append({"reason": reason, "case_ids": [r["case_id"] for r in group]})
        else:
            result.append(group[0])
            if len(group) > 1:
                counts["exact_duplicates_removed"] += len(group)-1
                audit.append({"reason": "exact_duplicates", "kept": group[0]["case_id"], "removed": [r["case_id"] for r in group[1:]]})
    return result, dict(counts)


def vectorizer(args):
    return TfidfVectorizer(analyzer="char", ngram_range=(args.ngram_min, args.ngram_max),
                           max_features=args.max_features, dtype=np.float32, norm="l2", lowercase=False,
                           preprocessor=normalized, sublinear_tf=True)


def similarity_edges(matrix, threshold, batch_size):
    """Sparse products, one bounded block at a time; no all-pairs dense array."""
    for start in range(0, matrix.shape[0], batch_size):
        block = (matrix[start:start+batch_size] @ matrix.T).tocsr()
        for local in range(block.shape[0]):
            i = start + local
            lo, hi = block.indptr[local:local+2]
            indices, values = block.indices[lo:hi], block.data[lo:hi]
            selected = (indices > i) & (values >= threshold)
            for j, value in zip(indices[selected], values[selected]):
                yield i, int(j), float(value)
        if start % (batch_size * 20) == 0:
            log(f"Near check: {min(start+batch_size, matrix.shape[0])}/{matrix.shape[0]}")


def near_dedup(rows, args, audit):
    if not rows:
        return [], None, None, {}
    vec = vectorizer(args)
    matrix = vec.fit_transform([r["fact"] for r in rows])
    parent = list(range(len(rows)))
    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    edge_count = 0
    for i, j, score in similarity_edges(matrix, args.near_threshold, args.batch_size):
        parent[root(j)] = root(i)
        edge_count += 1
    groups = defaultdict(list)
    for i in range(len(rows)):
        groups[root(i)].append(i)
    kept, counts = [], Counter()
    for group in groups.values():
        cross = not args.custom_split and len({rows[i]["official_split"] for i in group}) > 1
        if cross:
            counts["near_cross_official_removed"] += len(group)
            reason = "near_cross_official_group"
        else:
            kept.append(group[0])
            counts["near_duplicates_removed"] += len(group)-1
            reason = "near_group_keep_one"
        if len(group) > 1:
            audit.append({"reason": reason, "case_ids": [rows[i]["case_id"] for i in group], "kept": None if cross else rows[group[0]]["case_id"]})
    counts.update({"near_edges": edge_count, "near_groups": sum(len(g)>1 for g in groups.values()), "tfidf_features": matrix.shape[1]})
    return [rows[i] for i in kept], vec, matrix[kept], dict(counts)


def stratified(rows, count, rng):
    """Hamilton quotas preserve proportions without replacement."""
    if count == 0:
        return []
    groups = defaultdict(list)
    for row in rows:
        groups[term_bin(row["imprisonment"])].append(row)
    quotas = {b: count*len(v)/len(rows) for b, v in groups.items()}
    take = {b: math.floor(q) for b, q in quotas.items()}
    order = sorted(groups, key=lambda b: (-(quotas[b]-take[b]), b))
    for b in order[:count-sum(take.values())]:
        take[b] += 1
    selected = []
    for b in sorted(groups):
        selected.extend(rng.sample(groups[b], take[b]))
    rng.shuffle(selected)
    return selected


def split_rows(rows, args):
    requests = {"dev": args.dev_size, "test": args.test_size, "reference_pool": args.reference_size}
    rng = random.Random(args.seed)
    source_for = {"dev": "valid", "test": "test", "reference_pool": "train"}
    dev_from_train = getattr(args, "dev_from_train", False)
    if dev_from_train:
        source_for["dev"] = "train"
    pools = {name: rows if args.custom_split else [r for r in rows if r["official_split"] == source_for[name]] for name in requests}
    available = {name: len(pool) for name, pool in pools.items()}
    if args.custom_split:
        required = args.dev_size + args.test_size + min(args.reference_size, 1)
        shortage = len(rows) < required
    else:
        shortage = available["dev"] < args.dev_size or available["test"] < args.test_size or available["reference_pool"] < (args.dev_size + 1 if dev_from_train else 1)
    if shortage and not args.allow_smaller:
        raise ValueError(f"Insufficient candidates: available={available}, requested={requests}; use --allow-smaller explicitly or adjust bounds/scan limits.")
    result = {}
    remaining = rows
    dev_ids = set()
    for name in requests:
        pool = remaining if args.custom_split else pools[name]
        if dev_from_train and name == "reference_pool":
            pool = [r for r in pool if r["case_id"] not in dev_ids]
        count = min(requests[name], len(pool))
        if args.custom_split and not args.allow_smaller and name == "dev":
            count = args.dev_size
        result[name] = stratified(pool, count, rng)
        if name == "dev":
            dev_ids = {r["case_id"] for r in result[name]}
        if args.custom_split:
            used = {r["case_id"] for r in result[name]}
            remaining = [r for r in remaining if r["case_id"] not in used]
    return result, available


def retrieve(splits, args, dedup_vec):
    refs = splits["reference_pool"]
    outputs, stats = {}, {}
    if refs:
        vec = vectorizer(args)
        ref_matrix = vec.fit_transform([r["fact"] for r in refs])
        # Fixed dedup space is used for all final leakage checks and match exclusions.
        check_ref = dedup_vec.transform([r["fact"] for r in refs])
    for name in ("dev", "test"):
        queries, results, reasons = splits[name], [], Counter()
        for start in range(0, len(queries), args.batch_size):
            batch = queries[start:start+args.batch_size]
            if refs:
                sims = (vec.transform([q["fact"] for q in batch]) @ ref_matrix.T).tocsr()
                checks = (dedup_vec.transform([q["fact"] for q in batch]) @ check_ref.T).tocsr()
            for i, query in enumerate(batch):
                matches = []
                if refs:
                    sparse_row = sims.getrow(i)
                    order = sorted(zip(sparse_row.indices, sparse_row.data), key=lambda x: (-float(x[1]), refs[x[0]]["case_id"]))
                    for j, score in order:
                        if score <= 0 or query["text_hash"] == refs[j]["text_hash"] or checks[i, j] >= args.near_threshold or score >= args.near_threshold:
                            continue
                        if any(float((check_ref[j] @ check_ref[m["_index"]].T)[0, 0]) >= args.near_threshold or float((ref_matrix[j] @ ref_matrix[m["_index"]].T)[0, 0]) >= args.near_threshold for m in matches):
                            continue
                        matches.append({"reference_id": refs[j]["case_id"], "similarity": float(score), "rank": len(matches)+1, "_index": int(j)})
                        if len(matches) == args.top_k:
                            break
                reason = None if len(matches) == args.top_k else ("empty_reference_pool" if not refs else "insufficient_positive_similarity_nonduplicate_references")
                if reason:
                    reasons[reason] += 1
                results.append({"case_id": query["case_id"], "references": [{k:v for k,v in m.items() if k != "_index"} for m in matches], "shortfall_reason": reason})
        outputs[name] = results
        stats[name] = {"queries": len(queries), "shortfall_queries": sum(reasons.values()), "reasons": dict(reasons), "matched_count_distribution": dict(Counter(len(r["references"]) for r in results))}
    return outputs, stats


def validate(output, args, dedup_vec=None):
    def read(name):
        with (output / (name+".jsonl")).open(encoding="utf-8") as stream:
            return [json.loads(line) for line in stream]
    sets, all_rows = {}, []
    reference = read("reference_pool")
    for name in ("dev", "test"):
        inputs, labels = read(name+"_inputs"), read(name+"_labels")
        assert all(set(r) == {"case_id", "fact"} for r in inputs), "Answer field in inputs"
        assert [r["case_id"] for r in inputs] == [r["case_id"] for r in labels]
        sets[name] = inputs
    sets["reference_pool"] = reference
    for name, rows in sets.items():
        assert len({r["case_id"] for r in rows}) == len(rows), name
        for row in rows:
            all_rows.append((name, row))
    ids = [r["case_id"] for _, r in all_rows]
    hashes = [digest(normalized(r["fact"])) for _, r in all_rows]
    assert len(ids) == len(set(ids)), "Cross-set case_id overlap"
    assert len(hashes) == len(set(hashes)), "Cross-set normalized fact overlap"
    ref_ids = {r["case_id"] for r in reference}
    for name in ("dev", "test"):
        matches = read(name+"_references")
        assert [r["case_id"] for r in matches] == [r["case_id"] for r in sets[name]]
        for row in matches:
            rr = row["references"]
            assert len(rr) <= args.top_k and len({r["reference_id"] for r in rr}) == len(rr)
            assert all(r["reference_id"] in ref_ids and 0 < r["similarity"] < args.near_threshold for r in rr)
            assert [r["rank"] for r in rr] == list(range(1, len(rr)+1))
    edges = 0
    if all_rows and dedup_vec is not None:
        matrix = dedup_vec.transform([r["fact"] for _, r in all_rows])
        for i,j,_ in similarity_edges(matrix, args.near_threshold, args.batch_size):
            if all_rows[i][0] != all_rows[j][0]:
                edges += 1
        assert edges == 0, "Cross-set near duplicate"
    return {"json_readable": True, "unique_ids": True, "inputs_have_only_case_id_fact": True,
            "labels_aligned": True, "cross_set_id_intersection": 0, "cross_set_text_hash_intersection": 0,
            "cross_set_near_duplicate_edges": edges, "references_only_in_pool": True,
            "near_check_space": "TF-IDF fitted on bounded candidates before splitting"}


def sources(args):
    if args.archive and any((args.train, args.valid, args.test, args.custom_file)):
        raise ValueError("Use archive OR explicit source files")
    if args.custom_split:
        if not args.custom_file or args.archive or any((args.train,args.valid,args.test)):
            raise ValueError("--custom-split requires only --custom-file")
        specifications = [("custom", args.custom_file, None)]
    elif args.archive:
        path = Path(args.archive).resolve()
        with zipfile.ZipFile(path) as z:
            names = z.namelist()
            specifications = []
            large = args.archive_profile == "large"
            if large and not args.dev_from_train:
                raise ValueError("Large has no official valid: explicitly use --dev-from-train")
            for split in (("train", "test") if large else ("train", "valid", "test")):
                suffix = f"first_stage/{split}.json" if large else f"exercise_contest/data_{split}.json"
                matches = [n for n in names if n.endswith(suffix)]
                if len(matches) != 1:
                    raise ValueError(f"Cannot confirm official {args.archive_profile} {split} archive member")
                specifications.append((split, str(path), matches[0]))
    else:
        if not all((args.train,args.valid,args.test)):
            raise ValueError("Provide --archive or all of --train --valid --test (explicit official split assertion)")
        specifications = [(s,getattr(args,s),None) for s in ("train","valid","test")]
    result = []
    for offset, (split,path,member) in enumerate(specifications):
        path = Path(path).resolve(strict=True)
        record = {"split": split, "path": str(path), "file_bytes": path.stat().st_size, "seed_offset": offset,
                  "scan_limit": getattr(args, split+"_scan_limit", None) or args.scan_limit,
                  "candidate_limit": getattr(args, split+"_candidate_limit", None) or args.candidate_limit}
        if member:
            record["member"] = member
        result.append(record)
    return result


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("archive","train","valid","test","custom-file"):
        p.add_argument("--"+name)
    p.add_argument("--custom-split", action="store_true")
    p.add_argument("--archive-profile", choices=("small", "large"), default="small")
    p.add_argument("--dev-from-train", action="store_true", help="Explicitly carve dev from official train; reference_pool excludes dev")
    p.add_argument("--output", type=Path, default=Path("outputs/default"))
    p.add_argument("--target", default="盗窃")
    for name,default in (("seed",42),("min-months",1),("max-months",120),("min-chars",100),("max-chars",3000),("dev-size",50),("test-size",500),("reference-size",3000),("scan-limit",100000),("candidate-limit",10000),("batch-size",64),("max-features",120000),("ngram-min",3),("ngram-max",5),("top-k",2)):
        p.add_argument("--"+name, type=int, default=default)
    for split in ("train","valid","test"):
        for limit in ("scan","candidate"):
            p.add_argument(f"--{split}-{limit}-limit", type=int)
    p.add_argument("--near-threshold", type=float, default=0.90)
    p.add_argument("--smoke", action="store_true")
    p.add_argument("--allow-smaller", action="store_true")
    return p


def main():
    args = parser().parse_args()
    if args.smoke:
        args.dev_size,args.test_size,args.reference_size = 5,10,100
    if args.dev_from_train and (not args.archive or args.archive_profile != "large" or args.custom_split):
        raise SystemExit("--dev-from-train requires --archive --archive-profile large")
    if not (0 < args.near_threshold <= 1 and args.top_k in (1,2) and 0 < args.ngram_min <= args.ngram_max and 0 < args.min_months <= args.max_months and 0 < args.min_chars <= args.max_chars):
        raise SystemExit("Invalid bounds, top-k, ngrams or threshold")
    for k,v in vars(args).items():
        if isinstance(v,int) and not isinstance(v,bool) and k != "seed" and v <= 0:
            raise SystemExit(f"{k} must be positive")
    args.output.mkdir(parents=True, exist_ok=True)
    if any(args.output.iterdir()):
        raise SystemExit("Output directory must be empty; choose a new --output to preserve prior evidence")
    started = time.perf_counter()
    report = {"status":"running", "parameters": {k:str(v) if isinstance(v,Path) else v for k,v in vars(args).items()},
              "versions": {"python":sys.version,"numpy":np.__version__,"scipy":scipy.__version__,"sklearn":sklearn.__version__},
              "official_readme":"https://github.com/thunlp/CAIL/blob/master/README.md", "sources":[], "stage_seconds":{},
              "limitations":["仅为研究操作性筛选；刑期字段不能严格排除全部拘役、缓刑等差异。", "仅在每来源扫描上限内做 reservoir 抽样，不是全量均匀抽样。", "去重和冲突检查仅覆盖有界合格候选池，未保留记录的冲突不可保证发现。", "字符 n-gram TF-IDF 与阈值不能保证发现所有同案不同写法；固定候选空间用于最终近重复验证。", "裁判结论检测为启发式；不确定记录隔离到人工检查清单，历史判罚规则仍可能误判。"],
              "split_provenance":"explicit custom split" if args.custom_split else ("Large official first_stage train/test; explicit derived dev from train, independent reference_pool" if args.dev_from_train else ("official archive exercise_contest members, verified against bundled README" if args.archive else "user asserts official train/valid/test file mapping")),
              "reference_size_policy":"reference_pool is capped at requested size; fewer available references are allowed, zero requires --allow-smaller"}
    try:
        candidate_rows = []
        with (args.output/"leakage_review.jsonl").open("w",encoding="utf-8") as audit:
            for source in sources(args):
                rows, info = scan(source,args,audit)
                candidate_rows.extend(rows)
                report["sources"].append(info)
        stage = time.perf_counter()
        audit = []
        rows, exact_stats = exact_dedup(candidate_rows,args.custom_split,audit)
        log(f"Exact dedup: {len(candidate_rows)} -> {len(rows)}; near duplicate grouping starts")
        rows, vec, _, near_stats = near_dedup(rows,args,audit)
        report["deduplication"] = {**exact_stats,**near_stats,"remaining_candidates":len(rows)}
        write_jsonl(args.output/"duplicate_audit.jsonl",audit)
        report["stage_seconds"]["deduplication"] = time.perf_counter()-stage
        report["available_after_dedup"] = dict(Counter(r["official_split"] for r in rows))
        report["candidate_distribution_after_dedup"] = {s:distribution([r for r in rows if r["official_split"] == s]) for s in report["available_after_dedup"]}
        splits,available = split_rows(rows,args)
        report["available_by_destination"] = available
        report["final_sizes"] = {k:len(v) for k,v in splits.items()}
        report["final_term_distribution"] = {k:distribution(v) for k,v in splits.items()}
        log(f"Final sizes: {report['final_sizes']}; retrieving references")
        stage = time.perf_counter()
        matches,report["matching"] = retrieve(splits,args,vec)
        report["stage_seconds"]["retrieval"] = time.perf_counter()-stage
        for name in ("dev","test"):
            write_jsonl(args.output/(name+"_inputs.jsonl"),({k:r[k] for k in ("case_id","fact")} for r in splits[name]))
            write_jsonl(args.output/(name+"_labels.jsonl"),({k:v for k,v in r.items() if k != "fact"} for r in splits[name]))
            write_jsonl(args.output/(name+"_references.jsonl"),matches[name])
        write_jsonl(args.output/"reference_pool.jsonl",splits["reference_pool"])
        # Persist the exact vocabulary/idf space for independent validation without refitting.
        if vec is not None:
            write_json(args.output/"dedup_tfidf.json", {"vocabulary": {k:int(v) for k,v in vec.vocabulary_.items()},"idf":vec.idf_.tolist()})
        stage = time.perf_counter()
        report["validation"] = validate(args.output,args,vec)
        report["stage_seconds"]["validation"] = time.perf_counter()-stage
        report["status"] = "success"
        (args.output/"README.md").write_text("# CAIL2018 数据准备结果\n\n具体参数、计数、限制和验证见 data_report.json；方法与运行命令见项目根目录 README.md。\n\ninputs 只有 case_id/fact；labels 独立保存答案。references 只能经 reference_id 访问 reference_pool。\n人工检查见 leakage_review.jsonl（含保留的历史判罚），重复组见 duplicate_audit.jsonl。\n",encoding="utf-8")
    except Exception as exc:
        report["status"],report["error"] = "failed",f"{type(exc).__name__}: {exc}"
        log(report["error"])
        raise
    finally:
        report["total_seconds"] = time.perf_counter()-started
        write_json(args.output/"data_report.json",report)
        log(f"{report['status']}; elapsed={report['total_seconds']:.2f}s; report={args.output/'data_report.json'}")


if __name__ == "__main__":
    main()
