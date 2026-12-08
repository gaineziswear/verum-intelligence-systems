from concurrent.futures import ThreadPoolExecutor, as_completed
from verum_intelligence.agents.provider import AgentProvider

ROLES = {"researcher": "Extract claims, identify missing evidence, and distinguish facts from assumptions.", "domain_analyst": "Assess the supplied material from the relevant domain perspective.", "quant_reviewer": "Check probability language, base rates, model assumptions, and uncertainty."}

class AgentCoordinator:
    """Runs bounded advisory agents; outputs never execute external actions."""
    def __init__(self, provider: AgentProvider): self.provider = provider
    def review(self, question: str, context: str) -> dict:
        if not question.strip() or not context.strip(): raise ValueError("Both question and context are required.")
        def run_role(role, instruction):
            answer = self.provider.complete(system="You are a specialist analyst in VERUM Intelligence Systems. Use only supplied context; do not invent sources or facts. State uncertainty and missing evidence. Do not recommend or execute bets. Your role: " + instruction, user=f"Question: {question}\n\nSupplied context:\n{context}")
            return role, answer
        opinions = {}
        with ThreadPoolExecutor(max_workers=len(ROLES)) as pool:
            futures = [pool.submit(run_role, role, instruction) for role, instruction in ROLES.items()]
            for future in as_completed(futures):
                role, answer = future.result(); opinions[role] = answer
        red_team = self.provider.complete(system="You are VERUM's red-team reviewer. Challenge unsupported claims, correlated assumptions, missing data, and overconfidence. Never invent evidence.", user=f"Question: {question}\n\nAgent opinions:\n{opinions}")
        synthesis = self.provider.complete(system="You are VERUM's synthesis editor. Reconcile specialist views and red-team critique. Separate facts, assumptions, and uncertainty. Do not turn opinions into guarantees or execute actions.", user=f"Question: {question}\n\nOpinions:\n{opinions}\n\nRed-team critique:\n{red_team}")
        return {"question": question, "opinions": opinions, "red_team": red_team, "synthesis": synthesis, "execution_authority": "none"}
