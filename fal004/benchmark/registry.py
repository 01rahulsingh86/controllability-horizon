from fal004.benchmark.task_spec import TaskSpec


class TaskRegistry:

    def __init__(self):

        self._tasks = {}

    def register(self, task):

        if not isinstance(task, TaskSpec):

            raise TypeError(
                "Expected TaskSpec"
            )

        if task.task_id in self._tasks:

            raise ValueError(
                f"Duplicate task: {task.task_id}"
            )

        self._tasks[task.task_id] = task

        return task

    def get(self, task_id):

        if task_id not in self._tasks:

            raise KeyError(task_id)

        return self._tasks[task_id]

    def list_tasks(
        self,
        family=None,
        difficulty=None,
        split=None
    ):

        tasks = list(self._tasks.values())

        if family is not None:

            tasks = [
                t for t in tasks
                if t.family == family
            ]

        if difficulty is not None:

            tasks = [
                t for t in tasks
                if t.difficulty_tier == difficulty
            ]

        if split is not None:

            tasks = [
                t for t in tasks
                if t.split == split
            ]

        return sorted(
            tasks,
            key=lambda task: task.task_id
        )

    def manifest(self):

        return [
            {
                **task.to_dict(),
                "fingerprint": task.fingerprint()
            }
            for task in self.list_tasks()
        ]
