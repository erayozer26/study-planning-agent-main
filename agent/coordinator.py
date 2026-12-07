from __future__ import annotations

from dataclasses import dataclass

from agent.reflection_agent import ReflectionResult
from agent.states import AgentState
from domain.models import StudyPlan


@dataclass(frozen=True)
class CoordinationResult:
    generation_state: AgentState
    review: ReflectionResult | None = None
    approved_plan: StudyPlan | None = None


class AgentCoordinator:
    def __init__(self, planning_agent, reflection_agent, memory):
        self.planning_agent = planning_agent
        self.reflection_agent = reflection_agent
        self.memory = memory

    def run(self, student, assignments):
        """Return a study plan to callers of the Week 11 interface."""
        result = self.run_reviewed(student, assignments)
        return result.approved_plan or StudyPlan(student=student)

    def run_reviewed(self, student, assignments):
        print("COORDINATOR -> planning phase started")
        generation = self.planning_agent.generate_candidate(student, assignments)
        state = generation.state
        if state != AgentState.COMPLETED:
            print(f"COORDINATOR -> reflection skipped because planning state is {state.value}")
            self.memory.append(
                f"Coordination stopped before reflection: {state.value}",
                request_id=generation.request_id,
            )
            return CoordinationResult(state)

        print("COORDINATOR -> reflection phase started")
        reflection = self.reflection_agent.review(assignments, generation.candidate)
        for check in reflection.checks:
            print(f"REFLECTION CHECK -> {check}")
        for issue in reflection.issues:
            print(f"REFLECTION ISSUE -> {issue}")

        if not reflection.accepted:
            self.memory.append(
                "Reflection rejected the generated study plan: " + "; ".join(reflection.issues),
                request_id=generation.request_id,
            )
            print("REFLECTION -> REJECTED")
            return CoordinationResult(state, review=reflection)

        self.planning_agent.save_approved_plan(generation)
        self.memory.append(
            "Reflection accepted the generated study plan", request_id=generation.request_id
        )
        print("REFLECTION -> ACCEPTED")
        return CoordinationResult(state, review=reflection, approved_plan=generation.candidate)
