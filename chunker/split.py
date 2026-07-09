"""Sentence-aware chunking with character overlap."""

import re
from dataclasses import dataclass

SENTENCE_END = re.compile(r'''(?<=[.!?])["')\]]*\s+''')


@dataclass(frozen=True)
class Chunk:
    """One emitted window of text."""

    index: int
    text: str


def split_sentences(text):
    """Split text into sentences, keeping closing quotes with the sentence."""
    parts = []
    cursor = 0
    for match in SENTENCE_END.finditer(text):
        piece = text[cursor:match.end()].strip()
        if piece:
            parts.append(piece)
        cursor = match.end()
    tail = text[cursor:].strip()
    if tail:
        parts.append(tail)
    return parts


def _tail(sentences, overlap):
    """Return the trailing sentences that fit within overlap characters."""
    kept = []
    total = 0
    for sentence in reversed(sentences):
        extra = len(sentence) + (1 if kept else 0)
        if total + extra > overlap:
            break
        kept.insert(0, sentence)
        total += extra
    return kept, total


def _emit(pieces, buf):
    """Append a joined chunk unless it repeats the previous one."""
    piece = " ".join(buf)
    if piece and (not pieces or pieces[-1] != piece):
        pieces.append(piece)


def chunk_text(text, size=1200, overlap=150):
    """Split text into chunks of at most size characters with sentence overlap."""
    if size <= 0:
        raise ValueError("size must be positive")
    if overlap < 0 or overlap >= size:
        raise ValueError("overlap must be >= 0 and smaller than size")
    sentences = split_sentences(text)
    pieces = []
    buf = []
    length = 0
    for sentence in sentences:
        addition = len(sentence) + (1 if buf else 0)
        while buf and length + addition > size:
            _emit(pieces, buf)
            trimmed, trimmed_len = _tail(buf, overlap)
            if trimmed == buf:
                trimmed, trimmed_len = [], 0
            buf, length = trimmed, trimmed_len
            addition = len(sentence) + (1 if buf else 0)
        buf.append(sentence)
        length += addition
    if buf:
        _emit(pieces, buf)
    return [Chunk(index, piece) for index, piece in enumerate(pieces)]
