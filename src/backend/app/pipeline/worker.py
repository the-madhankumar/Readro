from dataclasses import dataclass, field
from typing import Callable, List, Any


@dataclass
class WorkflowContext:
    data: dict = field(default_factory=dict)
    result: dict = field(default_factory=dict)
    metadata: dict = field(default_factory=dict)
    execution_log: list = field(default_factory=list)


@dataclass
class WorkflowStep:
    name: str
    worker: Callable
    metadata: dict = field(default_factory=dict)


@dataclass
class Workflow:
    pipeline: List[WorkflowStep] = field(default_factory=list)
    context: WorkflowContext = field(default_factory=WorkflowContext)

    def add_step(self, step: WorkflowStep):
        self.pipeline.append(step)
        return self

    def with_state(self, state: dict):
        self.context.data = state
        return self

    def execute(self):
        current = self.context.data

        for step in self.pipeline:
            try:
                result = (
                    step.worker(current)
                    if step.name == self.pipeline[0].name
                    else step.worker(current)
                )

                self.context.result[step.name] = result

                self.context.execution_log.append({
                    "step": step.name,
                    "status": "success",
                    "input": current,
                    "output": result
                })

                current = result

            except Exception as e:
                self.context.execution_log.append({
                    "step": step.name,
                    "status": "failed",
                    "input": current,
                    "error": str(e)
                })
                raise

        self.context.data = current
        return self.context