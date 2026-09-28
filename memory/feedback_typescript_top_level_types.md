---
name: TypeScript top-level type aliases for function params
description: Define function parameter types as top-level `type` aliases above the function, never inline in the signature.
type: feedback
originSessionId: 4bc4a5f4-36aa-4354-b78a-55a182e24695
---
When writing TypeScript functions in cohesive-app (and across cohesive repos), declare the parameter type as a named `type` alias above the function. Do NOT inline the param shape in the function signature.

**Why:** Matches the existing convention in the codebase (e.g. `backend/services/triage/restart.ts` defines `RestartTriageCampaignJobParams` and `RestartTriageStageParams` as top-level types). Inline param types are noisier in signatures, harder to reuse, and break the established style operator expects when scanning a file.

**How to apply:** Every new function with object-shaped params gets a `type FooParams = { ... }` declaration somewhere above (immediately above the function is fine; near top of file for shared types). Function signature is `params: FooParams`, not the inline `params: {...}` shape.

```ts
// Wrong:
export const fooBar = async (params: {
  campaignId: string;
  triageCampaignJobId: string;
}) => { ... };

// Right:
type FooBarParams = {
  campaignId: string;
  triageCampaignJobId: string;
};

export const fooBar = async (params: FooBarParams) => { ... };
```

Apply this when writing new code. When editing existing inline-typed functions, leave them as-is unless the signature is changing for another reason — don't churn unrelated code.
