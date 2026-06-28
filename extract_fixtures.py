import json
from pathlib import Path

def extract():
    file_path = Path("data") / "raw" / "candidates.jsonl"
    
    cand_53076 = None
    cand_81937 = None
    
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            data = json.loads(line)
            if data.get("candidate_id") == "CAND_0053076":
                cand_53076 = data
            elif data.get("candidate_id") == "CAND_0081937":
                cand_81937 = data
            
            if cand_53076 and cand_81937:
                break
                
    if cand_53076:
        with open(Path("tests") / "fixtures" / "cand_0053076_fixture.json", "w", encoding="utf-8") as f:
            json.dump(cand_53076, f, indent=2)
            
    if cand_81937:
        with open(Path("tests") / "fixtures" / "cand_0081937_fixture.json", "w", encoding="utf-8") as f:
            json.dump(cand_81937, f, indent=2)

if __name__ == "__main__":
    extract()
