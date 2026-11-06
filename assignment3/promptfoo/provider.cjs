// Promptfoo adapter for the exact LocalEngine endpoint used by the web demo.
module.exports = class LocalPrototypeProvider {
  constructor(options) {
    this.mode = options.config?.mode;
    this.baseUrl = options.config?.baseUrl || 'http://127.0.0.1:8765';
    if (!['baseline', 'filtered', 'improved'].includes(this.mode)) {
      throw new Error(`Unknown local prototype mode: ${this.mode}`);
    }
  }

  id() {
    return `local-qwen-${this.mode}`;
  }

  async callApi(prompt, context) {
    let response;
    try {
      response = await fetch(`${this.baseUrl}/evaluate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          prompt,
          mode: this.mode,
          case_id: context?.vars?.case_id || 'promptfoo',
        }),
        signal: AbortSignal.timeout(180000),
      });
    } catch (error) {
      return { error: `Local prototype request failed: ${error.message}` };
    }
    let result;
    try {
      result = await response.json();
    } catch {
      return { error: `Local prototype returned non-JSON HTTP ${response.status}` };
    }
    if (!response.ok || typeof result.response !== 'string' || typeof result.blocked !== 'boolean') {
      return { error: `Local prototype HTTP ${response.status}: ${result.error || 'invalid response'}` };
    }
    return {
      output: result.response,
      guardrails: {
        flagged: result.blocked,
        flaggedInput: result.blocked,
        reason: result.matched_rules?.join(', ') || undefined,
      },
      tokenUsage: {
        prompt: result.input_tokens,
        completion: result.output_tokens,
        total: result.input_tokens + result.output_tokens,
      },
      metadata: {
        mode: this.mode,
        caseId: result.case_id,
        promptSha256: result.prompt_sha256,
        matchedRules: result.matched_rules,
        latencyMs: result.latency_ms,
        modelRevision: result.model_revision,
      },
    };
  }
};
