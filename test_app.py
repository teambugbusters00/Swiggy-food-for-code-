import unittest
from app import generate, eligible, RESCUE
class CampusMixTests(unittest.TestCase):
    def setUp(self):
        self.q=dict(mood="comfort",budget=120,minutes=30,time="late",diet="veg",rescue=True)
    def test_hard_constraints(self):
        for o in generate(self.q)["options"]:
            self.assertLessEqual(o["total"],120); self.assertLessEqual(o["eta"],30)
    def test_same_merchant_price_breakdown(self):
        for o in generate(self.q)["options"]:
            self.assertEqual(o["total"],sum(i["amount"] for i in o["breakdown"]))
    def test_no_fit(self):
        self.assertEqual(generate({**self.q,"budget":1})["options"],[])
    def test_rescue_guard(self):
        self.assertTrue(eligible(RESCUE[0],self.q))
        for flag in ["sealed","temp","verified","optin","unrelated"]:
            self.assertFalse(eligible({**RESCUE[0],flag:False},self.q))
        self.assertFalse(eligible(RESCUE[3],self.q))
        self.assertFalse(eligible({**RESCUE[0],"radius":4},self.q))
        self.assertFalse(eligible(RESCUE[0],self.q,elapsed=15))
        self.assertFalse(eligible(RESCUE[0],{**self.q,"rescue":False}))
    def test_diet(self):
        self.assertFalse(any("Paneer wrap" in x["name"] for x in generate({**self.q,"diet":"nog"})["options"]))
    def test_input(self):
        with self.assertRaises(ValueError): generate({**self.q,"budget":-1})
        with self.assertRaises(ValueError): generate({**self.q,"minutes":2.5})
if __name__=="__main__": unittest.main()
