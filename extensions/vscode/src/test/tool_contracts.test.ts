import * as assert from "assert";
import * as fs from "fs";
import * as path from "path";
import {
  AnalyzeBlameResponse,
  AnalyzeDiffResponse,
  AnalyzeUnstagedDiffResponse,
  CheckEnvelopeResponse,
  FullReviewResponse,
  GenerateCommitMessageResponse,
  GenerateIssueResponse,
  GeneratePrResponse,
  GetBaselineStatusResponse,
  GetFullDiffResponse,
  GetGitContextResponse,
  GetUsageMetricsResponse,
  ListFixCandidatesResponse,
  ListUnstagedFilesResponse,
  PublishPullRequestResponse,
  ReviewRemotePrResponse,
  ReviewToolResponse,
  RunLinterResponse,
} from "../tool_contracts";
import { normalizeCheckFindings } from "../draft_and_diagnostics";

const FIXTURES_DIR = path.resolve(__dirname, "..", "..", "src", "test", "fixtures");

function load<T>(file: string): T {
  return JSON.parse(fs.readFileSync(path.join(FIXTURES_DIR, file), "utf-8")) as T;
}

describe("GitPR VS Code Extension — MCP tool output contracts (real fixtures)", () => {
  it("review_code fixtures match ReviewToolResponse", () => {
    const success: ReviewToolResponse = load("review_code.success.json");
    assert.strictEqual(success.status, "success");
    if (success.status === "success") {
      assert.strictEqual(typeof success.review, "string");
      assert.ok(success.review.length > 0);
    }

    const noChanges: ReviewToolResponse = load("review_code.no_changes.json");
    assert.strictEqual(noChanges.status, "no_changes");
    if (noChanges.status === "no_changes") {
      assert.strictEqual(typeof noChanges.message, "string");
    }
  });

  it("generate_pr_description fixtures match GeneratePrResponse", () => {
    const success: GeneratePrResponse = load("generate_pr_description.success.json");
    assert.strictEqual(success.status, "success");
    if (success.status === "success") {
      assert.strictEqual(typeof success.commit_message, "string");
      assert.strictEqual(typeof success.pr_description, "string");
    }

    const noChanges: GeneratePrResponse = load("generate_pr_description.no_changes.json");
    assert.strictEqual(noChanges.status, "no_changes");
  });

  it("generate_issue fixtures match GenerateIssueResponse", () => {
    const success: GenerateIssueResponse = load("generate_issue.success.json");
    assert.strictEqual(success.status, "success");
    if (success.status === "success") {
      assert.strictEqual(typeof success.title, "string");
      assert.strictEqual(typeof success.body, "string");
    }

    const noChanges: GenerateIssueResponse = load("generate_issue.no_changes.json");
    assert.strictEqual(noChanges.status, "no_changes");
  });

  it("run_check success fixture matches the full CheckEnvelopeResponse", () => {
    const result: CheckEnvelopeResponse = load("run_check.success.json");
    assert.strictEqual(result.status, "success");
    assert.strictEqual(result.exit_code, 0);
    if ("summary" in result) {
      assert.strictEqual(result.version, "1.0.0");
      assert.strictEqual(result.output_format, "json");
      assert.strictEqual(result.incomplete, false);
      assert.strictEqual(result.summary.total, 1);
      assert.strictEqual(result.summary.warnings, 1);
      assert.ok(result.risk !== null);
      assert.ok(Array.isArray(result.warnings));
      assert.strictEqual(result.findings.length, 1);
      const finding = result.findings[0];
      assert.strictEqual(typeof finding.fingerprint, "string");
      assert.strictEqual(finding.rule_id, "sec-generic-credential-assignment");
      assert.strictEqual(finding.severity, "warning");
      assert.strictEqual(finding.suggestion, null);
      assert.strictEqual(finding.baseline_status, null);
      assert.strictEqual(typeof finding.risk_score, "number");
      assert.strictEqual(typeof finding.provenance, "object");
    }
  });

  it("run_check failure fixture discriminates on status and carries the error finding", () => {
    const result: CheckEnvelopeResponse = load("run_check.failure.json");
    assert.strictEqual(result.status, "failure");
    assert.strictEqual(result.exit_code, 1);
    if ("summary" in result) {
      assert.strictEqual(result.summary.errors, 1);
      assert.strictEqual(result.summary.warnings, 1);
      assert.strictEqual(result.risk?.level, "medium");
      assert.strictEqual(result.findings.length, 2);
      assert.ok(result.findings.some((f) => f.severity === "error"));
    }
  });

  it("normalizes the real run_check findings without dropping fields", () => {
    const result: CheckEnvelopeResponse = load("run_check.success.json");
    assert.ok("findings" in result);
    const items = normalizeCheckFindings(result.findings);
    assert.strictEqual(items.length, 1);
    assert.strictEqual(items[0].filePath, "scripts/pre-commit-template.sh");
    assert.strictEqual(items[0].startLineZeroBased, 38);
    assert.strictEqual(items[0].code, "sec-generic-credential-assignment");
    assert.strictEqual(items[0].severity, "warning");
  });

  it("get_git_context fixture matches GetGitContextResponse", () => {
    const ctx: GetGitContextResponse = load("get_git_context.json");
    assert.strictEqual(typeof ctx.branch, "string");
    assert.strictEqual(typeof ctx.repository, "string");
    assert.ok(ctx.branch.length > 0);
    assert.ok(ctx.repository.length > 0);
  });

  it("diff tools fixtures match their DiffPayloadResponse aliases", () => {
    const changesFixtures = [
      load<AnalyzeDiffResponse>("analyze_diff.changes_found.json"),
      load<AnalyzeUnstagedDiffResponse>("analyze_unstaged_diff.changes_found.json"),
      load<GetFullDiffResponse>("get_full_diff.changes_found.json"),
    ];
    for (const changes of changesFixtures) {
      assert.strictEqual(changes.status, "changes_found");
      if (changes.status === "changes_found") {
        assert.strictEqual(typeof changes.diff, "string");
        assert.ok(changes.diff.length > 0);
      }
    }

    const noChangesFixtures = [
      load<AnalyzeDiffResponse>("analyze_diff.no_changes.json"),
      load<AnalyzeUnstagedDiffResponse>("analyze_unstaged_diff.no_changes.json"),
      load<GetFullDiffResponse>("get_full_diff.no_changes.json"),
    ];
    for (const noChanges of noChangesFixtures) {
      assert.strictEqual(noChanges.status, "no_changes");
      if (noChanges.status === "no_changes") {
        assert.strictEqual(typeof noChanges.message, "string");
        assert.ok(noChanges.message.length > 0);
      }
    }
  });

  it("list_unstaged_files fixtures match ListUnstagedFilesResponse", () => {
    const changes: ListUnstagedFilesResponse = load("list_unstaged_files.changes_found.json");
    assert.strictEqual(changes.status, "changes_found");
    assert.strictEqual(changes.total, changes.files.length);
    assert.strictEqual(changes.message, "");
    assert.ok(changes.files.length > 0);
    for (const file of changes.files) {
      assert.strictEqual(typeof file.path, "string");
      assert.ok(["new", "modified", "deleted"].includes(file.type));
    }

    const noChanges: ListUnstagedFilesResponse = load("list_unstaged_files.no_changes.json");
    assert.strictEqual(noChanges.status, "no_changes");
    assert.strictEqual(noChanges.total, 0);
    assert.strictEqual(noChanges.files.length, 0);
    assert.ok(noChanges.message.length > 0);
  });

  it("generate_commit_message fixtures match GenerateCommitMessageResponse", () => {
    const success: GenerateCommitMessageResponse = load("generate_commit_message.success.json");
    assert.strictEqual(success.status, "success");
    if (success.status === "success") {
      assert.strictEqual(typeof success.commit_message, "string");
      assert.ok(success.commit_message.length > 0);
    }

    const noChanges: GenerateCommitMessageResponse = load("generate_commit_message.no_changes.json");
    assert.strictEqual(noChanges.status, "no_changes");
  });

  it("full_review fixtures match FullReviewResponse", () => {
    const success: FullReviewResponse = load("full_review.success.json");
    assert.strictEqual(success.status, "success");
    if (success.status === "success") {
      assert.strictEqual(typeof success.review, "string");
      assert.ok(success.review.length > 0);
    }

    const noChanges: FullReviewResponse = load("full_review.no_changes.json");
    assert.strictEqual(noChanges.status, "no_changes");
  });

  it("run_linter fixtures match RunLinterResponse", () => {
    const success: RunLinterResponse = load("run_linter.success.json");
    assert.strictEqual(success.status, "success");
    if (success.status === "success") {
      assert.strictEqual(typeof success.error_count, "number");
      assert.strictEqual(typeof success.warning_count, "number");
      assert.strictEqual(success.error_count, success.errors.length);
      assert.strictEqual(success.warning_count, success.warnings.length);
      assert.strictEqual(success.passed, success.error_count === 0);
    }

    const noChanges: RunLinterResponse = load("run_linter.no_changes.json");
    assert.strictEqual(noChanges.status, "no_changes");
  });

  it("analyze_blame fixture matches AnalyzeBlameResponse", () => {
    const result: AnalyzeBlameResponse = load("analyze_blame.success.json");
    assert.strictEqual(result.status, "success");
    if (result.status === "success") {
      assert.ok(result.entries.length > 0);
      const entry = result.entries[0];
      assert.strictEqual(typeof entry.hash, "string");
      assert.strictEqual(typeof entry.info.author, "string");
      assert.strictEqual(typeof entry.info.date, "string");
      assert.strictEqual(typeof entry.info.message, "string");
      assert.strictEqual(typeof entry.status, "string");
      assert.strictEqual(typeof entry.reason, "string");
      assert.strictEqual(entry.raw_date, entry.info.date);
    }
  });

  it("list_fix_candidates fixture matches ListFixCandidatesResponse", () => {
    const result: ListFixCandidatesResponse = load("list_fix_candidates.success.json");
    assert.strictEqual(result.status, "success");
    if (result.status === "success") {
      assert.strictEqual(result.finding_count, result.candidates.length);
      assert.ok(result.candidates.length > 0);
      const candidate = result.candidates[0];
      assert.strictEqual(typeof candidate.finding_id, "string");
      assert.strictEqual(typeof candidate.patch_id, "string");
      assert.strictEqual(typeof candidate.file_path, "string");
      assert.strictEqual(typeof candidate.line_start, "number");
      assert.strictEqual(typeof candidate.line_end, "number");
      assert.ok(["safe", "review_required", "experimental"].includes(candidate.safety));
      assert.strictEqual(typeof candidate.safety_reason, "string");
      assert.strictEqual(typeof candidate.confidence, "string");
      assert.strictEqual(typeof candidate.suggested_test, "string");
      assert.strictEqual(typeof candidate.diff, "string");
    }
  });

  it("review_remote_pr error fixture matches the error variant", () => {
    const result: ReviewRemotePrResponse = load("review_remote_pr.error.json");
    assert.strictEqual(result.status, "error");
    if (result.status === "error") {
      assert.strictEqual(typeof result.message, "string");
      assert.ok(result.message.length > 0);
    }
  });

  it("review_remote_pr success shape is assignable to ReviewRemotePrResponse", () => {
    const success: ReviewRemotePrResponse = {
      status: "success",
      pr_number: 1,
      pr_url: "https://example.test/pull/1",
      head_branch: "feature",
      base_branch: "main",
      origin: "remote_pr",
      linter: { errors: [], warnings: [] },
      warnings: [],
      review: "ok",
    };
    assert.strictEqual(success.status, "success");
  });

  it("get_baseline_status fixture matches GetBaselineStatusResponse", () => {
    const result: GetBaselineStatusResponse = load("get_baseline_status.success.json");
    assert.strictEqual(result.status, "success");
    if (result.status === "success") {
      assert.strictEqual(typeof result.path, "string");
      assert.strictEqual(typeof result.exists, "boolean");
      assert.strictEqual(typeof result.usable, "boolean");
      assert.strictEqual(typeof result.enabled, "boolean");
      assert.ok(["absent", "ok", "divergent"].includes(result.checksum));
      assert.strictEqual(typeof result.settings.require_checksum_match, "boolean");
      assert.strictEqual(
        typeof result.settings.allow_local_overrides,
        "boolean"
      );
      assert.strictEqual(result.total, Object.values(result.counts).reduce((a, b) => a + b, 0));
      assert.strictEqual(typeof result.decisions.suppressed, "number");
      assert.strictEqual(typeof result.debt.total, "number");
      assert.ok(Array.isArray(result.debt.overdue));
      assert.ok(Array.isArray(result.problems));
      assert.ok(Array.isArray(result.warnings));
      assert.strictEqual(typeof result.counts_note, "string");
    }
  });

  it("get_usage_metrics fixture matches GetUsageMetricsResponse", () => {
    const result: GetUsageMetricsResponse = load("get_usage_metrics.success.json");
    assert.strictEqual(result.status, "success");
    if (result.status === "success") {
      assert.strictEqual(typeof result.window.repo, "string");
      assert.strictEqual(typeof result.summary.total_events, "number");
      assert.strictEqual(typeof result.summary.db_path, "string");
      assert.strictEqual(typeof result.cost.currency, "string");
      assert.ok(Array.isArray(result.cost.models));
      assert.ok(result.cost.total === null || typeof result.cost.total === "number");
      assert.ok(Array.isArray(result.token_trend.days));
      assert.strictEqual(typeof result.token_trend.sparkline, "string");
      assert.strictEqual(typeof result.quality.linter.runs, "number");
      assert.strictEqual(typeof result.quality.map_reduce.answered, "number");
      assert.strictEqual(typeof result.latency.count, "number");
      assert.ok(Array.isArray(result.latency.buckets));
      assert.ok(Array.isArray(result.modules));
      assert.strictEqual(typeof result.modules_unmapped.executions, "number");
      assert.ok(Array.isArray(result.providers));
      assert.ok(Array.isArray(result.models));
      assert.strictEqual(typeof result.source_note, "string");
    }
  });

  it("publish_pull_request contract models both variants without a fixture", () => {
    const early: PublishPullRequestResponse = {
      status: "error",
      message: "Remote repository not identified.",
    };
    assert.strictEqual(early.status, "error");

    const full: PublishPullRequestResponse = {
      status: "needs_push",
      url: "",
      number: 0,
      provider: "github",
      source_branch: "feature",
      target_branch: "main",
      http_status: 422,
      message: "Branch needs to be pushed first.",
      warnings: ["base resolved by default"],
    };
    assert.strictEqual(full.status, "needs_push");
    if (full.status === "needs_push") {
      assert.strictEqual(full.http_status, 422);
      assert.strictEqual(full.warnings?.[0], "base resolved by default");
    }
  });
});
