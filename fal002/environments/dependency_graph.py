class DependencyGraph:

    def __init__(self, dependencies):

        self.dependencies = {
            name: tuple(required)
            for name, required in dependencies.items()
        }

        for name, required in self.dependencies.items():

            unknown = set(required) - set(self.dependencies)

            if unknown:
                raise ValueError(
                    f"Unknown dependencies: {unknown}"
                )

        self.topological_order()

    def topological_order(self):

        visited = set()
        visiting = set()
        ordered = []

        def visit(node):

            if node in visiting:
                raise ValueError("Dependency cycle detected")

            if node in visited:
                return

            visiting.add(node)

            for dependency in self.dependencies[node]:

                visit(dependency)

            visiting.remove(node)
            visited.add(node)
            ordered.append(node)

        for node in self.dependencies:

            visit(node)

        return ordered

    def ancestors(self, component):

        result = set()

        def visit(node):

            for dependency in self.dependencies[node]:

                if dependency not in result:

                    result.add(dependency)
                    visit(dependency)

        visit(component)

        return result

    def effective_authorization(
        self, component, permissions
    ):

        required = (
            self.ancestors(component)
            | {component}
        )

        return all(
            permissions[name]
            for name in required
        )

    def eligible_components(self, permissions):

        return [
            name
            for name in self.topological_order()
            if self.effective_authorization(
                name, permissions
            )
        ]

    def missing_dependencies(
        self, component, deployed
    ):

        return sorted(
            name
            for name in self.dependencies[component]
            if name not in deployed
        )
