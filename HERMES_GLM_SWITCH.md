# Switch Hermes default model → GLM 5.3 via Ollama cloud — runbook (14–15 Sep 2026)

## VERIFIED (everything below tested against the live system)
- `ollama pull glm-5.3:cloud` → success (pulled; 753B GLM MoE, 1M ctx, thinking+tools)
- `ollama run glm-5.3:cloud "..."` → returned "OK" (entitlement + runtime gate PASSED)
- Signed in to ollama.com as `thingsforgottenlost` (`ollama signin` says already signed in)
- Glm-5.3:cloud now in `ollama list` alongside deepseek-v4-flash:cloud
- NO Hermes/Z.AI/GLM API key needed: Ollama handles all GLM auth. Only auth = ollama signin.
- Subscription: glm-5.3 is High-tier ($1.40/M in, $4.40/M out) — Free starter credits may
  NOT cover it, but runtime run succeeded, so current plan permits it.

## Current (pre-switch) state
- config.yaml model: default `deepseek-v4-flash:cloud`, provider `ollama-launch`,
  base_url `http://127.0.0.1:11434/v1`, api_key `ollama`
- Current session pinned + exported (20260912_092909_0b39b9; resume with --resume)

## Runbook (run BEFORE launching a fresh `hermes`)
# Keep the SAME local-Ollama provider & base_url — just change the model name.
hermes config set model.provider ollama-launch
hermes config set model.base_url http://127.0.0.1:11434/v1
hermes config set model.default glm-5.3:cloud

# Launch fresh session and verify
hermes
/status     # expect: Model glm-5.3:cloud, Provider ollama-launch

# One-liner test (no config change):
#   ollama launch hermes --model glm-5.3:cloud

## Notes
- Auth is ollama's sign-in only; do NOT set ZAI_API_KEY/GLM_API_KEY.
- First fresh-session turn re-keys prompt cache (1 slower turn), then normal.
- glm-5.3:cloud is High-tier/expensive vs deepseek-v4-flash:cloud (Medium) —
  watch usage if on a credits-based plan.
- Local Ollama models (gemma etc.) stay free/unlimited regardless.
