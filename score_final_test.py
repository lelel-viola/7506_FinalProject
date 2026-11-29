"""Score the frozen test experiment offline, using test labels by case ID."""

import argparse
from pathlib import Path

from final_test import DEFAULT_OUTPUT, load_plan
from score_dev_experiments import score


def score_final(output):
    manifest,_ = load_plan(output)
    bootstrap = manifest['config']['bootstrap']
    return score(output,bootstrap['repeats'],bootstrap['seed'],split='test',extra_comparisons=(
        ('combined_vs_fact','base__fact_only','base__char24__k1__fact_law_cases'),
    ))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=DEFAULT_OUTPUT)
    score_final(parser.parse_args().output)
