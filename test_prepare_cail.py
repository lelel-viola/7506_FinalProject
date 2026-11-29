"""Small targeted regression tests for filtering and split leakage safeguards."""
import copy
import random
import unittest

from prepare_cail import (exact_dedup, filter_record, leakage, near_dedup,
                          parser, split_rows, stratified)


class PreparationTests(unittest.TestCase):
    def setUp(self):
        self.args = parser().parse_args([])
        self.obj = {"fact": "被告人秘密窃取商店手机，后主动退赔被害人损失。" * 8,
                    "meta": {"accusation": ["盗窃", "盗窃罪"], "criminals": ["张某"],
                             "relevant_articles": [264, 67], "term_of_imprisonment": {
                                 "death_penalty": False, "life_imprisonment": False, "imprisonment": 12}}}

    def row(self, ident, split="train"):
        reason, row, _ = filter_record(copy.deepcopy(self.obj), self.args)
        self.assertIsNone(reason)
        return dict(row, case_id=ident, official_split=split)

    def test_schema_and_strict_types(self):
        self.assertIsNone(filter_record(self.obj,self.args)[0])
        del self.obj["meta"]["criminals"]
        self.assertEqual(filter_record(self.obj,self.args)[0], "missing_criminals")
        self.obj["meta"]["criminals"] = ["张某"]
        self.obj["meta"]["term_of_imprisonment"]["death_penalty"] = 0
        self.assertEqual(filter_record(self.obj,self.args)[0], "death_life_not_explicit_false")

    def test_leakage_and_history(self):
        self.assertEqual(leakage("被告人张某判处有期徒刑三年。")[0], "current_judgment_leakage")
        self.assertIsNone(leakage("曾因盗窃被判处有期徒刑三年，刑满释放后再次盗窃。")[0])
        self.assertEqual(leakage("检察院建议判处有期徒刑三年。")[0], "uncertain_sentence_review")
        self.assertEqual(leakage("曾因盗窃被判处有期徒刑三年。现判处有期徒刑五年。")[0], "current_judgment_leakage")
        self.assertEqual(leakage("被告人有前科，应当判处有期徒刑三年。")[0], "uncertain_sentence_review")
        self.assertEqual(leakage("刑满释放后再犯，应当判处三年以上刑罚。")[0], "uncertain_sentence_review")
        self.assertEqual(leakage("曾因盗窃被判处有期徒刑三年，本院判处有期徒刑五年。")[0], "current_judgment_leakage")
        self.assertEqual(leakage("被告人因犯盗窃罪被人民法院判处有期徒刑三年。")[0], "current_judgment_leakage")
        self.assertIsNone(leakage("还查明，被告人于2011年因犯盗窃罪被法院判处有期徒刑三年，刑满释放。")[0])

    def test_exact_conflicts_and_cross_split(self):
        a,b = self.row("a"),self.row("b","valid")
        kept, stats = exact_dedup([a,b],False,[])
        self.assertEqual(kept,[])
        self.assertEqual(stats["exact_cross_official_split"],2)
        b["imprisonment"] = 24
        self.assertEqual(exact_dedup([a,b],True,[])[1]["exact_label_conflict"],2)

    def test_near_cross_split_group(self):
        a,b = self.row("a"),self.row("b","test")
        b["fact"] += "已退赔。"
        kept,_,_,stats = near_dedup([a,b], self.args, [])
        self.assertEqual(kept,[])
        self.assertEqual(stats["near_cross_official_removed"],2)

    def test_sampling_and_shortage(self):
        rows = [dict(self.row(str(i)), imprisonment=6 if i<8 else 36) for i in range(10)]
        sample = stratified(rows,5,random.Random(42))
        self.assertEqual(sum(r["imprisonment"] == 6 for r in sample),4)
        self.assertEqual(len({r["case_id"] for r in sample}),5)
        with self.assertRaises(ValueError):
            split_rows(rows,self.args)
        self.args.custom_split = True
        self.args.dev_size,self.args.test_size,self.args.reference_size = 2,3,5
        splits,_ = split_rows(rows,self.args)
        self.assertEqual(len(set(r["case_id"] for pool in splits.values() for r in pool)),10)

    def test_expanded_dev_is_disjoint_from_training_reference_pool(self):
        self.args.dev_from_train = True
        self.args.dev_size,self.args.test_size,self.args.reference_size = 2,3,6
        rows = [self.row(str(i), "train" if i < 8 else "test") for i in range(11)]
        splits,_ = split_rows(rows,self.args)
        self.assertEqual({name:len(pool) for name,pool in splits.items()}, {"dev":2,"test":3,"reference_pool":6})
        self.assertEqual(len({r["case_id"] for pool in splits.values() for r in pool}),11)
        self.assertTrue(all(r["official_split"] == "train" for r in splits["dev"] + splits["reference_pool"]))
        self.assertTrue(all(r["official_split"] == "test" for r in splits["test"]))


if __name__ == "__main__":
    unittest.main()
