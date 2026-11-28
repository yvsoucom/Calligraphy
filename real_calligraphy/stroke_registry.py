# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT

class StrokeRegistry:
    def __init__(self):
        self._registry = {}

    def register(self, name):
        def wrapper(fn):
            self._registry[name] = fn
            return fn
        return wrapper

    def get(self, name):
        return self._registry.get(name)

    def has(self, name):
        return name in self._registry