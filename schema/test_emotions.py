import copy
import unittest

import emotions


class EmotionTreeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = emotions.load()
        cls.nodes = emotions.flatten(cls.doc)

    def test_tree_is_valid(self):
        self.assertEqual(emotions.validate(self.doc), [])

    def test_examples_from_spec_exist(self):
        for nid in ("sad.lonely.isolated", "angry.let_down.betrayed"):
            self.assertIn(nid, self.nodes)

    def test_repeated_words_get_distinct_ids(self):
        self.assertIn("sad.hurt.embarrassed", self.nodes)
        self.assertIn("disgusted.disapproving.embarrassed", self.nodes)

    def test_consistent_path(self):
        self.assertTrue(emotions.is_consistent(["sad", "sad.lonely", "sad.lonely.isolated"], self.nodes))
        self.assertTrue(emotions.is_consistent(["sad", "sad.lonely"], self.nodes))

    def test_inconsistent_paths(self):
        bad = [
            ["sad", "angry.mad"],                          # child of a different parent
            ["sad", "sad.lonely", "sad.hurt.embarrassed"],  # tertiary under the wrong secondary
            ["sad.lonely"],                                 # does not start at a core emotion
            ["sad", "sad.nope"],                            # unknown id
            [],
        ]
        for path in bad:
            self.assertFalse(emotions.is_consistent(path, self.nodes), path)

    def test_path_to(self):
        self.assertEqual(
            emotions.path_to("angry.let_down.betrayed", self.nodes),
            ["angry", "angry.let_down", "angry.let_down.betrayed"],
        )

    def test_validator_catches_broken_parent(self):
        doc = copy.deepcopy(self.doc)
        doc["roots"][0]["children"][0]["parent"] = "sad"
        self.assertTrue(any("parent" in e for e in emotions.validate(doc)))

    def test_validator_catches_missing_hinglish(self):
        doc = copy.deepcopy(self.doc)
        doc["roots"][1]["children"][0]["children"][0]["label"]["hinglish"] = ""
        self.assertTrue(any("label.hinglish" in e for e in emotions.validate(doc)))

    def test_validator_catches_duplicate_id(self):
        doc = copy.deepcopy(self.doc)
        sec = doc["roots"][1]["children"][0]
        sec["children"].append(copy.deepcopy(sec["children"][0]))
        self.assertTrue(any("duplicate id" in e for e in emotions.validate(doc)))


if __name__ == "__main__":
    unittest.main()
