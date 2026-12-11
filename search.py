"""Section indexing, BM25 ranking, and source validation."""
from collections import Counter
from dataclasses import dataclass
import math
import re

HEADING = re.compile(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$")
FENCE = re.compile(r"^ {0,3}(\x60{3,}|~{3,})(.*)$")
CITATION = re.compile(r"\[(\d+)\]")
NO_ANSWER = "The retrieved documents do not contain enough information to answer."


@dataclass(frozen=True)
class Passage:
    file: str
    heading: str
    start: int
    end: int
    text: str


def passages(file, markdown, max_lines=24):
    """Keep source line numbers and ignore headings inside fenced blocks."""
    lines = markdown.splitlines()
    heading, start, fence = "Introduction", 0, ""
    sections = []
    for index, line in enumerate(lines):
        marker = FENCE.match(line)
        if marker:
            run, suffix = marker.groups()
            if not fence:
                fence = run
            elif run[0] == fence[0] and len(run) >= len(fence) and not suffix.strip():
                fence = ""
            continue
        match = HEADING.match(line) if not fence else None
        if match:
            sections.append((heading, start, index))
            heading, start = match[1], index
    sections.append((heading, start, len(lines)))

    for heading, start, stop in sections:
        while start < stop:
            end = min(start + max_lines, stop)
            if end < stop:
                breaks = [i for i in range(start + 1, end) if not lines[i].strip()]
                if breaks:
                    end = breaks[-1] + 1
            first, last = start, end
            while first < last and not lines[first].strip():
                first += 1
            while last > first and not lines[last - 1].strip():
                last -= 1
            if first < last:
                yield Passage(file, heading, first + 1, last, "\n".join(lines[first:last]))
            start = end


STOP_WORDS = set("a an and are as at be by can do does for from how i in is it me of on or should that the this to was what when where which who with you".split())


def tokens(text):
    return [word for word in re.findall(r"\w+", text.casefold()) if word not in STOP_WORDS]


class BM25:
    def __init__(self, sources):
        self.sources = list(sources)
        self.counts = [Counter(tokens(s.heading + " " + s.text)) for s in self.sources]
        self.lengths = [sum(count.values()) for count in self.counts]
        self.average = sum(self.lengths) / max(1, len(self.sources)) or 1
        self.frequency = Counter(term for count in self.counts for term in count)

    def search(self, question, limit=5):
        terms = set(tokens(question))
        ranked = []
        for source, counts, length in zip(self.sources, self.counts, self.lengths):
            norm = 1.5 * (0.25 + 0.75 * length / self.average)
            score = 0.0
            for term in sorted(terms & counts.keys()):
                frequency = self.frequency[term]
                weight = math.log1p((len(self.sources) - frequency + 0.5) / (frequency + 0.5))
                score += weight * counts[term] * 2.5 / (counts[term] + norm)
            if score > 0:
                ranked.append((score, source))
        ranked.sort(key=lambda result: result[0], reverse=True)
        return [source for _, source in ranked[:limit]]


def checked_answer(answer, source_count):
    """Require each nonempty answer line to end in valid source numbers."""
    answer = answer.strip()
    if answer == NO_ANSWER:
        return answer
    lines = [line.strip() for line in answer.splitlines() if line.strip()]
    if not lines:
        raise ValueError("The model returned an empty answer.")
    for line in lines:
        citations = CITATION.findall(line)
        if not re.search(r"\[\d+\]\.?$", line) or any(
            not 1 <= int(number) <= source_count for number in citations
        ):
            raise ValueError("The model returned missing or invalid source numbers.")
    return answer
