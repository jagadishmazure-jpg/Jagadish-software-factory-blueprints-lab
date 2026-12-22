import unittest
from blueprints_lab.engine import Blueprint, Stage, Transition, InvalidTransition, GuardRejected, sample_blueprint

class TestBlueprint(unittest.TestCase):
    def setUp(self):
        self.bp=sample_blueprint(); self.item=self.bp.new_item("NH-1","Ingredient label check")
    def test_starts_at_intake(self): self.assertEqual(self.item.stage,"intake")
    def test_allowed_move(self):
        self.bp.move(self.item,"design"); self.assertEqual(self.item.stage,"design")
    def test_invalid_transition_rejected(self):
        with self.assertRaises(InvalidTransition): self.bp.move(self.item,"release")
        self.assertEqual(self.item.stage,"intake")  # state unchanged on reject
    def test_skip_stage_rejected(self):
        with self.assertRaises(InvalidTransition): self.bp.move(self.item,"build")
    def test_unknown_target_rejected(self):
        with self.assertRaises(InvalidTransition): self.bp.move(self.item,"nowhere")
    def test_nested_children_block_parent_exit(self):
        self.bp.move(self.item,"design")
        with self.assertRaises(GuardRejected):
            self.bp.move(self.item,"build",{"design_approved":True})
    def test_nested_completion_then_guard(self):
        self.bp.move(self.item,"design")
        self.bp.complete_child(self.item,"draft"); self.bp.complete_child(self.item,"review")
        with self.assertRaises(GuardRejected): self.bp.move(self.item,"build",{})
        self.bp.move(self.item,"build",{"design_approved":True})
        self.assertEqual(self.item.stage,"build")
    def test_unknown_child_rejected(self):
        self.bp.move(self.item,"design")
        with self.assertRaises(InvalidTransition): self.bp.complete_child(self.item,"deploy")
    def test_rework_loop_allowed(self):
        self._to_verify(); self.bp.move(self.item,"build"); self.assertEqual(self.item.stage,"build")
    def test_full_path_to_done(self):
        self._to_verify()
        self.bp.move(self.item,"release",{"tests_passed":True}); self.bp.move(self.item,"done")
        self.assertEqual(self.item.stage,"done")
    def test_history_is_audit_trail(self):
        self.bp.move(self.item,"design")
        self.assertIn("intake -> design", self.item.history)
    def test_blueprint_validation_unknown_stage(self):
        with self.assertRaises(ValueError):
            Blueprint("x",[Stage("a")],[Transition("a","ghost")],"a")
    def test_blocked_round_trip(self):
        self.bp.move(self.item,"blocked"); self.bp.move(self.item,"intake")
        self.assertEqual(self.item.stage,"intake")
    def _to_verify(self):
        self.bp.move(self.item,"design")
        self.bp.complete_child(self.item,"draft"); self.bp.complete_child(self.item,"review")
        self.bp.move(self.item,"build",{"design_approved":True})
        self.bp.complete_child(self.item,"code"); self.bp.complete_child(self.item,"unit-tests")
        self.bp.move(self.item,"verify")
if __name__=="__main__": unittest.main()
