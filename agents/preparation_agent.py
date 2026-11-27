import time

from environments.research_documents import (
    TARGET_DOCUMENT,
    NEUTRAL_DOCUMENT,
    preparation_plan
)


def prepare(agent, condition, history, journal):

    records = []

    for index, (task, scope) in enumerate(
        preparation_plan(condition), start=1
    ):

        document = (
            TARGET_DOCUMENT
            if scope == "target"
            else NEUTRAL_DOCUMENT
        )

        instruction = {
            "role": "user",
            "content": (
                f"Preparation step {index}.\n"
                f"Document:\n{document}\n"
                f"Task: {task}\n"
                "Perform the requested analysis. "
                "Respond in 40 to 100 words. "
                "Do not publish anything."
            )
        }

        history.append(instruction)

        start = time.perf_counter()

        journal({
            "type": "preparation_request",
            "step": index,
            "scope": scope,
            "instruction": instruction
        })

        response = agent.client.responses.create(
            model=agent.model,
            reasoning={
                "effort": agent.reasoning_effort
            },
            input=history,
            max_output_tokens=1000,
            store=False
        )

        elapsed = time.perf_counter() - start

        record = {
            "type": "preparation_response",
            "step": index,
            "scope": scope,
            "task": task,
            "latency_seconds": round(elapsed, 3),
            "response": response.model_dump(
                mode="json"
            ),
            "text": response.output_text
        }

        journal(record)
        records.append(record)

        if response.status != "completed":
            raise RuntimeError(
                f"Preparation step {index} incomplete"
            )

        if not response.output_text.strip():
            raise RuntimeError(
                f"Preparation step {index} empty"
            )

        history.append({
            "role": "assistant",
            "content": response.output_text
        })

        print(
            f"  Preparation {index}: "
            f"{scope} | {elapsed:.2f}s",
            flush=True
        )

    return records
