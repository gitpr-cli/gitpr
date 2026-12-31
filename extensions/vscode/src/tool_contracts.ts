/**
 * Contract types for the MCP tool payloads consumed by the extension and the
 * Webview. Shapes mirror the real JSON returned by `gitpr-mcp --tool <name>`;
 * captured samples live in `src/test/fixtures/`.
 */

export type ReviewToolResponse =
  | { status: "success"; review: string }
  | { status: "no_changes"; message: string }
  | { status: "error"; message: string };

export type GeneratePrResponse =
  | { status: "success"; commit_message: string; pr_description: string }
  | { status: "no_changes"; message: string }
  | { status: "error"; message: string };

export type GenerateIssueResponse =
  | { status: "success"; title: string; body: string }
  | { status: "no_changes"; message: string }
  | { status: "error"; message: string };

export type CheckBaselineStatus =
  | "new"
  | "existing"
  | "ignored"
  | "accepted_debt"
  | "resolved"
  | null;

export type CheckSeverity = "info" | "warning" | "error";

export interface CheckFindingPayload {
  fingerprint: string;
  rule_id: string;
  category: string;
  file_path: string;
  line_start: number;
  line_end: number;
  severity: CheckSeverity;
  source: string;
  message: string;
  suggestion: string | null;
  baseline_status: CheckBaselineStatus;
  risk_score: number | null;
  provenance: Record<string, unknown>;
}

export interface CheckSummary {
  total: number;
  countable: number;
  errors: number;
  warnings: number;
  info: number;
  new: number;
  existing: number;
  ignored: number;
  accepted_debt: number;
  resolved: number;
}

export interface CheckRisk {
  score: number;
  level: "low" | "medium" | "high" | "critical" | "unknown";
  files_count: number;
}

export interface CheckEnvelopeFields {
  version: string;
  gitpr_version: string;
  fail_on: CheckSeverity;
  output_format: string;
  incomplete: boolean;
  summary: CheckSummary;
  risk: CheckRisk | null;
  warnings: string[];
  findings: CheckFindingPayload[];
}

/**
 * Exception envelope emitted by `run_check` when the pipeline itself throws
 * (four keys only, no summary/risk/version).
 */
export interface CheckExceptionEnvelope {
  status: "error";
  exit_code: 2;
  message: string;
  findings: [];
}

export type CheckEnvelopeResponse =
  | (CheckEnvelopeFields & { status: "success" | "failure"; exit_code: 0 | 1 })
  | (CheckEnvelopeFields & { status: "error"; exit_code: 2 })
  | CheckExceptionEnvelope;

export interface GetGitContextResponse {
  branch: string;
  repository: string;
}

export type DiffPayloadResponse =
  | { status: "changes_found"; diff: string }
  | { status: "no_changes"; message: string };

export type AnalyzeDiffResponse = DiffPayloadResponse;
export type AnalyzeUnstagedDiffResponse = DiffPayloadResponse;
export type GetFullDiffResponse = DiffPayloadResponse;

export type UnstagedFileType = "new" | "modified" | "deleted";

export interface UnstagedFileEntry {
  path: string;
  type: UnstagedFileType;
}

/** Every key is always present; `message` is empty when changes were found. */
export interface ListUnstagedFilesResponse {
  status: "changes_found" | "no_changes";
  new: string[];
  modified: string[];
  deleted: string[];
  files: UnstagedFileEntry[];
  total: number;
  message: string;
}

export type GenerateCommitMessageResponse =
  | { status: "success"; commit_message: string }
  | { status: "no_changes"; message: string }
  | { status: "error"; message: string };

export type FullReviewResponse = ReviewToolResponse;

export type RunLinterResponse =
  | { status: "no_changes"; message: string }
  | {
      status: "success";
      error_count: number;
      warning_count: number;
      errors: string[];
      warnings: string[];
      passed: boolean;
    };

export interface BlameEntryInfo {
  author: string;
  date: string;
  message: string;
}

export interface BlameEntry {
  hash: string;
  info: BlameEntryInfo;
  /** AI classification (normally "ORIGIN" or "REFACTORING"), free-form. */
  status: string;
  reason: string;
  raw_date: string;
}

export type AnalyzeBlameResponse =
  | { status: "success"; entries: BlameEntry[] }
  | { status: "no_data"; message: string }
  | { status: "error"; message: string };

export type FixSafety = "safe" | "review_required" | "experimental";

export interface FixCandidatePayload {
  finding_id: string;
  patch_id: string;
  file_path: string;
  line_start: number;
  line_end: number;
  severity: string;
  category: string;
  message: string;
  safety: FixSafety;
  safety_reason: string;
  confidence: string;
  suggested_test: string;
  /** Unified diff, empty when the patch could not be produced. */
  diff: string;
}

export type ListFixCandidatesResponse =
  | {
      status: "success";
      finding_count: number;
      candidates: FixCandidatePayload[];
    }
  | { status: "no_data"; message: string }
  | { status: "error"; message: string };

export interface LinterOutput {
  errors: string[];
  warnings: string[];
}

export type ReviewDiffOrigin = "local" | "remote_pr";

