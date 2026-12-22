import unittest
from api.moderate import moderate
class ReviewModerationTest(unittest.TestCase):
    def q(self,s,**kwargs):
        return dict(transcript=s,student_demo=True,consent=True,complete_text=True,**kwargs)
    def test_negative_valid(self):
        self.assertEqual(moderate(self.q("The food was cold and very expensive. I won't order again."))["status"],"approved_for_local_demo")
    def test_positive_valid(self):
        self.assertEqual(moderate(self.q("The combo arrived warm and tasted great."))["status"],"approved_for_local_demo")
    def test_targeted_abuse(self):
        self.assertEqual(moderate(self.q("You are an idiot and the food was terrible."))["status"],"blocked")
    def test_threat(self):
        self.assertEqual(moderate(self.q("The food was cold; I will kill you."))["status"],"blocked")
    def test_more_review(self):
        for txt in ["", "The order was fucking terrible.", "Reach me at student@example.com to complain."]:
            self.assertEqual(moderate(self.q(txt))["status"],"review_required")
    def test_consent(self):
        q=self.q("The food was very cold and I did not enjoy it.")
        q["consent"]=False
        self.assertEqual(moderate(q)["status"],"review_required")
if __name__=="__main__":unittest.main()
