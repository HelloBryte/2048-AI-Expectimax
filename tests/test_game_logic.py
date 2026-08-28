"""
game_logic.Game2048 的单元测试
使用标准库 unittest，无需额外依赖，可直接运行：
    python -m unittest discover -v
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game_logic import Game2048


class TestGame2048Init(unittest.TestCase):
    def test_starts_with_two_tiles(self):
        game = Game2048()
        non_zero = sum(1 for row in game.board for cell in row if cell != 0)
        self.assertEqual(non_zero, 2)

    def test_starts_with_zero_score(self):
        game = Game2048()
        self.assertEqual(game.score, 0)

    def test_custom_size(self):
        game = Game2048(size=3)
        self.assertEqual(len(game.board), 3)
        self.assertEqual(len(game.board[0]), 3)


class TestMoveMerging(unittest.TestCase):
    def _blank_game(self, size=4):
        game = Game2048.__new__(Game2048)
        game.size = size
        game.board = [[0] * size for _ in range(size)]
        game.score = 0
        game.moved = False
        return game

    def test_merge_line_combines_equal_adjacent_tiles(self):
        game = self._blank_game()
        merged = game._merge_line([2, 2, 0, 0])
        self.assertEqual(merged, [4, 0, 0, 0])
        self.assertEqual(game.score, 4)

    def test_merge_line_does_not_chain_merge(self):
        # 4 merged tiles should not re-merge in the same move: 2 2 2 2 -> 4 4
        game = self._blank_game()
        merged = game._merge_line([2, 2, 2, 2])
        self.assertEqual(merged, [4, 4, 0, 0])
        self.assertEqual(game.score, 8)

    def test_move_left_slides_and_merges(self):
        game = self._blank_game()
        game.board = [
            [0, 2, 0, 2],
            [4, 4, 0, 0],
            [0, 0, 0, 0],
            [8, 0, 8, 8],
        ]
        moved = game.move('left')
        self.assertTrue(moved)
        self.assertEqual(game.board[0], [4, 0, 0, 0])
        self.assertEqual(game.board[1], [8, 0, 0, 0])
        self.assertEqual(game.board[3], [16, 8, 0, 0])

    def test_move_returns_false_when_board_unchanged(self):
        game = self._blank_game()
        game.board = [
            [2, 4, 8, 16],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
        ]
        moved = game.move('left')
        self.assertFalse(moved)

    def test_move_restores_score_when_board_unchanged(self):
        game = self._blank_game()
        game.board = [
            [2, 4, 8, 16],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
        ]
        game.score = 42
        game.move('left')
        self.assertEqual(game.score, 42)

    def test_move_right(self):
        game = self._blank_game()
        game.board = [
            [2, 2, 0, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
        ]
        game.move('right')
        self.assertEqual(game.board[0], [0, 0, 0, 4])

    def test_move_up_and_down(self):
        game = self._blank_game()
        game.board = [
            [2, 0, 0, 0],
            [2, 0, 0, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
        ]
        game.move('up')
        self.assertEqual([game.board[i][0] for i in range(4)], [4, 0, 0, 0])

        game2 = self._blank_game()
        game2.board = [
            [2, 0, 0, 0],
            [2, 0, 0, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
        ]
        game2.move('down')
        self.assertEqual([game2.board[i][0] for i in range(4)], [0, 0, 0, 4])

    def test_invalid_direction_returns_false(self):
        game = self._blank_game()
        self.assertFalse(game.move('sideways'))


class TestGameState(unittest.TestCase):
    def test_get_empty_cells(self):
        game = Game2048.__new__(Game2048)
        game.size = 2
        game.board = [[2, 0], [0, 4]]
        game.score = 0
        game.moved = False
        self.assertEqual(sorted(game.get_empty_cells()), [(0, 1), (1, 0)])

    def test_get_max_tile(self):
        game = Game2048.__new__(Game2048)
        game.size = 2
        game.board = [[2, 16], [4, 8]]
        game.score = 0
        game.moved = False
        self.assertEqual(game.get_max_tile(), 16)

    def test_is_game_over_false_when_empty_cell_exists(self):
        game = Game2048.__new__(Game2048)
        game.size = 2
        game.board = [[2, 0], [4, 8]]
        game.score = 0
        game.moved = False
        self.assertFalse(game.is_game_over())

    def test_is_game_over_false_when_merge_available(self):
        game = Game2048.__new__(Game2048)
        game.size = 2
        game.board = [[2, 2], [4, 8]]
        game.score = 0
        game.moved = False
        self.assertFalse(game.is_game_over())

    def test_is_game_over_true_when_full_and_no_merges(self):
        game = Game2048.__new__(Game2048)
        game.size = 2
        game.board = [[2, 4], [8, 16]]
        game.score = 0
        game.moved = False
        self.assertTrue(game.is_game_over())

    def test_get_available_moves_on_full_mergeable_board(self):
        game = Game2048.__new__(Game2048)
        game.size = 2
        game.board = [[2, 2], [4, 8]]
        game.score = 0
        game.moved = False
        self.assertIn('left', game.get_available_moves())

    def test_get_available_moves_empty_on_game_over_board(self):
        game = Game2048.__new__(Game2048)
        game.size = 2
        game.board = [[2, 4], [8, 16]]
        game.score = 0
        game.moved = False
        self.assertEqual(game.get_available_moves(), [])


class TestClone(unittest.TestCase):
    def test_clone_is_independent_copy(self):
        game = Game2048()
        clone = game.clone()
        clone.board[0][0] = 999
        clone.score = 12345
        self.assertNotEqual(game.board[0][0], 999)
        self.assertNotEqual(game.score, 12345)

    def test_clone_preserves_state(self):
        game = Game2048.__new__(Game2048)
        game.size = 4
        game.board = [[2, 4, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
        game.score = 100
        game.moved = True

        clone = game.clone()
        self.assertEqual(clone.board, game.board)
        self.assertEqual(clone.score, 100)
        self.assertEqual(clone.size, 4)


class TestAddRandomTile(unittest.TestCase):
    def test_returns_false_when_board_full(self):
        game = Game2048.__new__(Game2048)
        game.size = 2
        game.board = [[2, 4], [8, 16]]
        game.score = 0
        game.moved = False
        self.assertFalse(game.add_random_tile())

    def test_adds_tile_to_empty_board(self):
        game = Game2048.__new__(Game2048)
        game.size = 2
        game.board = [[0, 0], [0, 0]]
        game.score = 0
        game.moved = False
        self.assertTrue(game.add_random_tile())
        non_zero = sum(1 for row in game.board for cell in row if cell != 0)
        self.assertEqual(non_zero, 1)


if __name__ == '__main__':
    unittest.main()