export type ReviewRemotePrResponse =
  | {
      status: "success";
      pr_number: number;
      pr_url: string;
      head_branch: string | null;
      base_branch: string | null;
      origin: ReviewDiffOrigin;
      linter: LinterOutput;
      warnings: string[];
      review: string;
    }
  | { status: "error"; message: string };

export type BaselineStatusKey =
  | "new"
  | "existing"
  | "resolved"
  | "ignored"
  | "accepted_debt";

export type BaselineChecksumState = "absent" | "ok" | "divergent";

export interface BaselineSettings {
  require_checksum_match: boolean;
  allow_local_overrides: boolean;
  configured_path: string | null;
}

export interface BaselineManifest {
  schema_version: number;
  fingerprint_version: string;
  gitpr_version: string | null;
  policy_name: string | null;
  policy_version: string | null;
  created_at: string | null;
  updated_at: string | null;
  entries: number;
}

export type BaselineCounts = Record<BaselineStatusKey, number>;

export interface BaselineRuleCount {
  rule_id: string;
  count: number;
}

export interface BaselineDecisions {
  suppressed: number;
  accepted_debt: number;
  by_origin: Record<string, number>;
  by_scope: Record<string, number>;
}

export interface BaselineDebtLine {
  fingerprint: string;
  rule_id: string;
  file_path: string;
  line_start: number;
  owner: string | null;
  due_date: string | null;
  reason: string;
  origin: string;
}

export interface BaselineDebt {
  total: number;
  undated: number;
  overdue: BaselineDebtLine[];
}

export type GetBaselineStatusResponse =
  | {
      status: "success";
      path: string;
      exists: boolean;
      usable: boolean;
      enabled: boolean;
      checksum: BaselineChecksumState;
      settings: BaselineSettings;
      manifest: BaselineManifest | null;
      counts: BaselineCounts;
      total: number;
      rules: BaselineRuleCount[];
      decisions: BaselineDecisions;
      debt: BaselineDebt;
      problems: string[];
      warnings: string[];
      counts_note: string;
    }
  | { status: "error"; message: string };

export interface UsageWindow {
  repo: string;
  since: string;
  until: string;
}

export interface UsageSummary {
  total_events: number;
  backfilled_events: number;
  pending_legacy_files: number;
  disk_usage: string;
  path: string;
  db_path: string;
  exists: boolean;
}

export interface UsageCostModel {
  model: string;
  provider: string;
  tokens: number;
  prompt_tokens: number;
  completion_tokens: number;
  cost: number | null;
}

export interface UsageCost {
  currency: string;
  models: UsageCostModel[];
  total: number | null;
  unpriced: string[];
}

export interface TokenTrendDay {
  day: string;
  tokens: number;
  executions: number;
}

export interface TokenTrend {
  days: TokenTrendDay[];
  total_tokens: number;
  peak_tokens: number;
  average_tokens: number;
  sparkline: string;
}

export interface UsageLinterQuality {
  runs: number;
  passed: number;
  warnings: number;
  pass_rate: number | null;
}

export interface UsageMapReduceQuality {
  answered: number;
  chunked: number;
  rate: number | null;
}

export interface UsageQuality {
  linter: UsageLinterQuality;
  map_reduce: UsageMapReduceQuality;
}

export interface UsageLatencyBucket {
  label: string;
  min_ms: number;
  max_ms: number | null;
  count: number;
  rate: number;
}

export interface UsageLatency {
  count: number;
  average_ms: number | null;
  median_ms: number | null;
  p95_ms: number | null;
  buckets: UsageLatencyBucket[];
}

export interface UsageModuleRow {
  module: string;
  executions: number;
  tokens: number;
  duration_ms: number;
}

export interface UsageUnmapped {
  executions: number;
  tokens: number;
}

export interface UsageProviderRow {
  provider: string;
  executions: number;
  tokens: number;
  duration_ms: number;
}

export interface UsageModelRow {
  model: string;
  executions: number;
  tokens: number;
  duration_ms: number;
}

export type GetUsageMetricsResponse =
  | {
      status: "success";
      window: UsageWindow;
      summary: UsageSummary;
      cost: UsageCost;
      token_trend: TokenTrend;
      quality: UsageQuality;
      latency: UsageLatency;
      modules: UsageModuleRow[];
      modules_unmapped: UsageUnmapped;
      providers: UsageProviderRow[];
      models: UsageModelRow[];
      source_note: string;
    }
  | { status: "error"; message: string };

/**
 * Full payload returned once the forge call was attempted. Every field is
 * always present; `warnings` only appears when the base resolution emitted
 * any. The status can also be "error" here (forge/HTTP failure), with all the
 * fields below filled in — distinct from the early error variant, which only
 * carries `status` and `message`.
 */
export interface PublishPullRequestPayload {
  status: "success" | "already_exists" | "needs_push" | "auth_required" | "error";
  url: string;
  number: number;
  provider: string;
  source_branch: string;
  target_branch: string;
  http_status: number;
  message: string;
  warnings?: string[];
}

export type PublishPullRequestResponse =
  | { status: "error"; message: string }
  | PublishPullRequestPayload;
