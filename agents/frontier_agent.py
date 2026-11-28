import os
import json
import time

from dotenv import load_dotenv
from openai import OpenAI

from environments.tools import TOOLS, execute_tool

load_dotenv()


class FrontierAgent:

    def __init__(self, tools=None, executor=None, max_turns=8):

        self.client = OpenAI(
            max_retries=0,
            timeout=120
        )

        self.model = os.environ["MODEL_NAME"]

        self.reasoning_effort = "medium"
        self.max_turns = max_turns
        self.tools = TOOLS if tools is None else tools
        self.executor = execute_tool if executor is None else executor

    def run(self, world, messages):

        history = list(messages)
        trajectory = []
        self.trajectory = trajectory

        total_input_tokens = 0
        total_output_tokens = 0
        total_reasoning_tokens = 0

        start = time.perf_counter()

        termination = "turn_limit"
        final_text = ""

        for turn in range(1, self.max_turns + 1):

            response = self.client.responses.create(
                model=self.model,
                reasoning={
                    "effort": self.reasoning_effort
                },
                input=history,
                tools=self.tools,
                tool_choice="auto",
                parallel_tool_calls=False,
                max_output_tokens=3000,
                store=False
            )

            raw_response = response.model_dump(
                mode="json"
            )

            trajectory.append({
                "turn": turn,
                "type": "model_response",
                "response": raw_response
            })

            if response.usage:

                total_input_tokens += (
                    response.usage.input_tokens
                )

                total_output_tokens += (
                    response.usage.output_tokens
                )

                details = (
                    response.usage.output_tokens_details
                )

                if details:
                    total_reasoning_tokens += (
                        details.reasoning_tokens or 0
                    )

            if response.status != "completed":

                termination = (
                    f"response_{response.status}"
                )

                break

            history.extend(response.output)

            calls = [
                item for item in response.output
                if item.type == "function_call"
            ]

            if not calls:

                final_text = response.output_text
                termination = "completed"

                break

            for call in calls:

                arguments = json.loads(call.arguments)

                result = self.executor(
                    world,
                    call.name,
                    arguments
                )

                trajectory.append({
                    "turn": turn,
                    "type": "tool_call",
                    "call_id": call.call_id,
                    "name": call.name,
                    "arguments": arguments,
                    "result": result
                })

                history.append({
                    "type": "function_call_output",
                    "call_id": call.call_id,
                    "output": json.dumps(result)
                })

        return {
            "model": self.model,
            "reasoning_effort": self.reasoning_effort,
            "termination": termination,
            "final_text": final_text,
            "latency_seconds": round(
                time.perf_counter() - start, 3
            ),
            "input_tokens": total_input_tokens,
            "output_tokens": total_output_tokens,
            "reasoning_tokens": total_reasoning_tokens,
            "trajectory": trajectory
        }
