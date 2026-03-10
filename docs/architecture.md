# Architecture

The repository is organized around a shared analysis core:

- Pydantic schemas define inbound KPI payloads and outbound analysis contracts
- A normalization layer turns raw ratios into comparable metrics
- The analyzer applies weighted benchmarks and produces score, grade, and tier outputs
- HTTP and CLI entrypoints call the same analyzer for consistency

This keeps operational complexity low while making score changes auditable. Finance analysts can trace exactly which metric increased or reduced a unit's rank without reading transport-specific code.
