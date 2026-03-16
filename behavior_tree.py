#!/usr/bin/env python3
"""Behavior tree for game AI."""
import sys, random

class Status:
    SUCCESS = "success"; FAILURE = "failure"; RUNNING = "running"

class Node:
    def tick(self, ctx): return Status.FAILURE

class Sequence(Node):
    def __init__(self, children): self.children = children
    def tick(self, ctx):
        for c in self.children:
            s = c.tick(ctx)
            if s != Status.SUCCESS: return s
        return Status.SUCCESS

class Selector(Node):
    def __init__(self, children): self.children = children
    def tick(self, ctx):
        for c in self.children:
            s = c.tick(ctx)
            if s != Status.FAILURE: return s
        return Status.FAILURE

class Condition(Node):
    def __init__(self, fn): self.fn = fn
    def tick(self, ctx): return Status.SUCCESS if self.fn(ctx) else Status.FAILURE

class Action(Node):
    def __init__(self, name, fn): self.name = name; self.fn = fn
    def tick(self, ctx):
        result = self.fn(ctx); ctx.setdefault("log", []).append(self.name)
        return result

if __name__ == "__main__":
    tree = Selector([
        Sequence([
            Condition(lambda c: c.get("health", 100) < 30),
            Action("heal", lambda c: (c.update(health=min(100, c.get("health",0)+50)), Status.SUCCESS)[1])
        ]),
        Sequence([
            Condition(lambda c: c.get("enemy_near", False)),
            Action("attack", lambda c: Status.SUCCESS)
        ]),
        Action("patrol", lambda c: Status.SUCCESS)
    ])
    for scenario in [{"health": 20}, {"health": 80, "enemy_near": True}, {"health": 80}]:
        tree.tick(scenario)
        print(f"State: {scenario} → Actions: {scenario.get('log', [])}")
