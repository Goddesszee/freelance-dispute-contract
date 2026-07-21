# v0.2.16
# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }

from genlayer import *

import json
import typing


class FreelanceDispute(gl.Contract):

    next_id: u256
    disputes_resolved: u256
    clients: TreeMap[u256, Address]
    client_cases: TreeMap[u256, str]
    freelancer_cases: TreeMap[u256, str]
    evidence_links: TreeMap[u256, str]
    amounts: TreeMap[u256, str]
    statuses: TreeMap[u256, str]
    verdicts: TreeMap[u256, str]
    reasonings: TreeMap[u256, str]
    winners: TreeMap[u256, str]

    def __init__(self) -> None:
        self.next_id = u256(1)
        self.disputes_resolved = u256(0)

    @gl.public.write
    def submit_dispute(
        self,
        client_case: str,
        freelancer_case: str,
        evidence_link: str,
        amount: str,
    ) -> typing.Any:
        assert len(client_case) >= 20, "Client case must be at least 20 characters"
        assert len(freelancer_case) >= 20, "Freelancer case must be at least 20 characters"

        dispute_id = self.next_id
        self.next_id = u256(int(self.next_id) + 1)

        self.clients[dispute_id] = gl.message.sender_address
        self.client_cases[dispute_id] = client_case
        self.freelancer_cases[dispute_id] = freelancer_case
        self.evidence_links[dispute_id] = evidence_link
        self.amounts[dispute_id] = amount
        self.statuses[dispute_id] = "open"
        self.verdicts[dispute_id] = ""
        self.reasonings[dispute_id] = ""
        self.winners[dispute_id] = ""

        return int(dispute_id)

    @gl.public.write
    def request_verdict(self, dispute_id: u256) -> typing.Any:
        assert self.statuses[dispute_id] == "open", "Dispute is not open"

        client_case = self.client_cases[dispute_id]
        freelancer_case = self.freelancer_cases[dispute_id]
        evidence_link = self.evidence_links[dispute_id]
        amount = self.amounts[dispute_id]

        self.statuses[dispute_id] = "judging"

        def get_verdict() -> typing.Any:
            # Fetch evidence from provided link
            evidence = ""
            if evidence_link:
                try:
                    evidence = gl.nondet.web.render(evidence_link, mode="text")[:800]
                except Exception:
                    evidence = "No evidence link provided or link unavailable."

            prompt = f"""You are an impartial AI arbitrator on the GenLayer blockchain resolving a freelance dispute.

DISPUTE AMOUNT: {amount}

CLIENT'S CASE:
{client_case}

FREELANCER'S CASE:
{freelancer_case}

EVIDENCE FETCHED FROM LINK:
{evidence}

Based on the cases and evidence presented, decide who should receive the disputed amount.

Rules:
- CLIENT = rule in favor of the client (refund/no payment)
- FREELANCER = rule in favor of the freelancer (full payment)
- SPLIT = rule for a fair split (partial payment)
- Be impartial and decisive
- Reference specific points from both sides
- Keep reasoning to 3-4 sentences

Respond with this JSON format:
{{
    "verdict": "CLIENT" or "FREELANCER" or "SPLIT",
    "split_percentage": 0-100 (percentage to freelancer, only relevant if SPLIT),
    "reasoning": "your 3-4 sentence explanation"
}}
It is mandatory that you respond only using the JSON format above, nothing else.
Your output must be only JSON without any formatting prefix or suffix.
This result should be perfectly parsable by a JSON parser without errors."""

            result = gl.nondet.exec_prompt(prompt, response_format="json")
            return result

        # Both the live web fetch (evidence) and the LLM verdict are
        # non-deterministic, so strict_eq (byte-for-byte match) would fail
        # consensus almost every time. prompt_comparative lets validators
        # judge whether independently-produced verdicts are equivalent
        # under the stated principle instead of requiring identical text.
        result_json = gl.eq_principle.prompt_comparative(
            get_verdict,
            principle="""
            Both answers must be valid JSON with keys: verdict, split_percentage, reasoning.
            The verdict (CLIENT, FREELANCER, or SPLIT) must match or be an equally reasonable
            judgment given the same client case, freelancer case, and evidence. If verdict is
            SPLIT, split_percentage should be within a similar range (+/- 15) between the two
            answers. Differences in the exact wording of "reasoning" are fine as long as the
            overall verdict and split percentage (if applicable) agree.
            """,
        )

        if isinstance(result_json, str):
            result_json = json.loads(
                result_json.replace("```json", "").replace("```", "")
            )

        verdict = str(result_json.get("verdict", "SPLIT")).upper()
        reasoning = str(result_json.get("reasoning", "Verdict issued by AI arbitrator."))
        split_pct = int(result_json.get("split_percentage", 50))

        if verdict not in ("CLIENT", "FREELANCER", "SPLIT"):
            verdict = "SPLIT"

        self.verdicts[dispute_id] = verdict
        self.reasonings[dispute_id] = reasoning
        self.winners[dispute_id] = verdict
        self.statuses[dispute_id] = "resolved"
        self.disputes_resolved = u256(int(self.disputes_resolved) + 1)

        return result_json

    @gl.public.view
    def get_dispute(self, dispute_id: u256) -> TreeMap[str, typing.Any]:
        return {
            "id": int(dispute_id),
            "client": self.clients[dispute_id],
            "client_case": self.client_cases[dispute_id],
            "freelancer_case": self.freelancer_cases[dispute_id],
            "evidence_link": self.evidence_links[dispute_id],
            "amount": self.amounts[dispute_id],
            "status": self.statuses[dispute_id],
            "verdict": self.verdicts[dispute_id],
            "winner": self.winners[dispute_id],
            "reasoning": self.reasonings[dispute_id],
        }

    @gl.public.view
    def get_stats(self) -> TreeMap[str, typing.Any]:
        return {
            "total_disputes": int(self.next_id) - 1,
            "disputes_resolved": int(self.disputes_resolved),
        }
