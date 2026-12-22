"""Stage / transition engine with nested stages.

Core idea: a blueprint is a map. Stages are places work can be.
Transitions are the only allowed roads between places. A stage may
contain nested sub-stages; the parent cannot be left until every
required child is complete. Anything not on the map is rejected.
"""
from dataclasses import dataclass, field

class InvalidTransition(Exception):
    """Raised when no transition exists from current stage to target."""
class GuardRejected(Exception):
    """Raised when a transition exists but its guard condition fails."""

@dataclass
class Stage:
    name: str
    children: list = field(default_factory=list)   # nested Stage objects
    required_children: list = field(default_factory=list)  # names that must complete
    def child_names(self):
        return [c.name for c in self.children]

@dataclass
class Transition:
    source: str
    target: str
    guard: object = None        # callable(context)->bool, or None
    guard_name: str = ""

@dataclass
class WorkItem:
    item_id: str
    title: str
    stage: str
    completed_children: set = field(default_factory=set)
    history: list = field(default_factory=list)

class Blueprint:
    def __init__(self, name, stages, transitions, start):
        self.name=name; self.stages={s.name:s for s in stages}
        self.transitions=list(transitions); self.start=start
        self._validate()
    def _validate(self):
        if self.start not in self.stages: raise ValueError("start stage unknown")
        for t in self.transitions:
            if t.source not in self.stages or t.target not in self.stages:
                raise ValueError(f"transition uses unknown stage: {t.source}->{t.target}")
        for s in self.stages.values():
            for req in s.required_children:
                if req not in s.child_names():
                    raise ValueError(f"{s.name} requires unknown child {req}")
    def new_item(self, item_id, title):
        item=WorkItem(item_id,title,self.start)
        item.history.append(f"created at {self.start}")
        return item
    def allowed_targets(self, stage):
        return [t.target for t in self.transitions if t.source==stage]
    def complete_child(self, item, child):
        stage=self.stages[item.stage]
        if child not in stage.child_names():
            raise InvalidTransition(f"{child} is not a nested stage of {item.stage}")
        item.completed_children.add(child)
        item.history.append(f"nested complete: {item.stage}/{child}")
        return item
    def move(self, item, target, context=None):
        context=context or {}
        match=[t for t in self.transitions if t.source==item.stage and t.target==target]
        if not match:
            raise InvalidTransition(
                f"{item.stage} -> {target} is not allowed; allowed: {self.allowed_targets(item.stage)}")
        stage=self.stages[item.stage]
        missing=[c for c in stage.required_children if c not in item.completed_children]
        if missing:
            raise GuardRejected(f"nested stages incomplete in {item.stage}: {missing}")
        t=match[0]
        if t.guard is not None and not t.guard(context):
            raise GuardRejected(f"guard '{t.guard_name or 'unnamed'}' rejected {item.stage}->{target}")
        old=item.stage; item.stage=target; item.completed_children=set()
        item.history.append(f"{old} -> {target}")
        return item

def sample_blueprint():
    """Fictional NorthHarvest feature-delivery blueprint."""
    return Blueprint(
        "northharvest-feature",
        stages=[
            Stage("intake"),
            Stage("design", children=[Stage("draft"),Stage("review")],
                  required_children=["draft","review"]),
            Stage("build", children=[Stage("code"),Stage("unit-tests")],
                  required_children=["code","unit-tests"]),
            Stage("verify"), Stage("release"), Stage("done"), Stage("blocked"),
        ],
        transitions=[
            Transition("intake","design"),
            Transition("design","build", guard=lambda c: c.get("design_approved") is True,
                       guard_name="design_approved"),
            Transition("build","verify"),
            Transition("verify","release", guard=lambda c: c.get("tests_passed") is True,
                       guard_name="tests_passed"),
            Transition("verify","build"),          # rework loop, explicitly allowed
            Transition("release","done"),
            Transition("intake","blocked"), Transition("design","blocked"),
            Transition("build","blocked"), Transition("blocked","intake"),
        ], start="intake")
