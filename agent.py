from collections import deque
import heapq
import math

class SearchAgent:

    def __init__(self):
        self.plan = []
        self.active_algo = "AStar"  # Default algorithm
    def manhattan_distance(self, pos, goal):
            x1, y1 = pos
            x2, y2 = goal

            return abs(x1 - x2) + abs(y1 - y2)


    def euclidean_distance(self, pos, goal):
        x1, y1 = pos
        x2, y2 = goal

        return math.sqrt(
            (x1 - x2) ** 2 +
            (y1 - y2) ** 2
        )

    def get_neighbors(self, state, grid_size, walls):
        x, y = state
        width, height = grid_size

        moves = [
            ("Up", (x, y + 1)),
            ("Down", (x, y - 1)),
            ("Left", (x - 1, y)),
            ("Right", (x + 1, y))
        ]

        neighbors = []

        for action, new_state in moves:
            nx, ny = new_state

            if (
                0 <= nx < width
                and 0 <= ny < height
                and new_state not in walls
            ):
                neighbors.append((new_state, action))

        return neighbors

    def bfs_search(self, start, goal, grid_size, walls):
        frontier = deque()
        frontier.append((start, []))

        reached = {start}

        while frontier:
            state, path = frontier.popleft()

            if state == goal:
                return path

            for new_state, action in self.get_neighbors(
                state,
                grid_size,
                walls
            ):
                if new_state not in reached:
                    reached.add(new_state)

                    frontier.append(
                        (
                            new_state,
                            path + [action]
                        )
                    )

        return []

    def dfs_search(self, start, goal, grid_size, walls):
        frontier = []
        frontier.append((start, []))

        reached = {start}

        while frontier:
            state, path = frontier.pop()

            if state == goal:
                return path

            for new_state, action in self.get_neighbors(
                state,
                grid_size,
                walls
            ):
                if new_state not in reached:
                    reached.add(new_state)

                    frontier.append(
                        (
                            new_state,
                            path + [action]
                        )
                    )

        return []

    def ucs_search(self, start, goal, grid_size, walls):
        frontier = []

        heapq.heappush(
            frontier,
            (
                0,
                start,
                []
            )
        )

        reached = {
            start: 0
        }

        while frontier:
            cost, state, path = heapq.heappop(frontier)

            if state == goal:
                return path

            for new_state, action in self.get_neighbors(
                state,
                grid_size,
                walls
            ):
                new_cost = cost + 1

                if (
                    new_state not in reached
                    or new_cost < reached[new_state]
                ):
                    reached[new_state] = new_cost

                    heapq.heappush(
                        frontier,
                        (
                            new_cost,
                            new_state,
                            path + [action]
                        )
                    )

        return []
    def astar_search(
        self,
        start_pos,
        goal_pos,
        walls,
        grid_size,
        heuristic_type="manhattan"
    ):

        frontier = []

        reached_states = set()

        # Choose heuristic
        if heuristic_type == "euclidean":

            h_start = self.euclidean_distance(
                start_pos,
                goal_pos
            )

        else:

            h_start = self.manhattan_distance(
                start_pos,
                goal_pos
            )

        g_start = 0
        f_start = g_start + h_start

        # Tuple:
        # (f_cost, g_cost, current_pos, path_taken)

        heapq.heappush(
            frontier,
            (
                f_start,
                g_start,
                start_pos,
                []
            )
        )

        while frontier:

            f_cost, g_cost, current_pos, path_taken = (
                heapq.heappop(frontier)
            )

            # Goal test
            if current_pos == goal_pos:
                return path_taken

            # Skip if already explored
            if current_pos in reached_states:
                continue

            reached_states.add(
                current_pos
            )

            # Expand neighbours
            for new_state, action in self.get_neighbors(
                current_pos,
                grid_size,
                walls
            ):

                if new_state in reached_states:
                    continue

                # Every move costs 1
                new_g = g_cost + 1

                if heuristic_type == "euclidean":

                    new_h = self.euclidean_distance(
                        new_state,
                        goal_pos
                    )

                else:

                    new_h = self.manhattan_distance(
                        new_state,
                        goal_pos
                    )

                new_f = new_g + new_h

                new_path = (
                    path_taken + [action]
                )

                heapq.heappush(
                    frontier,
                    (
                        new_f,
                        new_g,
                        new_state,
                        new_path
                    )
                )

        return []
    def sense_and_act(self, percept):

        current_position = tuple(
            percept["agent_pos"]
        )

        grid_size = percept["grid_size"]

        walls = set(
            percept["walls"]
        )

        all_food = percept["all_food"]

        if percept["food_here"]:
            self.plan = []
            return "Eat"

        if not all_food:
            return "Stay"

        if not self.plan:

            goal = min(
                all_food,
                key=lambda food:
                    abs(food[0] - current_position[0])
                    +
                    abs(food[1] - current_position[1])
            )

            print(
                f"{self.active_algo}: "
                f"{current_position} -> {goal}"
            )

            if self.active_algo == "BFS":

                self.plan = self.bfs_search(
                    current_position,
                    goal,
                    grid_size,
                    walls
                )

            elif self.active_algo == "DFS":

                self.plan = self.dfs_search(
                    current_position,
                    goal,
                    grid_size,
                    walls
                )

            elif self.active_algo == "UCS":

                self.plan = self.ucs_search(
                    current_position,
                    goal,
                    grid_size,
                    walls
                )
            
            elif self.active_algo == "AStar":

                self.plan = self.astar_search(
                    current_position,
                    goal,
                    walls,
                    grid_size,
                    heuristic_type="euclidean"  # Change to "manhattan" if desired 
                )

            print("Plan:", self.plan)


        if self.plan:
            return self.plan.pop(0)
        

        return "Stay"


      