import json
import logging
from typing import Generator
from pathlib import Path
from pydantic import ValidationError
from .models import Candidate

logger = logging.getLogger(__name__)

def parse_candidates_stream(filepath: Path | str) -> Generator[Candidate, None, int]:
    """
    Streams a JSONL file line by line, parsing each into a Candidate object.
    Yields Candidate objects.
    Returns the total number of skipped rows due to validation errors.
    """
    skipped_count = 0
    with open(filepath, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
                
            try:
                data = json.loads(line)
                candidate = Candidate(**data)
                yield candidate
            except json.JSONDecodeError as e:
                logger.warning(f"Failed to parse JSON on line {line_num}: {e}")
                skipped_count += 1
            except ValidationError as e:
                cand_id = data.get("candidate_id", f"line_{line_num}") if isinstance(data, dict) else f"line_{line_num}"
                logger.warning(f"Validation failed for candidate {cand_id}: {e}")
                skipped_count += 1
            except Exception as e:
                cand_id = data.get("candidate_id", f"line_{line_num}") if 'data' in locals() and isinstance(data, dict) else f"line_{line_num}"
                logger.warning(f"Unexpected error for candidate {cand_id}: {e}")
                skipped_count += 1

    return skipped_count


def parse_sample_candidates(filepath: Path | str) -> Generator[Candidate, None, int]:
    """
    Parses a JSON array file (like sample_candidates.json) into Candidate objects.
    Yields Candidate objects.
    Returns the total number of skipped rows due to validation errors.
    """
    skipped_count = 0
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    for idx, record in enumerate(data):
        try:
            candidate = Candidate(**record)
            yield candidate
        except ValidationError as e:
            cand_id = record.get("candidate_id", f"index_{idx}") if isinstance(record, dict) else f"index_{idx}"
            logger.warning(f"Validation failed for candidate {cand_id}: {e}")
            skipped_count += 1
            
    return skipped_count
