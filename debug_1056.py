from tests.unit.test_wrong_domain_gate import get_cand_1056
from src.honeypots.gates.wrong_domain_gate import check_wrong_domain_gate, evaluate_gate

cand = get_cand_1056()
res = check_wrong_domain_gate(cand)
print(res)
print("Is Gated:", evaluate_gate(cand))
