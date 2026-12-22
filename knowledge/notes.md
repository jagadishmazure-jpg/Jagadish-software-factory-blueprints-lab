# Knowledge notes — blueprints
- Stage = a named state with entry/exit meaning. Transition = an allowed move, optionally guarded.
- Nested stage = a sub-state inside a parent; required children gate the parent exit.
- Design rule: make illegal states unrepresentable where possible, and reject illegal moves loudly.
- Azure-first production shape (shown, not run): container on Azure Container Apps or AKS,
  state in Azure SQL / Cosmos DB, events to Event Grid, traces to Application Insights,
  identity via Microsoft Entra ID managed identity, secrets in Key Vault.
- Java comparison: `Stage`/`Transition` dataclasses are like small Java records;
  `InvalidTransition` is like a checked domain exception; guards are like
  `Predicate<Map<String,Object>>` in Java.
