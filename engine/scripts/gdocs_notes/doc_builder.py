from typing import List, Tuple


class GdocsOpBuilder:
    """Builds gdocs mutate batch []docBatchOp array + records bold/bullet ranges relative to start_index."""

    def __init__(self, start_index: int):
        self.start = start_index
        self.cursor = start_index
        self.ops: List[dict] = []
        self.bullet_ranges: List[Tuple[int, int]] = []
        self.bold_ranges: List[Tuple[int, int]] = []

    @staticmethod
    def _u16(s: str) -> int:
        return len(s.encode("utf-16-le")) // 2

    def add_heading(self, text: str, level: int):
        self.ops.append({"op": "heading", "text": text, "level": str(level)})
        self.cursor += self._u16(text + "\n")

    def add_para(self, segments: List[Tuple[str, bool]]):
        full = "".join(t for t, _ in segments)
        cur = self.cursor
        for t, is_bold in segments:
            ln = self._u16(t)
            if is_bold and ln > 0:
                self.bold_ranges.append((cur, cur + ln))
            cur += ln
        self.ops.append({"op": "append", "text": full})
        self.cursor += self._u16(full + "\n")

    def add_bullets(self, items: List[List[Tuple[str, bool]]]):
        b_start = self.cursor
        for segs in items:
            self.add_para(segs)
        b_end = self.cursor
        self.bullet_ranges.append((b_start, b_end))
