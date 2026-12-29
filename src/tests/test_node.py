import unittest

from ..src.climox.nodes import PVENode


class TestPVENode(unittest.TestCase):
    def test_new(self):
        pve_node = PVENode(100, "pve", [])
        self.assertEqual(
                pve_node.id,
                100
                )


if __name__ == "__main__":
    unittest.main()


