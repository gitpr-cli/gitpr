 generate_issue       
{
  "name": "generate_issue",
  "description": "Generate a structured Issue (What / Why / Where / How) from code context using AI. Supports three modes: diff (current changes), history (branch history), or blame (file region).",
  "parameters": {
    "context_type": {
      "type": "string",
      "required": false,
      "description": "Context source: 'diff' (default), 'history', or 'blame'.",
      "default": "diff",
      "enum": [
        "diff",
        "history",
        "blame"
      ]
    }
  },
  "annotations": {
    "readOnlyHint": false,
    "destructiveHint": false,
    "idempotentHint": false
  },
  "example": "gitpr-mcp --tool generate_issue --tool-args '{\"context_type\": \"diff\"}'"
}

---

review_code    
{
  "name": "review_code",
  "description": "Perform an AI code review on uncommitted local changes (git diff HEAD). Returns structured feedback with issues and improvement suggestions.",
  "parameters": {
    "provider": {
      "type": "string",
      "required": false,
      "description": "AI provider override: gemini, deepseek, or ollama.",
      "default": "",
      "enum": [
        "",
        "gemini",
        "deepseek",
        "ollama"
      ]
    },
    "diff_text": {
      "type": "string",
      "required": false,
      "description": "Optional diff text. If empty, auto-detects from git.",
      "default": ""
    },
    "mentor": {
      "type": "boolean",
      "required": false,
      "description": "If true, appends didactic Junior Mentor explanations for review findings.",
      "default": false
    }
  },
  "annotations": {
    "readOnlyHint": false,
    "destructiveHint": false,
    "idempotentHint": false
  },
  "example": "gitpr-mcp --tool review_code --tool-args '{\"provider\": \"\", \"diff_text\": \"\", \"mentor\": false}'"
}

----

run_check  
{
  "name": "run_check",
  "description": "Run the unified GitPR check pipeline (linter, external bridges, secret scanning, risk scoring, baseline classification, and optional AI review) and return the structured JSON check envelope with findings, file paths, line numbers, and severities.",
  "parameters": {
    "fail_on": {
      "type": "string",
      "required": false,
      "description": "Minimum severity threshold (info, warning, error). Empty uses GITPR_CHECK_FAIL_ON or error.",
      "default": "",
      "enum": [
        "",
        "info",
        "warning",
        "error"
      ]
    },
    "base": {
      "type": "string",
      "required": false,
      "description": "Base git ref for diff comparison (e.g. origin/main). Empty uses GITPR_CHECK_BASE or auto-detects.",
      "default": ""
    },
    "no_ia": {
      "type": "boolean",
      "required": false,
      "description": "When true (default for interactive editor checks), skips AI review to keep latency low.",
      "default": true
    }
  },
  "annotations": {
    "readOnlyHint": true,
    "destructiveHint": false,
    "idempotentHint": true
  },
  "example": "gitpr-mcp --tool run_check --tool-args '{\"fail_on\": \"\", \"base\": \"\", \"no_ia\": true}'"
}

----

publish_pull_request
{
  "name": "publish_pull_request",
  "description": "Publish a Pull Request to the configured SCM forge (GitHub, GitLab, Bitbucket, or Azure DevOps) using the provided title and body. Never commits or pushes automatically; returns structured status: success, needs_push, already_exists, auth_required, or error.",
  "parameters": {
    "title": {
      "type": "string",
      "required": true,
      "description": "Pull Request title."
    },
    "body": {
      "type": "string",
      "required": true,
      "description": "Pull Request Markdown body."
    },
    "base": {
      "type": "string",
      "required": false,
      "description": "Target base branch (e.g. main). Empty uses the project's .gitpr/conf/gitpr.config.yml, then PR_DEFAULT_BASE, then auto-detection.",
      "default": ""
    },
    "draft": {
      "type": "boolean",
      "required": false,
      "description": "Whether to create the Pull Request as a draft.",
      "default": false
    }
  },
  "annotations": {
    "readOnlyHint": false,
    "destructiveHint": false,
    "idempotentHint": false
  },
  "example": "gitpr-mcp --tool publish_pull_request --tool-args '{\"title\": \"...\", \"body\": \"...\", \"base\": \"\", \"draft\": false}'"
}