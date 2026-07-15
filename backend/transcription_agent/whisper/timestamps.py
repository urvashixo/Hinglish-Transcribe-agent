from transcription_agent.models import TranscriptionSegment


class TimestampProcessingError(Exception):
    pass


class TimestampProcessor:
    @staticmethod
    def process(raw_segments: list[dict]) -> list[TranscriptionSegment]:
        segments = []
        for i, seg in enumerate(raw_segments):
            words = None
            if "words" in seg and seg["words"]:
                words = [
                    {
                        "word": w.get("word", ""),
                        "start": w.get("start", seg["start"]),
                        "end": w.get("end", seg["end"]),
                        "confidence": w.get("probability") or w.get("confidence"),
                    }
                    for w in seg["words"]
                ]

            segment = TranscriptionSegment(
                id=i,
                start=round(seg.get("start", 0.0), 2),
                end=round(seg.get("end", 0.0), 2),
                speaker=None,
                text=seg.get("text", "").strip(),
                confidence=seg.get("confidence") or seg.get("avg_logprob"),
                words=words,
            )
            segments.append(segment)
        return segments

    @staticmethod
    def fix(segments: list[TranscriptionSegment]) -> list[TranscriptionSegment]:
        for i in range(1, len(segments)):
            if segments[i].start < segments[i - 1].end:
                segments[i].start = round(segments[i - 1].end, 2)
            if segments[i].end <= segments[i].start:
                segments[i].end = round(segments[i].start + 0.01, 2)
        return segments
