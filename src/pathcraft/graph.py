"""Skill graph loaded from skills.json."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SkillNode:
    id: int
    name: str
    parent_id: int | None


class SkillGraph:
    def __init__(self, nodes: list[SkillNode]) -> None:
        self._by_id = {n.id: n for n in nodes}
        self._by_name = {n.name.lower(): n for n in nodes}
        self._children: dict[int | None, list[SkillNode]] = {}
        for node in nodes:
            self._children.setdefault(node.parent_id, []).append(node)

    @classmethod
    def from_json(cls, path: Path) -> SkillGraph:
        raw = json.loads(path.read_text(encoding="utf-8"))
        nodes = [
            SkillNode(id=item["id"], name=item["name"], parent_id=item["parent_id"])
            for item in raw
        ]
        return cls(nodes)

    def get(self, skill_id: int) -> SkillNode | None:
        return self._by_id.get(skill_id)

    def find_by_name(self, name: str) -> SkillNode | None:
        return self._by_name.get(name.lower())

    def all_skills(self) -> list[SkillNode]:
        return sorted(self._by_id.values(), key=lambda n: n.name.lower())

    def children(self, skill_id: int | None) -> list[SkillNode]:
        return list(self._children.get(skill_id, []))

    def ancestors(self, skill_id: int) -> list[SkillNode]:
        result: list[SkillNode] = []
        current = self.get(skill_id)
        while current and current.parent_id is not None:
            parent = self.get(current.parent_id)
            if parent is None:
                break
            result.append(parent)
            current = parent
        return result

    def prerequisites(self, skill_id: int) -> list[SkillNode]:
        """Parent chain root-first, then the skill itself."""
        chain = list(reversed(self.ancestors(skill_id)))
        node = self.get(skill_id)
        if node:
            chain.append(node)
        return chain
