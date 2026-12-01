"""Assign ready tasks to eligible routes within the supplied concurrency limits."""

import argparse
from collections import deque
from fractions import Fraction
import json
from pathlib import Path
import sys


def index_by_id(items):
    indexed = {}
    for item in items:
        item_id = item["id"]
        if not isinstance(item_id, str) or not item_id or item_id in indexed:
            raise ValueError(f"invalid or duplicate ID: {item_id!r}")
        indexed[item_id] = item
    return indexed


def integer(value, name, minimum=0):
    if type(value) is not int or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")
    return value


def plan_dispatch(config):
    pools = index_by_id(config["pools"])
    routes = index_by_id(config["routes"])
    tasks = index_by_id(config["tasks"])
    assignments = {}
    pool_tasks = {pool_id: [] for pool_id in pools}
    limits = {}
    active = {}
    for pool_id, pool in pools.items():
        limit = pool.get("limit")
        limits[pool_id] = 1 if limit is None else integer(limit, f"{pool_id} limit")
        active[pool_id] = integer(pool.get("active", 0), f"{pool_id} active")
    route_pools = {route_id: route["pool"] for route_id, route in routes.items()}
    route_costs = {
        route_id: integer(route.get("cost_rank", 2), f"{route_id} cost rank")
        for route_id, route in routes.items()
    }
    for pool_id in route_pools.values():
        if pool_id not in pools:
            raise ValueError(f"unknown concurrency pool: {pool_id!r}")

    candidates = {}
    for task_id, task in tasks.items():
        ranked = {}
        for tier, route_ids in enumerate(task["candidate_tiers"]):
            for route_id in route_ids:
                if route_id not in routes or route_id in ranked:
                    raise ValueError(f"unknown or duplicate route {route_id!r} for {task_id!r}")
                ranked[route_id] = (tier, len(ranked))
        candidates[task_id] = ranked

    def used(pool_id):
        return active[pool_id] + len(pool_tasks[pool_id])

    def has_room(pool_id):
        return not pools[pool_id].get("paused", False) and used(pool_id) < limits[pool_id]

    def preference(task_id, route_id):
        tier, order = candidates[task_id][route_id]
        pool_id = route_pools[route_id]
        load = Fraction(used(pool_id) + 1, max(1, limits[pool_id]))
        return tier, load, route_costs[route_id], order

    def assign(task_id, route_id):
        if task_id in assignments:
            old_pool = route_pools[assignments[task_id]]
            pool_tasks[old_pool].remove(task_id)
        assignments[task_id] = route_id
        pool_tasks[route_pools[route_id]].append(task_id)

    def place(start):
        # Find a free slot, moving only proposed assignments in this batch.
        pending = deque([start])
        previous = {start: None}
        visited_pools = set()
        while pending:
            task_id = pending.popleft()
            for route_id in sorted(candidates[task_id], key=lambda route: preference(task_id, route)):
                pool_id = route_pools[route_id]
                if pool_id in visited_pools or pools[pool_id].get("paused", False):
                    continue
                visited_pools.add(pool_id)
                if has_room(pool_id):
                    assign(task_id, route_id)
                    while previous[task_id] is not None:
                        task_id, displaced_route = previous[task_id]
                        assign(task_id, displaced_route)
                    return True
                if limits[pool_id] > active[pool_id]:
                    for other_task in pool_tasks[pool_id]:
                        if other_task not in previous:
                            previous[other_task] = (task_id, route_id)
                            pending.append(other_task)
        return False

    ordered_tasks = sorted(
        tasks,
        key=lambda task_id: (
            len({route_pools[route_id] for route_id in candidates[task_id]}),
            -integer(tasks[task_id].get("priority", 0), f"{task_id} priority"),
        ),
    )
    queued = []
    for task_id in ordered_tasks:
        if not place(task_id):
            reason = "waiting_capacity" if candidates[task_id] else "no_eligible_route"
            queued.append({"task": task_id, "reason": reason})

    return {
        "assignments": [
            {"task": task_id, "route": assignments[task_id], "pool": route_pools[assignments[task_id]]}
            for task_id in ordered_tasks if task_id in assignments
        ],
        "queued": queued,
        "pools": [
            {
                "id": pool_id,
                "limit": limits[pool_id],
                "assumed_limit": pools[pool_id].get("limit") is None,
                "active": active[pool_id],
                "planned": len(pool_tasks[pool_id]),
                "free": max(0, limits[pool_id] - used(pool_id)) if not pools[pool_id].get("paused", False) else 0,
            }
            for pool_id in pools
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path, help="UTF-8 JSON with pools, routes and ready tasks")
    args = parser.parse_args()
    try:
        config = json.loads(args.config.read_text(encoding="utf-8-sig"))
        print(json.dumps(plan_dispatch(config), ensure_ascii=True))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print(f"Unable to plan dispatch: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
