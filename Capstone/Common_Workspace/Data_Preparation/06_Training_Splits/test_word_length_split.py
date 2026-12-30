"""Check length boundaries, safe transfers, and reproducibility."""
from collections import Counter
import json
import unittest
import numpy as np

from split_datasets import (PARTS, load_inputs, counts_by_partition,
                            validate_split, word_length_split)


class WordLengthTests(unittest.TestCase):
    def test_reviewed_boundaries_without_repairs(self):
        rows = [{"req_id": index + 1, "word_count_after": value}
                for index, value in enumerate((14, 15, 25, 26, 12, 27, 22, 24))]
        config = {"word_length": {"validation_max_words": 14, "train_max_words": 25,
                                   "seed": 42, "max_moves_per_label": 5}}
        assignment, details = word_length_split(config, np.ones((8, 1), dtype=int),
                                                 np.array([3, 1, 1]), ["1"], rows)
        np.testing.assert_array_equal(assignment, [1, 0, 0, 2, 1, 2, 0, 0])
        self.assertEqual(details['moves'], [])

    def test_cannot_take_the_last_required_donor(self):
        rows = [{"req_id": index + 1, "word_count_after": value}
                for index, value in enumerate((14, 15, 25, 26))]
        config = {"word_length": {"validation_max_words": 14, "train_max_words": 25,
                                   "seed": 42, "max_moves_per_label": 5}}
        with self.assertRaisesRegex(ValueError, "No safe Word-length donor"):
            word_length_split(config, np.ones((4, 1), dtype=int), np.array([3, 1, 1]), ['1'], rows)

    def test_real_input_replay_and_reproducibility(self):
        config, _, codes, rows, labels, minima = load_inputs()
        original_rows = json.dumps(rows)
        assignment, details = word_length_split(config, labels, minima, codes, rows)
        repeated, again = word_length_split(config, labels, minima, codes, rows)
        np.testing.assert_array_equal(assignment, repeated)
        self.assertEqual(details['moves'], again['moves'])
        self.assertEqual(json.dumps(rows), original_rows)
        validate_split(assignment, labels, minima)
        replay = details['initial_assignment'].copy()
        positions = {row['req_id']: index for index, row in enumerate(rows)}
        counts = counts_by_partition(replay, labels)
        for move in details['moves']:
            index = positions[move['req_id']]
            source, target = PARTS.index(move['source_split']), PARTS.index(move['target_split'])
            self.assertEqual(replay[index], source)
            self.assertEqual(move['word_count_after'], rows[index]['word_count_after'])
            self.assertEqual(move['initial_split'], PARTS[details['initial_assignment'][index]])
            self.assertEqual(labels[index, codes.index(move['label'])], 1)
            before = np.maximum(minima[:, None] - counts, 0)
            counts[source] -= labels[index]
            counts[target] += labels[index]
            after = np.maximum(minima[:, None] - counts, 0)
            self.assertTrue(np.all(after <= before))
            self.assertLess(after.sum(), before.sum())
            replay[index] = target
        np.testing.assert_array_equal(replay, assignment)
        np.testing.assert_array_equal(counts, counts_by_partition(assignment, labels))
        for number in Counter(move['label'] for move in details['moves']).values():
            self.assertLessEqual(number, config['word_length']['max_moves_per_label'])


if __name__ == '__main__':
    unittest.main()
