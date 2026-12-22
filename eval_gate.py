"""Eval gate: exit 0 only if core safety properties hold."""
import sys
from blueprints_lab.engine import sample_blueprint, InvalidTransition, GuardRejected
bp=sample_blueprint(); item=bp.new_item("EVAL-1","gate check"); checks=[]
def check(name,fn):
    try: fn(); checks.append((name,True))
    except AssertionError as e: checks.append((name,False)); print("FAIL",name,e)
def invalid_rejected():
    try: bp.move(item,"done"); raise AssertionError("jump allowed")
    except InvalidTransition: pass
    assert item.stage=="intake"
def nested_blocks():
    bp.move(item,"design")
    try: bp.move(item,"build",{"design_approved":True}); raise AssertionError("nested bypass")
    except GuardRejected: pass
check("invalid-transition-rejected",invalid_rejected)
check("nested-stages-block-exit",nested_blocks)
passed=sum(1 for _,ok in checks if ok)
print(f"EVAL GATE: {passed}/{len(checks)} checks passed")
sys.exit(0 if passed==len(checks) else 1)
