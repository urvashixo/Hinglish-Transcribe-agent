import time
from datetime import datetime
from pathlib import Path
from typing import Optional

from transcription_agent.config import Config
from transcription_agent.models import TranscriptionResult, TranscriptionMetadata
from transcription_agent.audio.extractor import AudioExtractor
from transcription_agent.audio.preprocessing import AudioPreprocessor
from transcription_agent.audio.silence import SilenceRemover
from transcription_agent.whisper.transcriber import WhisperTranscriber
from transcription_agent.whisper.language import LanguageDetector
from transcription_agent.whisper.timestamps import TimestampProcessor
from transcription_agent.output.json_export import JSONExporter
from transcription_agent.utils.logger import setup_logger
from transcription_agent.utils.helpers import validate_file, clean_temp_files, get_file_size, find_ffmpeg


class TranscriptionPipeline:
    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self.logger = setup_logger("transcription_agent", self.config.log_level)
        find_ffmpeg()
        self.audio_extractor = AudioExtractor()
        self.audio_preprocessor = AudioPreprocessor()
        self.silence_remover = SilenceRemover() if self.config.remove_silence else None
        self.transcriber = WhisperTranscriber(self.config)
        self.language_detector = LanguageDetector()
        self.timestamp_processor = TimestampProcessor()
        self.exporter = JSONExporter()

    def run(
        self, file_path: str, language: Optional[str] = None, export_json: bool = False
    ) -> TranscriptionResult:
        temp_files: list[str] = []
        self.logger.info("Starting transcription pipeline for: %s", file_path)
        start_time = time.time()

        try:
            validate_file(file_path, self.config.max_file_size_mb, self.config.supported_formats)

            audio_path = self.audio_extractor.extract(file_path)
            if audio_path != file_path:
                temp_files.append(audio_path)

            processed_path = self.audio_preprocessor.process(audio_path, self.config.sample_rate)
            if processed_path != audio_path:
                temp_files.append(processed_path)

            if self.silence_remover:
                no_silence_path = self.silence_remover.remove(processed_path)
                if no_silence_path != processed_path:
                    temp_files.append(no_silence_path)
                processed_path = no_silence_path

            if not language:
                detected_language = self.language_detector.detect(processed_path)
                self.logger.info("Detected language: %s", detected_language)
            else:
                detected_language = language

            raw_result = self.transcriber.transcribe(processed_path, language=detected_language)

            duration = raw_result.get("duration", 0.0)
            detected_lang_name = raw_result.get("language", detected_language).title()

            segments = self.timestamp_processor.process(raw_result.get("segments", []))
            segments = self.timestamp_processor.fix(segments)

            full_text = raw_result.get("text", "").strip()
            file_name = Path(file_path).name
            file_size = get_file_size(file_path)
            created_at = datetime.utcnow().isoformat() + "Z"

            metadata = TranscriptionMetadata(
                duration=round(duration, 2),
                language=detected_lang_name,
                model=self.transcriber.model_name,
                created_at=created_at,
                file_name=file_name,
                file_size=file_size,
            )

            result = TranscriptionResult(
                metadata=metadata,
                segments=segments,
                text=full_text,
            )

            if export_json:
                output_path = self.exporter.export(result)
                self.logger.info("Exported JSON to: %s", output_path)

            elapsed = time.time() - start_time
            self.logger.info(
                "Pipeline completed in %.1fs | %d segments | %d chars",
                elapsed, len(segments), len(full_text),
            )

            return result

        except Exception:
            self.logger.exception("Pipeline failed")
            raise
        finally:
            clean_temp_files(temp_files)
