# FreelanceDispute

An AI-powered freelance dispute resolution contract on GenLayer Bradbury Testnet. No judges, no middlemen — just trustless AI arbitration on-chain.

## Live Contract
🔗 [View on GenLayer Studio](https://studio.genlayer.com/?import-contract=0x74a6e8c0eD42099F52D255f3786f14E8913Fd77D)

## What it does
- Client and freelancer both submit their side of the dispute on-chain
- Contract fetches live evidence from any provided URL
- 5 AI validator nodes independently analyze both cases and reach consensus
- Issues a binding verdict: **CLIENT**, **FREELANCER**, or **SPLIT**
- Full reasoning is stored on-chain for transparency

## Why it matters
Freelance disputes cost billions annually on platforms like Upwork and Fiverr. FreelanceDispute offers a trustless, decentralized alternative — no human bias, no platform favoritism, just AI consensus.

## Contract Methods

### Write
- `submit_dispute(client_case, freelancer_case, evidence_link, amount)` — Opens a new dispute
- `request_verdict(dispute_id)` — Triggers AI arbitration

### Read
- `get_dispute(dispute_id)` — Returns full dispute details and verdict
- `get_stats()` — Returns total disputes and resolved count

## Tech Stack
- GenLayer Intelligent Contract (Python)
- GenLayer Bradbury Testnet
- `gl.nondet.web.render()` — Live evidence fetching
- `gl.nondet.exec_prompt()` — AI reasoning
- `gl.eq_principle.strict_eq` — 5-validator consensus
