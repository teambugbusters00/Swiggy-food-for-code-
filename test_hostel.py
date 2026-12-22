import unittest
from api.hostel import calculate
class HostelTests(unittest.TestCase):
    def test_pool(self):
        r=calculate({"zone":"north","window":"19:00","item":"dal","opt_in":True})
        self.assertEqual(len(r["participants"]),3)
        self.assertEqual(r["comparison"]["your_savings"],15)
        self.assertTrue(all(p["sealed_individual_parcel"] for p in r["participants"]))
    def test_opt_out(self):
        self.assertFalse(calculate({"zone":"north","window":"19:00","item":"dal","opt_in":False})["pooled"])
    def test_invalid(self):
        with self.assertRaises(ValueError):calculate({"zone":"not-real"})
if __name__=='__main__':unittest.main()
