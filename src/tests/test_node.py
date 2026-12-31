import unittest

from climox.nodes import LXC, LXCStatus, PVENode


class TestLXC(unittest.TestCase):
    def test_lxc(self):
        lxc = LXC(100, "lxc", "stopped")
        self.assertEqual(lxc.id, 100)
        self.assertEqual(lxc.name, "lxc")

    def test_lxc_status(self):
        lxc = LXC(100, "lxc", "running")
        self.assertEqual(lxc.status, LXCStatus.RUNNING)
        lxc = LXC(100, "lxc", "stopped")
        self.assertEqual(lxc.status, LXCStatus.STOPPED)
        with self.assertRaises(ValueError):
            lxc = LXC(100, "lxc", "invalid")
        with self.assertRaises(ValueError):
            lxc = LXC(100, "lxc", None)
        with self.assertRaises(ValueError):
            lxc = LXC(100, "lxc", "")

    def test_lxc_is_running(self):
        lxc = LXC(100, "lxc", "stopped")
        self.assertFalse(lxc.is_running())
        lxc = LXC(100, "lxc", "running")
        self.assertTrue(lxc.is_running())

    def test_lxc_tags_to_list(self):
        tags = "community-scrips;server"
        lxc = LXC(100, "lxc", "stopped", tags=tags)
        self.assertListEqual(lxc.tags, ["community-scrips", "server"])

        tags = "community-scrips;server;docker"
        lxc = LXC(100, "lxc", "stopped", tags=tags)
        self.assertListEqual(lxc.tags, ["community-scrips", "server", "docker"])

    def test_lxc_tags_none(self):
        tags = " "
        lxc = LXC(100, "lxc", "stopped", tags=tags)
        self.assertIsNone(lxc.tags)

        tags = None
        lxc = LXC(100, "lxc", "stopped", tags=tags)
        self.assertIsNone(lxc.tags)

    def test_lxc_compare(self):
        lxc = LXC(100, "lxc", "stopped")
        lxc1 = LXC(101, "lxc", "stopped")
        lxc2 = LXC(100, "lxc", "stopped")
        lxc3 = LXC(99, "lxc", "stopped")
        self.assertEqual(lxc, 100)
        self.assertEqual(lxc, lxc2)
        self.assertTrue(lxc < lxc1)
        self.assertTrue(lxc > lxc3)


class TestPVENode(unittest.TestCase):
    def test_node_childless(self):
        pve_node = PVENode("pve")
        self.assertEqual(pve_node.name, "pve")
        self.assertEqual(pve_node.containers, None)
        self.assertEqual(pve_node.qemus, None)
        pve_node = PVENode("pve", containers=[])
        self.assertEqual(pve_node.name, "pve")
        self.assertEqual(pve_node.containers, [])
        self.assertEqual(pve_node.qemus, None)
        pve_node = PVENode("pve", qemus=[])
        self.assertEqual(pve_node.name, "pve")
        self.assertEqual(pve_node.containers, None)
        self.assertEqual(pve_node.qemus, [])
        pve_node = PVENode("pve", containers=[], qemus=[])
        self.assertEqual(pve_node.name, "pve")
        self.assertEqual(pve_node.containers, [])
        self.assertEqual(pve_node.qemus, [])

    def test_node_sorting(self):
        lxc1 = LXC(101, "lxc1", "running")
        lxc2 = LXC(102, "lxc2", "running")
        pve_node = PVENode("pve", [lxc2, lxc1])
        self.assertListEqual(pve_node.containers, [lxc1, lxc2])


class TestGetCluster(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
