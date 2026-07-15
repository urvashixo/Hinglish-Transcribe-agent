from pathlib import Path
from typing import Optional
from pydub import AudioSegment
from pydub.silence import split_on_silence


class SilenceRemovalError(Exception):
    pass


class SilenceRemover:
    def __init__(self, min_silence_len: int = 500, silence_thresh: int = -40, keep_silence: int = 200):
        self.min_silence_len = min_silence_len
        self.silence_thresh = silence_thresh
        self.keep_silence = keep_silence

    def remove(self, input_path: str, output_path: Optional[str] = None) -> str:
        if output_path is None:
            stem = Path(input_path).stem
            output_path = str(Path(input_path).with_name(f"{stem}_nosilence.wav"))

        try:
            audio = AudioSegment.from_file(input_path)
            chunks = split_on_silence(
                audio,
                min_silence_len=self.min_silence_len,
                silence_thresh=self.silence_thresh,
                keep_silence=self.keep_silence,
            )

            if not chunks:
                raise SilenceRemovalError("Audio is entirely silent")

            combined = AudioSegment.empty()
            for chunk in chunks:
                combined += chunk

            combined.export(output_path, format="wav")
            return output_path
        except SilenceRemovalError:
            raise
        except Exception as e:
            raise SilenceRemovalError(f"Failed to remove silence: {e}")
