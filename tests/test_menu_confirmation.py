import unittest
from jumpingjack.menu_confirmation import HoldConfirmation


class ConfirmationTests(unittest.TestCase):
    def test_hold_uses_elapsed_time_and_fires_once_at_every_frame_rate(self):
        for fps in (30,60,120,144,240):
            hold=HoldConfirmation();hold.begin('pause',3,('pad','confirm'));events=0
            for _ in range(round(fps*1.2)):
                events+=hold.update(1/fps,'pause',3,True)
            self.assertEqual(events,1);self.assertIsNone(hold.target)

    def test_release_selection_and_page_changes_cancel_without_accumulating(self):
        for page,index,held in (('pause',3,False),('pause',4,True),('title',3,True)):
            hold=HoldConfirmation();hold.begin('pause',3,('mouse',0))
            self.assertFalse(hold.update(.5,'pause',3,True))
            self.assertFalse(hold.update(.3,page,index,held))
            self.assertEqual(hold.progress,0);self.assertIsNone(hold.target)
            hold.begin('pause',3,('mouse',0));self.assertFalse(hold.update(.4,'pause',3,True))

    def test_repeated_keydown_does_not_restart_or_transfer_a_hold(self):
        hold=HoldConfirmation();hold.begin('title',3,('keyboard',13))
        hold.update(.4,'title',3,True);hold.begin('title',3,('mouse',0))
        self.assertEqual(hold.source,('keyboard',13));self.assertAlmostEqual(hold.progress,.5)
        self.assertTrue(hold.update(.4,'title',3,True))
