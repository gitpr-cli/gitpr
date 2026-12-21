import os
import re
import json
import stat
import time
import fnmatch
import click
import subprocess
import threading
import urllib.request
import urllib.error
from pathlib import Path
from google import genai
from dotenv import load_dotenv, set_key
from src.security import decrypt_data, encrypt_data
from src.cache import (
    get_cached_response,
    save_cached_response,
    get_cached_pr_descriptions,
)
from src.config import (
    get_api_key,
    get_api_model,
    get_skill_dir,
    resolve_skill_path,
    skill_file_for,
    get_ai_provider,
    setup_environment,
    coauthor_enabled,
    read_env_file_values,
    ENV_FILE,
)
from src.ai_providers import call_ai_model
from src.diff_parser import collapse_binary_hunks
from src.project_config import (
    SCM_PROVIDER_FIELD,
    project_config_path,
    read_project_config,
    write_project_field_values,
)
from src.doc_links import doc_url
from src.i18n import __, CURRENT_LANG
from src.updater import __lang_version__, __scripts_version__
# Metrics are imported lazily inside generate_pr_content() to avoid circular imports

# Smart Diff filter: files that consume AI tokens without adding semantic value.
# The pattern list is managed remotely (templates/gitpr.smart-excludes.json) and
# cached at ~/.gitpr/conf/ — see _load_smart_excludes() for the update logic.
_FALLBACK_SMART_EXCLUDES = [
    "*.lock",
    "package-lock.json",
    "yarn.lock",
    "pnpm-lock.yaml",
    "composer.lock",
    "poetry.lock",
    "Pipfile.lock",
    "Gemfile.lock",
    "go.sum",
    "*.min.js",
    "*.min.css",
    "*.svg",
    "bun.lockb",
    "bun.lock",
    "npm-shrinkwrap.json",
    "uv.lock",
    "Cargo.lock",
    "mix.lock",
    "pubspec.lock",
    "Podfile.lock",
    "Package.resolved",
    "packages.lock.json",
    "gradle.lockfile",
    "conan.lock",
    "*.bundle.js",
    "*.bundle.css",
    "*.map",
    "*.log",
    "*.pyc",
    "*.pyo",
    ".DS_Store",
    "Thumbs.db",
    ".gitpr/fix_history.json",
    ".gitpr/baseline.json",
    ".gitpr/baseline.overrides.yml",
    "*.png",
    "*.jpg",
    "*.jpeg",
    "*.gif",
    "*.webp",
    "*.ico",
    "*.bmp",
    "*.tiff",
    "*.tif",
    "*.avif",
    "*.heic",
    "*.psd",
    "*.ai",
    "*.icns",
    "*.pdf",
    "*.doc",
    "*.docx",
    "*.xls",
    "*.xlsx",
    "*.ppt",
    "*.pptx",
    "*.odt",
    "*.ods",
    "*.odp",
    "*.zip",
    "*.tar",
    "*.gz",
    "*.tgz",
    "*.bz2",
    "*.xz",
    "*.7z",
    "*.rar",
    "*.jar",
    "*.war",
    "*.ear",
    "*.whl",
    "*.egg",
    "*.deb",
    "*.rpm",
    "*.dmg",
    "*.iso",
    "*.apk",
    "*.aab",
    "*.ipa",
    "*.woff",
    "*.woff2",
    "*.ttf",
    "*.otf",
    "*.eot",
    "*.mp3",
    "*.mp4",
    "*.wav",
    "*.ogg",
    "*.webm",
    "*.mov",
    "*.avi",
    "*.flac",
    "*.m4a",
    "*.mkv",
    "*.exe",
    "*.dll",
    "*.so",
    "*.dylib",
    "*.a",
    "*.lib",
    "*.o",
    "*.obj",
    "*.class",
    "*.pyd",
    "*.wasm",
    "*.pdb",
    "*.sqlite",
    "*.sqlite3",
    "*.db",
    "*.mdb",
    "*.accdb",
    "*.parquet",
    "*.feather",
    "*.pkl",
    "*.pickle",
    "*.npy",
    "*.npz",
    "*.h5",
    "*.hdf5",
    "*.pt",
    "*.pth",
    "*.onnx",
    "*.safetensors",
    "*.arrow",
    "*.gguf",
    "*.tflite",
    "*.keras",
    "*.bin",
    "*.dat",
    "*.p12",
    "*.pfx",
    "*.der",
    "*.cer",
    "*.jks",
    "*.keystore",
]

SMART_EXCLUDES_URL = "https://raw.githubusercontent.com/natanfiuza/gitpr/main/templates/gitpr.smart-excludes.json"

# What the review prompt shows the model as its envelope. `findings` is the
# optional second half: the prose is what the report renders, and this array is
# the same review in the shape a baseline can fingerprint. Optional is exact —
# a review that comes back as `{"review": "..."}` alone is still a review, and
# the parser treats it that way. It mirrors the `gitpr fix` envelope, minus the
# patch, because a review points at a problem and does not repair it.
REVIEW_FINDINGS_JSON = (
    '{"review": "...", "findings": [{"file_path": "path/as/in/the/diff", '
    '"line_start": 0, "line_end": 0, "severity": "error|warning", '
    '"category": "security|lint|review", "message": "..."}]}'
)

# Documentation file extensions excluded from AI diffs to avoid wasting tokens
# on prose/markup. Changed doc paths are still reported as metadata.
# The pattern list is managed remotely (templates/gitpr.docs-smart-excludes.json).
_FALLBACK_DOCS_SMART_EXCLUDES = [
    "*.md",
    "*.txt",
    "*.rst",
    "*.adoc",
    "*.asciidoc",
    "*.org",
    "*.textile",
    "*.wiki",
    "*.pod",
    "*.tex",
    "*.rtf",
    "*.markdown",
    "*.rdoc",
    "*.mdx",
    "*.rest",
    "*.man",
    "*.1",
    "*.2",
    "*.3",
    "*.4",
    "*.5",
    "*.6",
    "*.7",
    "*.8",
]

DOCS_SMART_EXCLUDES_URL = "https://raw.githubusercontent.com/natanfiuza/gitpr/main/templates/gitpr.docs-smart-excludes.json"

# Hook scripts: language code (as GITPR_LANG and SCRIPTS_LANG store it) -> the
# suffix its published translation carries in scripts/. A code outside this map
# installs the base script, which is English. The two sides spell the same
# language differently — the interface uses "es_es"/"fr_fr", the files are named
# ".es"/".fr" — and comparing one against the other is what silently kept those
# two languages on the English scripts no matter what was published.
HOOK_SCRIPT_SUFFIXES = {
    "pt_br": "pt_br",
    "pt_pt": "pt_pt",
    "es_es": "es",
    "fr_fr": "fr",
}
SCRIPTS_BASE_URL = "https://raw.githubusercontent.com/natanfiuza/gitpr/main/scripts/"


def _seed_local_smart_excludes(project_root=None, force=False):
    """
    Create a template local smart-excludes file in the project's .gitpr/conf/ directory.

    The file starts with an empty exclude list and a comment explaining its purpose.
    Merged with the global list at load time — project-specific exclusions only.
    Only creates the file if it does NOT already exist (unless force=True).
    Returns a dict with: {"created": bool, "path": Path, "already_existed": bool, "error": str | None}.
    """
    result = {"created": False, "path": None, "already_existed": False, "error": None}
    try:
        root = Path(project_root) if project_root else Path.cwd()
        local_dir = root / ".gitpr" / "conf"
        local_file = local_dir / "gitpr.smart-excludes.json"
        result["path"] = local_file
        if local_file.exists() and not force:
            result["already_existed"] = True
            return result
        local_dir.mkdir(parents=True, exist_ok=True)
        template = {
            "_comment": (
                "Project-specific Smart Excludes. "
                "Merged with the global list (~/.gitpr/conf/gitpr.smart-excludes.json) at runtime. "
                "Add extensions or folder names to exclude from AI diffs for this project only. "
                'Example: "*.pyc", "dist/", "node_modules/"'
            ),
            "excludes": [],
        }
        with open(local_file, "w", encoding="utf-8") as f:
            json.dump(template, f, ensure_ascii=False, indent=2)
        result["created"] = True
    except Exception as exc:
        result["error"] = str(exc)
    return result


def _download_smart_excludes(url: str, hard_timeout: float = 10.0):
    """Fetch a remote template with a hard bound.

    urllib's timeout does NOT bound DNS resolution on Windows — a stalled
    resolver can block getaddrinfo() indefinitely.  Run the request on a
    daemon thread and give up after *hard_timeout* seconds, returning None
    so callers fall back to their offline copy.
    """
    result = {}

    def _fetch():
        try:
            with urllib.request.urlopen(url, timeout=3) as response:
                result["data"] = json.loads(response.read().decode("utf-8"))
        except Exception as exc:
            result["error"] = exc

    fetcher = threading.Thread(target=_fetch, daemon=True)
    fetcher.start()
    fetcher.join(hard_timeout)
    if fetcher.is_alive():
        return None  # DNS stalled — caller uses the offline fallback
    if "error" in result:
        return None
    return result["data"]


def _load_smart_excludes(force=False):
    """
    Load the smart-exclude patterns and return them as git pathspec exclusions.

    Resolution order:
    1. Local copy at ~/.gitpr/conf/gitpr.smart-excludes.json when its version
       marker (SMART_EXCLUDES_VERSION in ~/.gitpr/.env) matches __lang_version__.
    2. Fresh download from the remote template (saved locally + marker updated).
    3. Stale local copy when the download fails.
    4. _FALLBACK_SMART_EXCLUDES as last resort.
    5. Project-local file at ./.gitpr/conf/gitpr.smart-excludes.json (merged on top).

    The global and project-local lists are merged (union) at the end.
    Silent on failure — diff generation must never break because of this list.

    force=True skips the version gate and re-downloads, which is what the
    configuration screen's button needs. Every other caller keeps the gate.

    Env vars:
      GITPR_SKIP_SMART_EXCLUDES  — set to "1"/"true" to disable all smart excludes
      GITPR_SMART_EXCLUDES_GLOBAL — override path to the global excludes file
      GITPR_SMART_EXCLUDES_LOCAL  — override path to the project-local excludes file
    """
    # --- Global skip switch ---
    if os.getenv("GITPR_SKIP_SMART_EXCLUDES", "").lower() in ("1", "true", "yes"):
        return []

    env_file = Path.home() / ".gitpr" / ".env"
    try:
        load_dotenv(env_file)
    except Exception:
        pass

    # Resolve global file path (env override or default)
    global_path_override = os.getenv("GITPR_SMART_EXCLUDES_GLOBAL")
    if global_path_override:
        global_file = Path(global_path_override)
        conf_dir = global_file.parent
    else:
        conf_dir = Path.home() / ".gitpr" / "conf"
        global_file = conf_dir / "gitpr.smart-excludes.json"

    needs_update = force or os.getenv("SMART_EXCLUDES_VERSION") != __lang_version__

    def _to_pathspecs(data):
        return [f":(exclude){pattern}" for pattern in data.get("excludes", [])]

    def _load_patterns_set(path):
        """Load exclude patterns from a JSON file and return them as a set."""
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                return set(json.load(f).get("excludes", []))
        except Exception:
            return set()

    # 1. Local copy is present and up to date
    data = None
    if not needs_update:
        try:
            if global_file.exists():
                with open(global_file, "r", encoding="utf-8", errors="replace") as f:
                    data = json.load(f)
        except Exception:
            data = None

    # 2. Download the updated list from the remote template
    if data is None:
        try:
            data = _download_smart_excludes(SMART_EXCLUDES_URL)
            if data is not None:
                conf_dir.mkdir(parents=True, exist_ok=True)
                with open(global_file, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                set_key(str(env_file), "SMART_EXCLUDES_VERSION", __lang_version__)
                # Seed the local project file as a convenience (idempotent)
                _seed_local_smart_excludes()
        except Exception:
            pass

    # 3. Offline fallback: reuse the local copy even if outdated
    if data is None:
        try:
            if global_file.exists():
                with open(global_file, "r", encoding="utf-8", errors="replace") as f:
                    data = json.load(f)
        except Exception:
            pass

    # 4. Last resort: built-in defaults
    if data is None:
        global_pathspecs = [f":(exclude){p}" for p in _FALLBACK_SMART_EXCLUDES]
    else:
        global_pathspecs = _to_pathspecs(data)

    # --- 5. Load and merge project-local exclusions ---
    local_path_override = os.getenv("GITPR_SMART_EXCLUDES_LOCAL")
    if local_path_override:
        local_file = Path(local_path_override)
    else:
        local_file = Path(".gitpr") / "conf" / "gitpr.smart-excludes.json"

    try:
        local_exists = local_file.exists()
    except Exception:
        local_exists = False

    if local_exists:
        local_set = _load_patterns_set(local_file)
        if local_set:
            # Build a set from global pathspecs for dedup, then merge
            global_set = set(p.replace(":(exclude)", "", 1) for p in global_pathspecs)
            merged = sorted(global_set | local_set)
            global_pathspecs = [f":(exclude){p}" for p in merged]
    else:
        local_set = set()

    return global_pathspecs


def _load_docs_smart_excludes():
    """
    Load the doc-smart-exclude patterns and return them as git pathspec exclusions.

    Resolution order (same as _load_smart_excludes, shares SMART_EXCLUDES_VERSION):
    1. Local copy at ~/.gitpr/conf/gitpr.docs-smart-excludes.json when up to date.
    2. Fresh download from the remote template (saved locally).
    3. Stale local copy when the download fails.
    4. _FALLBACK_DOCS_SMART_EXCLUDES as last resort.

    Also respects GITPR_SKIP_SMART_EXCLUDES — returns empty list when set.
    """
    # --- Global skip switch ---
    if os.getenv("GITPR_SKIP_SMART_EXCLUDES", "").lower() in ("1", "true", "yes"):
        return []

    env_file = Path.home() / ".gitpr" / ".env"
    try:
        load_dotenv(env_file)
    except Exception:
        pass

    conf_dir = Path.home() / ".gitpr" / "conf"
    local_file = conf_dir / "gitpr.docs-smart-excludes.json"
    needs_update = os.getenv("SMART_EXCLUDES_VERSION") != __lang_version__

    def _to_pathspecs(data):
        return [f":(exclude){pattern}" for pattern in data.get("excludes", [])]

    # 1. Local copy is present and up to date
    if not needs_update:
        try:
            if local_file.exists():
                with open(local_file, "r", encoding="utf-8", errors="replace") as f:
                    return _to_pathspecs(json.load(f))
        except Exception:
            pass

    # 2. Download the updated list from the remote template
    try:
        data = _download_smart_excludes(DOCS_SMART_EXCLUDES_URL)
        if data is not None:
            conf_dir.mkdir(parents=True, exist_ok=True)
            with open(local_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            set_key(str(env_file), "SMART_EXCLUDES_VERSION", __lang_version__)
            return _to_pathspecs(data)
    except Exception:
        pass

    # 3. Offline fallback: reuse the local copy even if outdated
    try:
        if local_file.exists():
            with open(local_file, "r", encoding="utf-8", errors="replace") as f:
                return _to_pathspecs(json.load(f))
    except Exception:
        pass

    # 4. Last resort: built-in defaults
    return [f":(exclude){pattern}" for pattern in _FALLBACK_DOCS_SMART_EXCLUDES]


SMART_EXCLUDES = _load_smart_excludes() + _load_docs_smart_excludes()


def get_smart_exclude_patterns():
    """
    Return the raw glob patterns behind SMART_EXCLUDES, without the prefix.

    SMART_EXCLUDES is a list of git pathspecs (":(exclude)*.lock") because that
    is what `git diff` takes on its command line. A diff fetched from a forge
    API never passes through git, so the same exclusions have to be applied in
    Python — this exposes the patterns both paths share, derived from the very
    list the git command uses so the two can never drift apart.

    GITPR_SKIP_SMART_EXCLUDES is honored upstream in the loaders, so an empty
    SMART_EXCLUDES already yields an empty list here.
    """
    prefix = ":(exclude)"
    return [p[len(prefix):] for p in SMART_EXCLUDES if p.startswith(prefix)]


def _get_raw_docs_patterns():
    """
    Returns raw glob patterns for documentation extensions (e.g. ['*.md', '*.txt']).

    Uses the same resolution chain as _load_docs_smart_excludes but returns
    plain patterns without the :(exclude) prefix — suitable for fnmatch filtering.
    """
    env_file = Path.home() / ".gitpr" / ".env"
    try:
        load_dotenv(env_file)
    except Exception:
        pass

    conf_dir = Path.home() / ".gitpr" / "conf"
    local_file = conf_dir / "gitpr.docs-smart-excludes.json"
    needs_update = os.getenv("SMART_EXCLUDES_VERSION") != __lang_version__

    # 1. Local copy is present and up to date
    if not needs_update:
        try:
            if local_file.exists():
                with open(local_file, "r", encoding="utf-8", errors="replace") as f:
                    return json.load(f).get("excludes", [])
        except Exception:
            pass

    # 2. Download
    try:
        data = _download_smart_excludes(DOCS_SMART_EXCLUDES_URL)
        if data is not None:
            conf_dir.mkdir(parents=True, exist_ok=True)
            with open(local_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            set_key(str(env_file), "SMART_EXCLUDES_VERSION", __lang_version__)
            return data.get("excludes", [])
    except Exception:
        pass

    # 3. Stale local copy
    try:
        if local_file.exists():
            with open(local_file, "r", encoding="utf-8", errors="replace") as f:
                return json.load(f).get("excludes", [])
    except Exception:
        pass

    # 4. Fallback
    return list(_FALLBACK_DOCS_SMART_EXCLUDES)


def get_project_smart_excludes_path(project_root=None) -> Path:
    local_path_override = os.getenv("GITPR_SMART_EXCLUDES_LOCAL")
    if local_path_override:
        return Path(local_path_override)
    root = Path(project_root) if project_root else Path.cwd()
    return root / ".gitpr" / "conf" / "gitpr.smart-excludes.json"


def get_global_smart_excludes_path() -> Path:
    global_path_override = os.getenv("GITPR_SMART_EXCLUDES_GLOBAL")
    if global_path_override:
        return Path(global_path_override)
    return Path.home() / ".gitpr" / "conf" / "gitpr.smart-excludes.json"


def get_global_docs_smart_excludes_path() -> Path:
    return Path.home() / ".gitpr" / "conf" / "gitpr.docs-smart-excludes.json"


def load_raw_project_excludes_text(project_root=None) -> tuple[bool, str]:
    path = get_project_smart_excludes_path(project_root)
    if not path.exists():
        return False, ""
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            data = json.load(f)
        patterns = data.get("excludes", [])
        return True, "\n".join(patterns)
    except Exception:
        return True, ""


def save_project_excludes_text(text: str, project_root=None) -> None:
    path = get_project_smart_excludes_path(project_root)
    path.parent.mkdir(parents=True, exist_ok=True)
    patterns = []
    for line in text.splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            patterns.append(line)

    comment = (
        "Project-specific Smart Excludes. "
        "Merged with the global list (~/.gitpr/conf/gitpr.smart-excludes.json) at runtime. "
        "Add extensions or folder names to exclude from AI diffs for this project only. "
        'Example: "*.pyc", "dist/", "node_modules/"'
    )
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                existing = json.load(f)
            if "_comment" in existing:
                comment = existing["_comment"]
        except Exception:
            pass

    payload = {
        "_comment": comment,
        "excludes": patterns,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)


def load_global_core_excludes_text() -> str:
    path = get_global_smart_excludes_path()
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                data = json.load(f)
            return "\n".join(data.get("excludes", []))
        except Exception:
            pass
    return "\n".join(_FALLBACK_SMART_EXCLUDES)


def load_global_docs_excludes_text() -> str:
    path = get_global_docs_smart_excludes_path()
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                data = json.load(f)
            return "\n".join(data.get("excludes", []))
        except Exception:
            pass
    return "\n".join(_FALLBACK_DOCS_SMART_EXCLUDES)


def get_changed_docs_list(ancestor_hash=None):
    """
    Returns a list of changed documentation file paths (names only, no content).

    Runs ``git diff --name-only`` and filters by the documentation extensions
    defined in gitpr.docs-smart-excludes.json.  This lets the AI know which
    docs were touched without consuming tokens with their full content.

    Args:
        ancestor_hash: Optional merge-base hash for full-diff mode.
                       When None, diffs against HEAD (local mode).
    """
    raw_patterns = _get_raw_docs_patterns()
    if not raw_patterns:
        return []

    try:
        if ancestor_hash:
            cmd = ["git", "diff", "--name-only", ancestor_hash, "--"]
        else:
            cmd = ["git", "diff", "--name-only", "HEAD", "--"]

        result = subprocess.run(
            cmd,
            capture_output=True,
            stdin=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
        )

        all_files = result.stdout.splitlines()
        doc_files = []
        for f in all_files:
            if not f.strip():
                continue
            for pattern in raw_patterns:
                if fnmatch.fnmatch(f, pattern):
                    doc_files.append(f)
                    break

        return doc_files
    except Exception:
        return []


# Mapping from env var to subfolder inside .gitpr/reports/
_OUTPUT_FOLDER_MAP = {
    "OUTPUT_FILE_NAME": "pr_desc",
    "OUTPUT_FILE_NAME_REVIEW": "review",
    "OUTPUT_FILE_NAME_FULLREVIEW": "full_review",
    "OUTPUT_FILE_NAME_FILEREVIEW": "file_review",
    "OUTPUT_FILE_NAME_BLAME": "blame",
    "OUTPUT_FILE_NAME_ISSUE": "issue",
    "OUTPUT_FILE_NAME_LINTER": "linter",
    "OUTPUT_FILE_NAME_RELEASE": "release",
}


def resolve_output_path(env_var, default_pattern, safe_branch_name, current_time):
    """
    Resolve the output file path for a given action.

    Behaviour (per the plan):
    - If the env-var value contains a directory separator (``/`` or ``\\``),
      use it as-is → backwards-compatible with user-configured custom paths.
    - If it contains only a filename (no slash), prepend
      ``.gitpr/reports/<folder>/`` so generated artefacts stay out of the
      project root.
    - If the env var is empty / not set, use *default_pattern* and place it
      inside ``.gitpr/reports/<folder>/``.

    Returns the final *relative* path (ready to pass to ``open()``).
    """
    raw = os.getenv(env_var, "")
    pattern = raw.strip() if raw else default_pattern
    filename = pattern.format(branch=safe_branch_name, datetime=current_time)

    # Already contains a directory — honour the user's custom path as-is
    if "/" in pattern or "\\" in pattern:
        return filename

    # Plain filename → place it inside .gitpr/reports/<folder>/
    folder = _OUTPUT_FOLDER_MAP.get(env_var, "misc")
    reports_dir = os.path.join(os.getcwd(), ".gitpr", "reports", folder)
    os.makedirs(reports_dir, exist_ok=True)

    return os.path.join(reports_dir, filename)


def get_doc_url(filename):
    """Returns the complete URL for the official GitPR documentation website.

    Delegates to src.doc_links so the configuration screen can build the same
    URLs without importing this module. See doc_url() for the examples.
    """
    return doc_url(filename)


def get_git_diff(quiet=False):
    """Runs 'git diff HEAD' and returns the output, warning about untracked files."""
    try:
        # Check if there are new untracked files
        untracked_process = subprocess.run(
            ["git", "ls-files", "--others", "--exclude-standard"],
            capture_output=True,
            stdin=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        untracked_files = untracked_process.stdout.strip()

        # If there are new files, display an educational warning in the console
        if untracked_files and not quiet:
            click.secho(__("⚠️ Warning: Git detected new untracked files:"), fg="yellow")
            for file in untracked_files.split("\n"):
                click.secho(f"  - {file}", fg="yellow", dim=True)
            click.secho(
                __(
                    "💡 Tip: Use 'git add <file>' to include them in the GitPR analysis."
                ),
                fg="cyan",
            )
            click.secho(
                f"📚 {__('Understand why:')} {get_doc_url('untracked-files.md')}\n",
                fg="blue",
                underline=True,
            )

        # Run the normal diff that captures tracked and staged files
        cmd = ["git", "diff", "-U1", "-w", "-M", "-B", "HEAD", "--"] + SMART_EXCLUDES
        result = subprocess.run(
            cmd,
            capture_output=True,
            stdin=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
        )
        return collapse_binary_hunks(result.stdout)
    except subprocess.CalledProcessError as e:
        if not quiet:
            click.secho(__("❌ Error running Git: {error}", error=e.stderr), fg="red")
        return None
    except FileNotFoundError:
        if not quiet:
            click.secho(
                __("❌ Git not found. Make sure it is installed and in the PATH."),
                fg="red",
            )
        return None


def get_git_staged_diff(quiet=False):
    """Runs 'git diff --cached' and returns the output filtered by SMART_EXCLUDES."""
    try:
        cmd = ["git", "diff", "--cached", "-U1", "-w", "-M", "-B", "--"] + SMART_EXCLUDES
        result = subprocess.run(
            cmd,
            capture_output=True,
            stdin=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
        )
        return collapse_binary_hunks(result.stdout)
    except subprocess.CalledProcessError as e:
        if not quiet:
            click.secho(__("❌ Error running Git: {error}", error=e.stderr), fg="red")
        return None
    except FileNotFoundError:
        if not quiet:
            click.secho(
                __("❌ Git not found. Make sure it is installed and in the PATH."),
                fg="red",
            )
        return None


#: The flags ``gitpr split`` captures its diff with — and the reason it does not
#: reuse ``get_git_diff``'s.
#:
#: ``-w`` is the important one. It renders a difference that is *only*
#: whitespace as context, and the context line it emits need not match the file
#: byte for byte; a patch built from such a diff is either refused by
#: ``git apply`` or applies content that differs from the working tree. Split's
#: one guarantee is that the files on disk at the end are byte-identical to the
#: files on disk at the start, and ``-w`` is what would break it.
#:
#: ``-U1`` leaves ``git apply --check`` too little context to anchor a hunk on,
#: and ``-B`` turns one applicable hunk into a delete-plus-add pair that only
#: applies in lockstep. ``-M`` is kept and is load-bearing: without rename
#: detection a rename arrives as a deletion plus an untracked addition, and
#: split would commit the bare deletion while the new file sat untracked beside
#: it — which reads as data loss. ``--binary`` is a no-op for text and the only
#: thing that makes a changed binary file applicable at all.
SPLIT_DIFF_ARGS = ("--binary", "-M", "-U3")


def get_split_diff(quiet=False):
    """The working tree's uncommitted changes, as ``gitpr split`` needs them.

    Deliberately not ``get_git_diff()``: see :data:`SPLIT_DIFF_ARGS`. No smart
    excludes and no pathspec either, and for a different reason — a lockfile and
    its manifest are one change, so excluding the lockfile commits the manifest
    alone and leaves a tree in which the two disagree. That broken intermediate
    commit is exactly what this command exists to prevent.

    The diff is taken against **HEAD**, and therefore must be taken *before*
    anything is unstaged. A staged new file and a staged rename appear here only
    because the index tracks them; unstage first and they become untracked,
    out-of-scope and absent from the plan. Hunks captured against HEAD carry
    HEAD's preimages whatever the index holds, so they still apply cleanly once
    the index has been reset to HEAD.

    Returns ``None`` when git cannot produce a diff, like ``get_git_diff``.
    Untracked files are not warned about here: they belong to the plan's own
    warnings, which is what ``--dry-run`` prints.
    """
    try:
        result = subprocess.run(
            ["git", "diff", *SPLIT_DIFF_ARGS, "HEAD"],
            capture_output=True,
            stdin=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
        )
        return result.stdout
    except subprocess.CalledProcessError as e:
        if not quiet:
            click.secho(__("❌ Error running Git: {error}", error=e.stderr), fg="red")
        return None
    except FileNotFoundError:
        if not quiet:
            click.secho(
                __("❌ Git not found. Make sure it is installed and in the PATH."),
                fg="red",
            )
        return None


def is_merge_in_progress():
    """Returns True when a merge is in progress (MERGE_HEAD exists).

    Used to skip AI commit-message generation for merge commits
    (git pull, git merge, conflicted-merge finalization), where the
    message must come from git, not from AI.
    """
    try:
        result = subprocess.run(
            ["git", "rev-parse", "-q", "--verify", "MERGE_HEAD"],
            capture_output=True,
            stdin=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        return result.returncode == 0
    except Exception:
        return False  # git missing/unavailable — never block the commit


def get_unstaged_diff(quiet=False):
    """Runs 'git diff' (index vs working tree) — returns ONLY unstaged changes,
    excluding staged ones. Untracked files are never shown by git diff.

    Unlike get_git_diff() which uses 'git diff HEAD' (includes staged+unstaged),
    this command compares the index (staging area) against the working tree.
    """
    try:
        cmd = ["git", "diff", "-U1", "-w", "-M", "-B", "--"] + SMART_EXCLUDES
        result = subprocess.run(
            cmd,
            capture_output=True,
            stdin=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
        )
        return collapse_binary_hunks(result.stdout)
    except subprocess.CalledProcessError as e:
        if not quiet:
            click.secho(__("❌ Error running Git: {error}", error=e.stderr), fg="red")
        return None
    except FileNotFoundError:
        if not quiet:
            click.secho(
                __("❌ Git not found. Make sure it is installed and in the PATH."),
                fg="red",
            )
        return None


def get_current_branch():
    """Returns the current branch name."""
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            capture_output=True,
            stdin=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError:
        return "main"  # Fallback


def get_repo_name():
    """Extracts the owner/repo name from git remote origin."""
    try:
        result = subprocess.run(
            ["git", "remote", "-v"],
            capture_output=True,
            stdin=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
        )
        match = re.search(
            r"github\.com[:/](.+?)/(.+?)(\.git)?\s+\(push\)", result.stdout
        )
        if match:
            owner = match.group(1)
            repo = match.group(2).replace(".git", "")
            return f"{owner}/{repo}"
        return "unknown/repo"
    except subprocess.CalledProcessError:
        return "unknown/repo"


def get_origin_remote_url():
    """Returns the origin remote URL verbatim ('git remote get-url origin').

    Never prints and never raises: flows that cannot identify the remote
    handle the None themselves. Encoding is replaced so remotes with non-UTF8
    characters never crash the CLI.
    """
    try:
        result = subprocess.run(
            ["git", "remote", "get-url", "origin"],
            capture_output=True,
            stdin=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
        )
        return result.stdout.strip() or None
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None


def describe_repo(repo_ref):
    """Human-readable repo label for consoles/TUIs (workspace/name).

    For GitHub this matches the legacy get_repo_name() output, so displays
    keep byte parity when the repo is resolved through the SCM layer.
    """
    return repo_ref.display


def get_skill_context(action_type="pr", quiet=False):
    """Reads the correct context file based on the action (PR/Commit/Review/Issue/Blame/Release).

    ``quiet`` suppresses the terminal messages so flows that must keep stdout
    pure (e.g. ``--format json``) can still load the skill content.

    The active policy pack, when there is one, contributes the additional
    context it declares for ``action_type`` — appended *after* the local file, so
    a repository reading its own `.gitpr/skill/.gitpr.review.md` first then hears
    the pack refine it. The policy is read from the module-level global the
    resolver published at boot; this function never parses a manifest.
    """
    from src.domain.policy import get_active_policy

    policy = get_active_policy()
    policy_context = policy.skill_context_for(action_type)

    if policy_context and not quiet:
        click.secho(
            __("🧭 Policy: {policy}", policy=policy.policy_tag()),
            fg="blue",
        )

    # Define which file to look for (the registry is also what the
    # configuration screen lists, so both can never drift apart)
    target_file = skill_file_for(action_type)

    skill_file = resolve_skill_path(target_file)

    # Fallback to the old file (for backward compatibility with previous version users)
    legacy_file = resolve_skill_path(".gitpr.md")

    # Check the new one first; if not found, try the old one
    file_to_load = (
        skill_file
        if os.path.exists(skill_file)
        else (legacy_file if os.path.exists(legacy_file) else None)
    )

    if file_to_load:
        nome_arquivo = os.path.basename(file_to_load)
        try:
            with open(file_to_load, "r", encoding="utf-8") as f:
                conteudo = f.read()
                # The corrupted fragment is unambiguous, so it is safe to strip
                # from the prompt without editing the user's skill file.
                if action_type == "pr" and _CORRUPTED_PR_SKILL_ARTIFACT in conteudo:
                    conteudo = conteudo.replace(_CORRUPTED_PR_SKILL_ARTIFACT, "")
                if not quiet:
                    click.secho(
                        __(
                            "🧠 File {file_name} (Skill) found and loaded!",
                            file_name=nome_arquivo,
                        ),
                        fg="blue",
                    )
                return (
                    f"{conteudo}\n\n{policy_context}" if policy_context else conteudo
                )
        except Exception as e:
            if not quiet:
                click.secho(
                    __(
                        "⚠️ Warning: Failed to read file {file_name} ({error})",
                        file_name=nome_arquivo,
                        error=str(e),
                    ),
                    fg="yellow",
                )

    # The pack's context still has to reach the prompt when the repository has no
    # skill file of its own — a pack is the whole reason the user configured one.
    return policy_context


def estimate_token_count(text):
    """Estimates the token count using the safe rule of 4 characters per token."""
    return len(text) // 4


def _split_line_chunk(text, max_tokens):
    """Splits arbitrary text by lines (and character slices if needed) keeping each part <= max_tokens."""
    chunks = []
    current = ""
    for line in text.splitlines(keepends=True):
        if estimate_token_count(line) > max_tokens:
            if current:
                chunks.append(current)
                current = ""
            step = max_tokens * 4
            for start in range(0, len(line), step):
                slice_str = line[start : start + step]
                chunks.append(slice_str)
        elif estimate_token_count(current + line) > max_tokens and current:
            chunks.append(current)
            current = line
        else:
            current += line
    if current:
        chunks.append(current)
    return chunks or [text]


def _split_giant_file(file_diff, max_part_tokens):
    """Splits a single file diff that exceeds max_part_tokens into smaller parts."""
    fn_match = re.search(r"^diff --git a/(\S+) b/\S+", file_diff, flags=re.MULTILINE)
    file_name = fn_match.group(1) if fn_match else "file"

    hunk_match = re.search(
        r"^@@ -\d+(?:,\d+)? \+\d+(?:,\d+)? @@", file_diff, flags=re.MULTILINE
    )
    if hunk_match:
        header = file_diff[: hunk_match.start()]
        body = file_diff[hunk_match.start() :]
    else:
        header = ""
        body = file_diff

    hunk_parts = re.split(
        r"(^@@ -\d+(?:,\d+)? \+\d+(?:,\d+)? @@.*)", body, flags=re.MULTILINE
    )
    raw_hunks = []
    if len(hunk_parts) > 1:
        if hunk_parts[0].strip():
            raw_hunks.append(hunk_parts[0])
        for j in range(1, len(hunk_parts), 2):
            hunk_content = hunk_parts[j] + (
                hunk_parts[j + 1] if j + 1 < len(hunk_parts) else ""
            )
            raw_hunks.append(hunk_content)
    else:
        raw_hunks = [body]

    sub_chunks = []
    current_sub = ""
    header_clean = header.strip()

    def _format_part(sub_content, idx):
        prefix = (
            f"{header_clean}\n# [{file_name} - part {idx}]\n\n"
            if header_clean
            else f"# [{file_name} - part {idx}]\n\n"
        )
        return prefix + sub_content

    part_idx = 1
    for hunk in raw_hunks:
        if estimate_token_count(hunk) > max_part_tokens:
            if current_sub:
                sub_chunks.append(_format_part(current_sub, part_idx))
                part_idx += 1
                current_sub = ""
            line_pieces = _split_line_chunk(hunk, max_part_tokens)
            for piece in line_pieces:
                sub_chunks.append(_format_part(piece, part_idx))
                part_idx += 1
        elif (
            estimate_token_count(current_sub + hunk) > max_part_tokens
            and current_sub
        ):
            sub_chunks.append(_format_part(current_sub, part_idx))
            part_idx += 1
            current_sub = hunk
        else:
            current_sub += hunk

    if current_sub:
        sub_chunks.append(_format_part(current_sub, part_idx))

    return sub_chunks or [file_diff]


def split_diff_into_chunks(diff_text, max_tokens=90000, max_part_tokens=None):
    """Splits the diff based on the token limit while preserving file header integrity.

    - max_tokens: Diff size threshold that triggers Map-Reduce (default 90,000).
    - max_part_tokens: Maximum tokens per batch chunk (default 50,000).
    """
    if max_part_tokens is None:
        max_part_tokens = 50000
    if max_part_tokens > max_tokens:
        max_part_tokens = max_tokens

    if estimate_token_count(diff_text) <= max_tokens:
        return [diff_text]

    parts = re.split(r"(^diff --git (?:[abciwos12]/|\S+ ))", diff_text, flags=re.MULTILINE)
    if len(parts) <= 1:
        return _split_line_chunk(diff_text, max_part_tokens)

    file_diffs = []
    if parts[0].strip():
        file_diffs.append(parts[0])
    for i in range(1, len(parts), 2):
        file_d = parts[i] + (parts[i + 1] if i + 1 < len(parts) else "")
        file_diffs.append(file_d)

    chunks = []
    current_chunk = ""

    for file_diff in file_diffs:
        file_tokens = estimate_token_count(file_diff)
        if file_tokens > max_part_tokens:
            if current_chunk:
                chunks.append(current_chunk)
                current_chunk = ""
            file_sub_chunks = _split_giant_file(file_diff, max_part_tokens)
            chunks.extend(file_sub_chunks)
        elif (
            estimate_token_count(current_chunk + file_diff) > max_part_tokens
            and current_chunk
        ):
            chunks.append(current_chunk)
            current_chunk = file_diff
        else:
            current_chunk += file_diff

    if current_chunk:
        chunks.append(current_chunk)

    if not chunks:
        chunks = [diff_text]

    return chunks


def generate_pr_content(
    action_folder,
    action_type,
    diff_text,
    provider="gemini",
    cache_scope="",
    store_diff=False,
):
    """Sends the diff to the AI using System Instruction and returns a parsed JSON.

    The engine has no idea where ``diff_text`` came from and does not need one:
    a local ``git diff`` and a pull request fetched over the API are the same
    text by the time they arrive, so both review flows share this function.

    ``cache_scope`` is appended to the cache key only — never to the prompt the
    model receives — so a review of PR 42 and a review of an identical local
    diff cannot answer each other. The default "" leaves the MD5 of every
    existing local review untouched, so switching a caller to DiffSource
    invalidates no cache.

    ``store_diff`` records the reviewed diff alongside the response, which is
    what lets ``gitpr fix`` patch against the revision that was reviewed rather
    than the working tree of the day it runs.
    """
    if not diff_text or not diff_text.strip():
        click.secho(
            __("⚠️ No diff found. Make some changes before running the command."),
            fg="yellow",
        )
        return None

    # Defensive Binary hunk guard: collapse any U+FFFD-heavy binary hunks that
    # slipped past path excludes or were passed as a raw diff by an external caller.
    diff_text = collapse_binary_hunks(diff_text)

    t_start = time.perf_counter()

    # Cache folder configuration — THE map for the whole project. It used to
    # have three copies (two in metrics.py, one in the dashboard) and all three
    # disagreed: the metrics copies sent fullreview/filereview to folders that
    # do not exist, which is why tokens_actual was always 0 for those commands.
    # Anything that needs to know where a command's cache lives reads it here,
    # from the row it wrote, or not at all.
    action_folder_map = {
        "pr": "pr_desc",
        "commit": "commit",
        "review": "review",
        "fullreview": "review",
        "filereview": "review",
    }
    action_folder = action_folder_map.get(action_type, "misc")

    # Fetch the context from the file corresponding to the action (PR, Commit, or Review)
    skill_context = get_skill_context(action_type)

    from src.domain.policy import get_active_policy

    # What actually keys the cache: the caller's scope plus the policy's.
    # The skill context travels in `instrucao_sistema`, a separate argument the
    # MD5 never sees, so without this the pack's context would reach the model
    # and the cache would still answer from the run before it was activated —
    # the artefact would carry the policy's name over the previous policy's
    # review. Empty without a pack, so no existing cache entry moves. Kept
    # apart from `cache_scope` because that one is still read as the caller's
    # own marker.
    cache_key_scope = cache_scope + get_active_policy().cache_scope()

    # Task Complexity Definition (NEW)
    # Commits use faster/cheaper models. Reviews and PRs use advanced models.
    task_complexity = "simple" if action_type == "commit" else "advanced"

    # System Instruction Definition (Persona and Rules)
    if action_type == "commit":
        instrucao_sistema = (
            skill_context
            if skill_context
            else __("You are a Git expert. Generate concise commit messages.")
        )
        prompt = (
            __(
                "Generate ONLY a JSON object in the format {json_format} for this diff:\n",
                json_format='{"commit_message": "..."}',
            )
            + f"{diff_text}"
        )

    elif action_type in ["review", "fullreview", "filereview"]:
        instrucao_sistema = (
            skill_context
            if skill_context
            else __(
                "You are a Senior Software Architect. Focus on pointing out improvements."
            )
        )

        if action_type in ("review", "fullreview"):
            try:
                from src.config import risk_scoring_in_review_enabled
                if risk_scoring_in_review_enabled():
                    from src.application.use_cases.calculate_risk import execute_calculate_risk
                    from src.domain.risk.risk_explanation import format_ai_risk_context
                    from src.review.diff_source import DiffOrigin, DiffSource

                    is_remote = cache_scope.startswith("::diff-source::")
                    r_source = DiffSource(
                        origin=DiffOrigin.REMOTE_PR if is_remote else DiffOrigin.LOCAL,
                        content=diff_text,
                        identifier="remote_pr" if is_remote else "head",
                    )
                    r_risk = execute_calculate_risk(r_source, include_history=not is_remote)
                    instrucao_sistema = instrucao_sistema + "\n\n" + format_ai_risk_context(r_risk)
            except Exception:
                pass

        if action_type == "filereview":
            prompt = (
                __(
                    "Generate ONLY a JSON object in the format {json_format} with the analysis and improvements for the entire code of this file:\n",
                    json_format='{"review": "..."}',
                )
                + f"{diff_text}"
            )
        else:
            prompt = (
                __(
                    "Generate ONLY a JSON object in the format {json_format} pointing out errors and improvements for this diff:\n",
                    json_format=REVIEW_FINDINGS_JSON,
                )
                + f"{diff_text}"
            )
    else:  # pr
        instrucao_sistema = (
            skill_context
            if skill_context
            else __("You are a Tech Lead writing clean and technical PR descriptions.")
        )
        prompt = (
            __(
                "Generate ONLY a JSON object in the format {json_format} for this diff:\n",
                json_format='{"commit_message": "...", "pr_description": "..."}',
            )
            + f"{diff_text}"
        )

    # ── Inject changed documentation file list as metadata (no content) ──
    # This lets the AI know which docs were touched without consuming tokens
    # on their full prose/markup content (they are excluded from the diff).
    try:
        if action_type in ("pr", "fullreview"):
            # Full diff: compute merge-base to match the diff scope
            base_branch = get_base_branch()
            merge_base_res = subprocess.run(
                ["git", "merge-base", f"origin/{base_branch}", "HEAD"],
                capture_output=True,
                stdin=subprocess.DEVNULL,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            if merge_base_res.returncode == 0 and merge_base_res.stdout.strip():
                ancestor = merge_base_res.stdout.strip()
            else:
                ancestor = None
            changed_docs = get_changed_docs_list(ancestor)
        else:
            # Local diff: compare against HEAD
            changed_docs = get_changed_docs_list()

        if changed_docs:
            docs_section = __("Changed documentation (content excluded from diff):\n")
            for doc in changed_docs:
                docs_section += f"- {doc}\n"
            instrucao_sistema = docs_section + "\n" + instrucao_sistema
            click.secho(
                __(
                    "📄 {count} documentation file(s) excluded from diff (Smart Excludes).",
                    count=len(changed_docs),
                ),
                fg="blue",
                dim=True,
            )
            click.secho(
                f"📚 {__('Learn more:')} {get_doc_url('smart-excludes.md')}",
                fg="blue",
                underline=True,
            )
    except Exception:
        pass  # Non-critical — never block the main flow for this metadata

    # TRY TO RETRIEVE FROM CACHE
    cached_data = get_cached_response(action_folder, prompt + cache_key_scope)
    if cached_data:
        click.secho(__("⚡ Response retrieved from local cache."), fg="green", dim=True)
        from src.metrics import log_command_metric

        duration_ms = int((time.perf_counter() - t_start) * 1000)
        log_command_metric(
            command=action_type,
            status="success",
            provider=provider,
            duration_ms=duration_ms,
            cache_hit=True,
        )
        return cached_data

    # Key Preparation (Now dynamic per Provider)
    api_key = get_api_key(provider)
    if not api_key:
        click.secho(
            __(
                "❌ Error: API Key for provider '{provider}' not found.",
                provider=provider.capitalize(),
            ),
            fg="red",
        )
        return None

    # Fetch the Smart Model (NEW)
    # Send complexity to config.py to return the primary or secondary model
    api_model = get_api_model(provider, task_complexity)
    if not api_model:
        click.secho(
            __(
                "❌ Error: Could not determine model for provider '{provider}'.",
                provider=provider,
            ),
            fg="red",
        )
        return None

    # API CALL
    click.secho(
        __(
            "🤖 GitPR is analyzing your code using {provider} ({model})...\n",
            provider=provider.capitalize(),
            model=api_model,
        ),
        fg="cyan",
    )

    from src.config import get_map_reduce_thresholds
    max_tokens, max_part_tokens = get_map_reduce_thresholds(provider)
    chunks = split_diff_into_chunks(
        diff_text, max_tokens=max_tokens, max_part_tokens=max_part_tokens
    )
    total_meta = {
        "prompt_tokens": 0,
        "completion_tokens": 0,
        "total_tokens": 0,
        "duration_ms": 0,
    }

    def _aggregate_meta(new_meta):
        if new_meta:
            total_meta["prompt_tokens"] += new_meta.get("prompt_tokens", 0)
            total_meta["completion_tokens"] += new_meta.get("completion_tokens", 0)
            total_meta["total_tokens"] += new_meta.get("total_tokens", 0)
            total_meta["duration_ms"] += new_meta.get("duration_ms", 0)
            # Counters add up across chunks; the provider and the model do not —
            # they are scalars, so the last chunk to report one wins. That is the
            # honest reading under map-reduce: if a chunk fell back to the other
            # provider, the row names the one that served the final call.
            if new_meta.get("provider"):
                total_meta["provider"] = new_meta["provider"]
            if new_meta.get("model"):
                total_meta["model"] = new_meta["model"]

    if len(chunks) == 1:
        result_json = call_ai_model(
            provider,
            api_key,
            api_model,
            prompt,
            instrucao_sistema,
            action=action_folder,
        )
        if result_json:
            _aggregate_meta(result_json.pop("_telemetry_meta", None))
    else:
        from src.metrics import log_local_metric

        log_local_metric(
            command="map_reduce",
            status="triggered",
            map_reduce_triggered=True,
            chunks_count=len(chunks),
        )

        click.secho(
            __(
                "📦 Huge diff detected! Processing in {count} batches (Map-Reduce)...",
                count=len(chunks),
            ),
            fg="yellow",
            bold=True,
        )
        click.secho(
            f"📚 {__('Understand why:')} {get_doc_url('map-reduce-diff.md')}\n",
            fg="blue",
            underline=True,
        )
        resumos_parciais = []

        for i, chunk in enumerate(chunks, 1):
            click.secho(
                __(
                    "⏳ Analyzing batch {current}/{total}...",
                    current=i,
                    total=len(chunks),
                ),
                fg="cyan",
                dim=True,
            )

            prompt_parcial = (
                __(
                    "Generate ONLY a JSON object in the format {json_format} containing a technical summary of what was changed in this part ({idx}) of the diff:\n",
                    json_format='{"resumo": "..."}',
                    idx=i,
                )
                + chunk
            )

            resposta_parcial = call_ai_model(
                provider,
                api_key,
                api_model,
                prompt_parcial,
                instrucao_sistema,
                quiet=True,
                action=f"{action_folder}_chunk_{i}",
            )

            if resposta_parcial:
                _aggregate_meta(resposta_parcial.pop("_telemetry_meta", None))
                if "resumo" in resposta_parcial:
                    resumos_parciais.append(
                        f"### Batch {i}\n{resposta_parcial['resumo']}"
                    )

            time.sleep(1)

        if not resumos_parciais:
            click.secho(
                __("❌ Failed to extract context from the partial batches."), fg="red"
            )
            return None

        click.secho(
            __("🔄 Unifying intelligence and generating the final analysis..."),
            fg="yellow",
        )
        diff_unificado = "\n\n".join(resumos_parciais)

        if estimate_token_count(diff_unificado) > max_tokens:
            click.secho(
                __("🔄 Large summary set detected! Running intermediate reduction..."),
                fg="cyan",
                dim=True,
            )
            intermediate_summaries = []
            curr_batch = []
            curr_tokens = 0
            for item in resumos_parciais:
                item_tok = estimate_token_count(item)
                if curr_tokens + item_tok > max_part_tokens and curr_batch:
                    batch_str = "\n\n".join(curr_batch)
                    inter_prompt = (
                        __(
                            "Generate ONLY a JSON object in the format {json_format} consolidating these technical summaries into a unified summary:\n",
                            json_format='{"resumo": "..."}',
                        )
                        + batch_str
                    )
                    inter_res = call_ai_model(
                        provider,
                        api_key,
                        api_model,
                        inter_prompt,
                        instrucao_sistema,
                        quiet=True,
                        action=f"{action_folder}_inter_reduce",
                    )
                    if inter_res and "resumo" in inter_res:
                        intermediate_summaries.append(inter_res["resumo"])
                        _aggregate_meta(inter_res.pop("_telemetry_meta", None))
                    else:
                        intermediate_summaries.append(batch_str)
                    curr_batch = [item]
                    curr_tokens = item_tok
                else:
                    curr_batch.append(item)
                    curr_tokens += item_tok
            if curr_batch:
                batch_str = "\n\n".join(curr_batch)
                inter_prompt = (
                    __(
                        "Generate ONLY a JSON object in the format {json_format} consolidating these technical summaries into a unified summary:\n",
                        json_format='{"resumo": "..."}',
                    )
                    + batch_str
                )
                inter_res = call_ai_model(
                    provider,
                    api_key,
                    api_model,
                    inter_prompt,
                    instrucao_sistema,
                    quiet=True,
                    action=f"{action_folder}_inter_reduce",
                )
                if inter_res and "resumo" in inter_res:
                    intermediate_summaries.append(inter_res["resumo"])
                    _aggregate_meta(inter_res.pop("_telemetry_meta", None))
                else:
                    intermediate_summaries.append(batch_str)
            diff_unificado = "\n\n".join(intermediate_summaries)

        if action_type == "commit":
            prompt = (
                __(
                    "Generate ONLY a JSON object in the format {json_format} for the commit message, unifying these technical summaries:\n",
                    json_format='{"commit_message": "..."}',
                )
                + diff_unificado
            )
        elif action_type in ["review", "fullreview", "filereview"]:
            prompt = (
                __(
                    "Generate ONLY a JSON object in the format {json_format} with a code review focused on improvements, using these summaries:\n",
                    json_format='{"review": "..."}',
                )
                + diff_unificado
            )
        else:
            prompt = (
                __(
                    "Unify these technical summaries and generate ONLY a JSON object in the format {json_format} describing the Pull Request:\n",
                    json_format='{"commit_message": "...", "pr_description": "..."}',
                )
                + diff_unificado
            )

        result_json = call_ai_model(
            provider,
            api_key,
            api_model,
            prompt,
            instrucao_sistema,
            action=action_folder,
        )
        if result_json:
            _aggregate_meta(result_json.pop("_telemetry_meta", None))

    # SAVE TO CACHE AND RETURN
    if result_json:
        save_cached_response(
            action_folder,
            action_type,
            prompt + cache_key_scope,
            result_json,
            meta_raw=total_meta,
            reviewed_diff=diff_text if store_diff else None,
        )
        # Metric for a successful AI-powered command. `total_meta` is handed
        # over whole: this is the only moment the provider's own accounting and
        # this execution are in the same hand, and copying it into the row here
        # is what replaced the after-the-fact join with the cache.
        from src.ledger import extract_modules
        from src.metrics import log_command_metric

        duration_ms = int((time.perf_counter() - t_start) * 1000)
        log_command_metric(
            command=action_type,
            status="success",
            provider=provider,
            tokens_estimated=total_meta.get("total_tokens", 0),
            duration_ms=duration_ms,
            map_reduce_triggered=(len(chunks) > 1),
            meta=total_meta,
            modules=extract_modules(diff_text),
        )
        return result_json

    # Command failed (AI returned None)
    from src.metrics import log_command_metric

    duration_ms = int((time.perf_counter() - t_start) * 1000)
    log_command_metric(
        command=action_type, status="error", provider=provider, duration_ms=duration_ms
    )
    return None


_SKILL_BASE_URL = "https://raw.githubusercontent.com/natanfiuza/gitpr/main/templates/"

# Accidental paste that shipped in templates/gitpr.pr.pt_br.md: the model read it
# as required PR content and echoed it into pr_description. Kept here so installs
# that already downloaded the corrupted skill are corrected on read — downloads
# never overwrite an existing .gitpr/skill/ file.
_CORRUPTED_PR_SKILL_ARTIFACT = '".gitpr.commit.md": "gitpr.commit.md",'

# Template languages that actually ship a gitpr.release.* variant (English has
# no suffix). Other CURRENT_LANG values must not attempt a download.
_RELEASE_SKILL_LANG_SUFFIXES = ("", ".pt_br", ".pt_pt", ".es_es", ".fr_fr")


def download_skill_file(local_name, remote_name, timeout=5, warn_on_exists=True, quiet=False, force=False):
    """Downloads one skill template file into .gitpr/skill/ (never overwrites unless force=True).

    Shared by the ``gitpr --skill`` loop and the release flow first-use
    auto-download. Resolves the destination through ``resolve_skill_path``
    (migrating a legacy root copy), skips existing files and never raises:
    failures are reported through the same localized messages and return
    False.

    Returns:
        True when a fresh download was written, False otherwise.
    """
    file_path = resolve_skill_path(local_name)

    if os.path.exists(file_path) and not force:
        if warn_on_exists and not quiet:
            click.secho(
                __(
                    "⚠️ File {local_name} already exists in this directory. It will not be overwritten.",
                    local_name=local_name,
                ),
                fg="yellow",
            )
        return False

    if not quiet:
        click.echo(__("Downloading {local_name}...", local_name=local_name))
    try:
        with urllib.request.urlopen(_SKILL_BASE_URL + remote_name, timeout=timeout) as response:
            content = response.read().decode("utf-8")

        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, "w", encoding="utf-8", errors="replace") as f:
            f.write(content)
        return True
    except urllib.error.URLError as e:
        if not quiet:
            click.secho(
                __(
                    "❌ Network error while downloading {local_name}: {error}",
                    local_name=local_name,
                    error=e.reason,
                ),
                fg="red",
            )
    except Exception as e:
        if not quiet:
            click.secho(
                __(
                    "❌ Failed to process {local_name}: {error}",
                    local_name=local_name,
                    error=str(e),
                ),
                fg="red",
            )
    return False


def ensure_release_skill_template(quiet=False):
    """Downloads the release skill template on the first ``gitpr release`` run.

    Resolves the remote language variant exactly like ``gitpr --skill``
    (English -> gitpr.release.md, otherwise gitpr.release.<lang>.md), but only
    for languages that ship a template. Never overwrites an existing local
    file and never raises: any failure leaves the release flow on its
    built-in persona. No-op for languages without a remote variant.
    """
    lang_suffix = "" if CURRENT_LANG.startswith("en") else f".{CURRENT_LANG}"
    if lang_suffix not in _RELEASE_SKILL_LANG_SUFFIXES:
        return
    download_skill_file(
        ".gitpr.release.md",
        f"gitpr.release{lang_suffix}.md",
        timeout=3,
        warn_on_exists=False,
        quiet=quiet,
    )


def seed_project_configuration(
    force=False,
    include_all_skills=False,
    quiet=False,
    project_root=None,
):
    """
    Seeds project-local configuration files into .gitpr/conf/ and .gitpr/skill/.

    Files seeded:
      - .gitpr/conf/gitpr.config.yml (PR base branch, via ensure_project_config)
      - .gitpr/conf/gitpr.smart-excludes.json (project-specific smart excludes)
      - .gitpr/skill/.gitpr.linter.yml (local static linter rules)

    If include_all_skills is True, also downloads all AI prompt templates.
    Never overwrites existing files unless force=True.
    Returns a dict with summary details.
    """
    from src.project_config import ensure_project_config

    summary = {
        "config": None,
        "smart_excludes": None,
        "linter": None,
        "skills_downloaded": 0,
    }

    if not quiet:
        click.secho(__("\n🌱 Seeding project configuration files..."), fg="cyan", bold=True)

    # 1. Project config (.gitpr/conf/gitpr.config.yml)
    config_seed = ensure_project_config(start_dir=project_root, force=force)
    summary["config"] = config_seed
    if not quiet:
        if config_seed.error:
            click.secho(
                __(
                    "  ❌ Could not create project configuration: {error}",
                    error=config_seed.error,
                ),
                fg="red",
            )
        elif config_seed.created:
            click.secho(
                __("  ✅ Created: {path}", path=config_seed.path),
                fg="green",
            )
        else:
            click.secho(
                __("  ℹ️  Already exists (preserved): {path}", path=config_seed.path),
                fg="yellow",
            )
        if config_seed.created and config_seed.ignored:
            click.secho(
                __(
                    "  ⚠️ {path} is ignored by .gitignore and will not be versioned.",
                    path=config_seed.path,
                ),
                fg="yellow",
            )

    # 2. Smart excludes (.gitpr/conf/gitpr.smart-excludes.json)
    se_seed = _seed_local_smart_excludes(project_root=project_root, force=force)
    summary["smart_excludes"] = se_seed
    if not quiet:
        if se_seed["error"]:
            click.secho(
                __(
                    "  ❌ Could not create smart excludes: {error}",
                    error=se_seed["error"],
                ),
                fg="red",
            )
        elif se_seed["created"]:
            click.secho(
                __("  ✅ Created: {path}", path=se_seed["path"]),
                fg="green",
            )
        else:
            click.secho(
                __("  ℹ️  Already exists (preserved): {path}", path=se_seed["path"]),
                fg="yellow",
            )

    # 3. Linter (.gitpr/skill/.gitpr.linter.yml)
    linter_path = resolve_skill_path(".gitpr.linter.yml")
    linter_exists = os.path.exists(linter_path)
    if CURRENT_LANG == "en_us":
        lang_suffix = ""
    else:
        lang_suffix = f".{CURRENT_LANG}"
    remote_linter = f"gitpr.linter{lang_suffix}.yml"

    linter_downloaded = False
    if not linter_exists or force:
        linter_downloaded = download_skill_file(
            ".gitpr.linter.yml",
            remote_linter,
            timeout=5,
            warn_on_exists=False,
            quiet=quiet,
            force=force,
        )
    summary["linter"] = {
        "path": linter_path,
        "created": linter_downloaded,
        "already_existed": linter_exists and not force,
    }
    if not quiet:
        if linter_downloaded:
            click.secho(
                __("  ✅ Created: {path}", path=linter_path),
                fg="green",
            )
        elif linter_exists and not force:
            click.secho(
                __("  ℹ️  Already exists (preserved): {path}", path=linter_path),
                fg="yellow",
            )

    # 4. Optional: all skills
    if include_all_skills:
        summary["skills_downloaded"] = generate_skill_template()

    if not quiet:
        click.secho(__("\n✨ Project configuration seed complete!"), fg="green", bold=True)

    return summary


def generate_skill_template():
    """
    Downloads templates directly from the official repository.
    Now dynamically supports languages.
    """
    click.secho(
        __("\n📥 Starting GitPR templates configuration..."), fg="cyan", bold=True
    )

    # Language logic:
    # - English (en) = original file without suffix (e.g.: gitpr.issue.md)
    # - Other languages = file with suffix (e.g.: gitpr.issue.pt_br.md)
    # - Linter and thinking-words are language-independent
    if CURRENT_LANG.startswith("en"):
        lang_suffix = ""  # english is the default, no suffix
    else:
        lang_suffix = f".{CURRENT_LANG}"  # e.g.: .pt_br

    files_to_download = {
        ".gitpr.commit.md": f"gitpr.commit{lang_suffix}.md",
        ".gitpr.pr.md": f"gitpr.pr{lang_suffix}.md",
        ".gitpr.review.md": f"gitpr.review{lang_suffix}.md",
        ".gitpr.linter.yml": f"gitpr.linter{lang_suffix}.yml",
        ".gitpr.filereview.md": f"gitpr.filereview{lang_suffix}.md",
        ".gitpr.blame.md": f"gitpr.blame{lang_suffix}.md",
        ".gitpr.issue.md": f"gitpr.issue{lang_suffix}.md",
        ".gitpr.release.md": f"gitpr.release{lang_suffix}.md",
        ".gitpr.fix.md": f"gitpr.fix{lang_suffix}.md",
        ".gitpr.tests.md": f"gitpr.tests{lang_suffix}.md",
        ".gitpr.explain.md": f"gitpr.explain{lang_suffix}.md",
        ".gitpr.mentor.md": f"gitpr.mentor{lang_suffix}.md",
    }

    success_count = 0

    # Also seed project-local smart-excludes (GEMINI.md:613)
    _seed_local_smart_excludes()

    for local_name, remote_name in files_to_download.items():
        # Skip existing files and count only fresh downloads (download_skill_file
        # also migrates any legacy root copy into .gitpr/skill/).
        if download_skill_file(local_name, remote_name, timeout=5):
            success_count += 1

    if success_count > 0:
        click.secho(
            __("\n✅ Base templates successfully configured!"), fg="green", bold=True
        )
        click.echo(
            __(
                "You can now open the generated files in '.gitpr/skill/' and customize the tool's behavior for your project:\n"
            )
        )
        click.echo(
            __(
                "  1. Architecture rules for AI in '.gitpr/skill/.gitpr.pr.md' and '.gitpr/skill/.gitpr.review.md'\n"
            )
        )
        click.echo(__("  2. Local regex rules in '.gitpr/skill/.gitpr.linter.yml'\n"))
    else:
        click.echo(__("\nNo new files were downloaded."))


def get_base_branch(quiet=False):
    """Discovers the remote main branch (e.g.: main or master).

    ``quiet`` suppresses the fallback warning. The PR target resolver runs in
    the configuration TUI and in the MCP server, where printing behind the
    screen or into the JSON-RPC stream would corrupt the output; the diff
    builder still reports the fallback on the normal path.
    """
    try:
        # Fetch the default branch reference from the remote
        result = subprocess.run(
            ["git", "symbolic-ref", "refs/remotes/origin/HEAD"],
            capture_output=True,
            stdin=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
        )
        # The return is something like 'refs/remotes/origin/main', so we get the last part
        return result.stdout.strip().split("/")[-1]
    except subprocess.CalledProcessError:
        if not quiet:
            click.secho(
                __(
                    "⚠️ Warning: Remote main branch not detected. Assuming 'main' as default fallback."
                ),
                fg="yellow",
            )
        return "main"  # Default fallback if not found


def get_git_full_diff():
    """Fetches and captures the diff between the remote main branch and the current state."""
    click.secho(__("🔄 Synchronizing with remote repository (git fetch)..."), fg="cyan")
    try:
        # Fetch to ensure we know where origin/main is
        subprocess.run(
            ["git", "fetch", "origin"],
            check=True,
            capture_output=True,
            stdin=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

        base_branch = get_base_branch()

        # Find the commit HASH where your branch was born (the common ancestor)
        merge_base_res = subprocess.run(
            ["git", "merge-base", f"origin/{base_branch}", "HEAD"],
            capture_output=True,
            stdin=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
        )
        ancestor_hash = merge_base_res.stdout.strip()

        # Diff between that HASH and your CURRENT WORKSPACE (without using HEAD)
        # By passing only the hash, Git compares that commit with the files on your disk.
        cmd = [
            "git",
            "diff",
            "-U1",
            "-w",
            "-M",
            "-B",
            ancestor_hash,
            "--",
        ] + SMART_EXCLUDES
        result = subprocess.run(
            cmd,
            capture_output=True,
            stdin=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
        )
        return collapse_binary_hunks(result.stdout)

    except subprocess.CalledProcessError as e:
        click.secho(__("❌ Error calculating diff: {error}", error=e.stderr), fg="red")
        return None


def effective_hook_lang():
    """The language the hooks should be installed in.

    SCRIPTS_LANG is the user's choice, set on the configuration screen; empty
    means "follow the interface language". It is read from the FILE rather than
    os.getenv() because load_dotenv(override=False) lets a variable exported in
    the shell beat the value the user just edited.
    """
    chosen = (read_env_file_values().get("SCRIPTS_LANG") or "").strip().lower()
    return chosen or _interface_lang()


def _interface_lang():
    """The interface language as it is right now.

    This module holds a frozen copy from `from src.i18n import CURRENT_LANG`,
    and i18n.set_lang() — the one --lang calls — rebinds the original instead
    of mutating it, so the copy never sees the override. "Follow the interface
    language" has to mean the language the user is looking at, so read it at
    call time.
    """
    from src.i18n import CURRENT_LANG

    return (CURRENT_LANG or "").lower()


def install_git_hooks():
    """Downloads and installs Git hook scripts with i18n support.

    Installs the hooks in the effective language — SCRIPTS_LANG when the user
    chose one, the interface language otherwise — trying the language-specific
    scripts first (e.g. pre-commit-template.pt_br.sh) and falling back to the
    English base version when a translation is unavailable.

    After a successful install, stamps SCRIPTS_VERSION and
    SCRIPTS_INSTALLED_LANG in ~/.gitpr/.env so the auto-sync check can skip
    network calls. SCRIPTS_LANG is NOT written here: it is the user's choice,
    and comparing a choice against itself could never detect a language change.
    """
    hooks_dir = os.path.join(os.getcwd(), ".git", "hooks")

    if not os.path.exists(hooks_dir):
        click.secho(
            __("❌ Error: .git folder not found. Run at the project root."), fg="red"
        )
        return False

    hook_lang = effective_hook_lang()

    # Build language suffix (e.g. ".pt_br", ".fr") — English = no suffix
    lang_suffix = ""
    if HOOK_SCRIPT_SUFFIXES.get(hook_lang):
        lang_suffix = f".{HOOK_SCRIPT_SUFFIXES[hook_lang]}"

    # Mapping: Hook Name in Git -> Template Name on GitHub
    hooks_to_install = {
        "pre-commit": "pre-commit-template.sh",
        "prepare-commit-msg": "prepare-commit-msg-template.sh",
        "post-checkout": "post-checkout-template.sh",
        "pre-push": "pre-push-template.sh",
        "post-merge": "post-merge-template.sh",
    }

    success_count = 0

    for hook_name, template_name in hooks_to_install.items():
        hook_path = os.path.join(hooks_dir, hook_name)

        # Try language-specific URL first, fall back to base (English)
        urls_to_try = []
        if lang_suffix:
            # Insert suffix before .sh: "pre-commit-template" + ".pt_br" + ".sh"
            base_name = template_name[:-3]  # strip .sh
            urls_to_try.append(f"{SCRIPTS_BASE_URL}{base_name}{lang_suffix}.sh")
        urls_to_try.append(f"{SCRIPTS_BASE_URL}{template_name}")

        downloaded = False
        for url in urls_to_try:
            try:
                click.secho(
                    __("📥 Downloading {hook_name}...", hook_name=hook_name), fg="cyan"
                )

                with urllib.request.urlopen(url) as response:
                    content = response.read().decode("utf-8")

                with open(hook_path, "w", encoding="utf-8") as f:
                    f.write(content)

                # Apply execution permission (chmod +x)
                st = os.stat(hook_path)
                os.chmod(hook_path, st.st_mode | stat.S_IEXEC)

                success_count += 1
                downloaded = True
                break  # success — skip fallback URLs
            except urllib.error.HTTPError as e:
                # 404 on language variant is expected — silently try fallback
                if e.code == 404 and url != urls_to_try[-1]:
                    continue
                click.secho(
                    __(
                        "⚠️ Failed to install {hook_name}: HTTP {code}",
                        hook_name=hook_name,
                        code=e.code,
                    ),
                    fg="yellow",
                )
            except Exception as e:
                click.secho(
                    __(
                        "⚠️ Failed to install {hook_name}: {error}",
                        hook_name=hook_name,
                        error=str(e),
                    ),
                    fg="yellow",
                )

        # If the first URL (language-specific) failed and we're about to try the fallback,
        # the loop continues naturally. If the last URL also fails, we just move on.

    # Only stamp the version marker when ALL hooks installed successfully,
    # so a partial failure is retried on the next run.
    if success_count == len(hooks_to_install):
        try:
            os.makedirs(os.path.dirname(ENV_FILE), exist_ok=True)
            set_key(ENV_FILE, "SCRIPTS_VERSION", __scripts_version__)
            # What is ON DISK. SCRIPTS_LANG — what the user asked for — is left
            # alone: the two are compared by the auto-sync gate, and they are
            # only ever equal by accident right after an install.
            set_key(ENV_FILE, "SCRIPTS_INSTALLED_LANG", hook_lang)
        except Exception:
            pass  # non-fatal — will retry next run

    if success_count == len(hooks_to_install):
        click.secho(
            f"📚 {__('Documentation:')} {get_doc_url('hooks-versioning.md')}",
            fg="blue",
            underline=True,
        )

    return success_count == len(hooks_to_install)


def check_and_update_hooks_scripts():
    """Silent auto-sync of installed Git hooks (version + language gated).

    Called on every gitpr execution.  Compares SCRIPTS_VERSION and
    SCRIPTS_INSTALLED_LANG in ~/.gitpr/.env against the shipped version and the
    language the hooks should be in.  When they match the check is a single
    .env read with no network I/O.

    The language comparison is between what is ON DISK and what is WANTED, two
    independent sources: switching SCRIPTS_LANG on the configuration screen
    reinstalls once, and the next run goes back to the fast path. Comparing the
    wanted language against itself — which is what the marker meant before —
    could never notice a change.

    When they differ (or are missing) and the current project has a
    .git/hooks directory, hooks are re-downloaded in the wanted language.
    On success the markers are stamped so future runs skip the network.
    """
    # Fast path: version + language already match (pure .env read, no network)
    load_dotenv(ENV_FILE)
    env_version = os.getenv("SCRIPTS_VERSION")
    installed_lang = os.getenv("SCRIPTS_INSTALLED_LANG", "")

    wanted_lang = effective_hook_lang()

    if env_version == __scripts_version__ and installed_lang == wanted_lang:
        return  # up to date — nothing to do

    # Only sync projects that actually have hooks installed (or could have them)
    hooks_dir = os.path.join(os.getcwd(), ".git", "hooks")
    if not os.path.exists(hooks_dir):
        return  # not a git project or no hooks dir — keep gate open (don't stamp)

    # Versions differ or missing → re-download
    click.secho(__("🔍 Checking hook scripts version..."), fg="cyan", dim=True)
    click.secho(
        __("   Current: {current} (from .env)", current=env_version or __("none")),
        fg="white",
        dim=True,
    )
    click.secho(
        __("   Latest: {latest} (from code)", latest=__scripts_version__),
        fg="white",
        dim=True,
    )
    click.secho(
        __("📦 Updating scripts to {version}...", version=__scripts_version__),
        fg="cyan",
    )
    if wanted_lang:
        click.secho(
            __("   Hooks language: {lang}", lang=wanted_lang), fg="white", dim=True
        )

    install_git_hooks()

    # Re-read to confirm stamping
    load_dotenv(ENV_FILE, override=True)
    if os.getenv("SCRIPTS_VERSION") == __scripts_version__:
        click.secho(__("✅ Scripts synced successfully!"), fg="green")
        click.secho(
            f"📚 {__('Documentation:')} {get_doc_url('hooks-versioning.md')}",
            fg="blue",
            underline=True,
        )


def run_install_wizard():
    """
    Interactive setup wizard combining project config seed, --skill, --installhooks, MCP install, and API key check.

    Asks for confirmation before each step and prints a documentation URL at the end.
    """
    click.secho(
        __("\n🔧 Starting GitPR Interactive Setup Wizard..."), fg="cyan", bold=True
    )
    click.echo(
        __("This wizard will guide you through the essential GitPR setup steps.\n")
    )

    # ------------------------------------------------------------------
    # Step 1: Project Local Configuration (.gitpr/conf/)
    # ------------------------------------------------------------------
    click.secho(__("Step 1 of 5: Project Local Configuration"), fg="yellow", bold=True)
    click.echo(
        __(
            "Initializes project-specific configuration files in '.gitpr/conf/' (PR base branch, Smart Excludes)."
        )
    )
    if click.confirm(__("Proceed with project local configuration?"), default=True):
        seed_project_configuration(force=False, include_all_skills=False, quiet=False)
    else:
        click.echo(__("Skipped.\n"))

    # ------------------------------------------------------------------
    # Step 2: Skill Templates (equivalent to --skill)
    # ------------------------------------------------------------------
    click.secho(__("\nStep 2 of 5: Skill Templates"), fg="yellow", bold=True)
    click.echo(
        __(
            "Downloads template files (.gitpr.*.md, .gitpr.linter.yml) into the .gitpr/skill/ folder."
        )
    )
    click.echo(
        __("These files allow customizing AI behavior for your team's conventions.")
    )
    if click.confirm(__("Proceed with downloading skill templates?"), default=True):
        generate_skill_template()
        if click.confirm(
            __(
                "Would you like to configure an external linter bridge (ESLint, PHPCS, Stylelint)?"
            ),
            default=False,
        ):
            from src.linter_wizard import run_linter_setup_wizard

            run_linter_setup_wizard()
    else:
        click.echo(__("Skipped.\n"))

    # ------------------------------------------------------------------
    # Step 3: Git Hooks (equivalent to --installhooks)
    # ------------------------------------------------------------------
    click.secho(__("\nStep 3 of 5: Git Hooks"), fg="yellow", bold=True)
    click.echo(
        __(
            "Installs pre-commit (static linter) and prepare-commit-msg (AI commit messages) hooks."
        )
    )
    click.echo(
        __("This enables automatic validation and AI assistance before every commit.")
    )
    if click.confirm(__("Proceed with installing Git hooks?"), default=True):
        if install_git_hooks():
            click.secho(
                __("✅ Git Hooks successfully installed!"), fg="green", bold=True
            )
        else:
            click.secho(__("⚠️ Some hooks could not be installed."), fg="yellow")
    else:
        click.echo(__("Skipped.\n"))

    # ------------------------------------------------------------------
    # Step 4: MCP Configuration (equivalent to gitpr-mcp --install auto)
    # ------------------------------------------------------------------
    click.secho(__("\nStep 4 of 5: MCP Configuration"), fg="yellow", bold=True)
    click.echo(
        __(
            "Auto-detects and configures GitPR for VS Code, Cursor, Claude Desktop, and Zed."
        )
    )
    click.echo(
        __(
            "This lets AI-powered editors use GitPR tools directly without the terminal."
        )
    )
    if click.confirm(__("Proceed with MCP configuration?"), default=True):
        # Lazy import to avoid circular dependency at module level
        from src.mcp_server import _run_install

        _run_install("auto")
    else:
        click.echo(__("Skipped.\n"))

    # ------------------------------------------------------------------
    # Step 5: API Key Check
    # ------------------------------------------------------------------
    click.secho(__("\nStep 5 of 5: API Key Configuration"), fg="yellow", bold=True)
    provider = get_ai_provider()
    existing_key = get_api_key(provider)
    if existing_key:
        click.secho(
            __(
                "✅ API key for {provider} is already configured.",
                provider=provider.capitalize(),
            ),
            fg="green",
        )
    else:
        click.echo(
            __("No API key found for {provider}.", provider=provider.capitalize())
        )
        if click.confirm(__("Would you like to configure it now?"), default=True):
            setup_environment()
        else:
            click.echo(
                __(
                    "You can configure it later by running 'gitpr' or editing ~/.gitpr/.env manually."
                )
            )

    # ------------------------------------------------------------------
    # Final: documentation URL
    # ------------------------------------------------------------------
    click.echo("")
    click.secho(__("\n✅ Setup wizard complete!"), fg="green", bold=True)
    click.echo(__("For more details, see the full documentation:"))
    click.secho(f"  {get_doc_url('install-wizard.md')}", fg="blue", underline=True)
    click.echo("")


# Forge keys offered by 'gitpr --init' when the user declines the detection —
# must stay in sync with the factory registry (src/infrastructure/scm/factory.py).
_SCM_INIT_FORGES = ("github", "gitlab", "bitbucket", "azure_devops")
_SCM_INIT_ATTEMPTS = 3


def run_scm_init_wizard():
    """
    Interactive SCM forge configuration wizard (gitpr --init).

    Configures the forge of *this repository* (ADR-0028). Detects it from the
    origin remote URL, lets the user confirm or override the provider, prompts
    for the provider extras (organization / project for Azure DevOps, username
    for Bitbucket, optional API base URL), collects the access token and
    validates it against the forge API (up to _SCM_INIT_ATTEMPTS attempts; 401
    re-prompts, network/server failures abort).

    Nothing is written when validation fails. On success the token is stored in
    the slot of its own forge (GITLAB_TOKEN_ENCRYPTED, …), the base URL and the
    extras follow, and a project override is recorded in
    .gitpr/conf/gitpr.config.yml only when the chosen forge is not the one the
    remote already implies — a repository that relies on detection keeps its
    project file clean.
    """
    from src.infrastructure.scm import (
        ScmProviderError,
        detect_provider_from_remote,
        provider_display_name,
        provider_is_github,
        resolve_scm_provider,
    )
    from src.scm_settings import (
        BASE_URL_KEYS,
        EXTRA_ENV_KEYS,
        TOKEN_KEYS,
        migrate_legacy_scm_config,
    )
    from src.tui_issue import (
        _error_message,
        _no_longer_valid_message,
        _show_auth_instructions,
    )

    click.secho(
        __("\n🔧 Starting GitPR SCM Forge Configuration Wizard..."),
        fg="cyan",
        bold=True,
    )
    click.echo(
        __(
            "Configures the forge GitPR uses for this repository's pull requests and issues, and stores the access token that authenticates you.\n"
        )
    )

    # Move the legacy global SCM keys first: a repository that was configured
    # before this wizard changed scope must not look unconfigured here.
    migrate_legacy_scm_config()

    raw_remote = get_origin_remote_url()
    if not raw_remote:
        click.secho(
            __(
                "❌ No origin remote repository identified. Run 'gitpr --init' inside a repository that has a configured remote."
            ),
            fg="red",
        )
        return

    click.echo(__("Repository: {remote}", remote=raw_remote))

    # default=None keeps "recognised as GitHub" apart from "not recognised":
    # a self-hosted host must ask instead of silently becoming GitHub.
    detected = detect_provider_from_remote(raw_remote, default=None)
    if detected is None:
        click.secho(
            __("⚠️ The forge of this remote is not recognised. Choose it below."),
            fg="yellow",
        )
        provider_key = ""
    elif click.confirm(
        __(
            "Detected forge: {provider}. Configure GitPR to use it for pull requests and issues?",
            provider=provider_display_name(detected),
        ),
        default=True,
    ):
        provider_key = detected
    else:
        provider_key = ""

    while provider_key not in _SCM_INIT_FORGES:
        provider_key = click.prompt(
            __("Enter the forge key ({providers}):", providers=", ".join(_SCM_INIT_FORGES))
        ).strip().lower()

    label = provider_display_name(provider_key)

    # The override already recorded in the project file, if any. The override
    # is rewritten below only when it disagrees with what was just chosen.
    existing_override = (
        read_project_config().provider or ""
    ).strip().lower()
    write_override = provider_key != detected or bool(
        existing_override and existing_override != provider_key
    )

    # Provider extras — required up-front because fail-fast providers
    # (Azure DevOps organization/project, Bitbucket username) refuse to be
    # constructed without them.
    extras = {}
    if provider_key == "azure_devops":
        extras["organization"] = click.prompt(__("Organization name:")).strip()
        extras["project"] = click.prompt(__("Project name:")).strip()
    elif provider_key == "bitbucket":
        extras["username"] = click.prompt(__("Username:")).strip()

    provider = resolve_scm_provider(dict(provider=provider_key, **extras))

    # API base URL: the value already configured for this forge is the default,
    # so a self-hosted repository is validated against the host its next run
    # will use. Only a value that differs from the cloud default is persisted;
    # accepting the cloud default clears a stored override.
    base_url = None
    clear_base_url = False
    if provider_key != "github":
        cloud_default = provider.default_base_url().rstrip("/")
        stored_base = (os.getenv(BASE_URL_KEYS[provider_key]) or "").rstrip("/")
        chosen = (
            click.prompt(
                __("API base URL:"), default=stored_base or cloud_default
            ).strip().rstrip("/")
            or cloud_default
        )
        if chosen != cloud_default:
            base_url = chosen
            provider = resolve_scm_provider(
                dict(provider=provider_key, base_url=base_url, **extras)
            )
        elif stored_base:
            clear_base_url = True

    # Access token — instructions first, then a hidden prompt. NOT persisted
    # yet: "persist only on success" means validation must pass first.
    repo_display = ""
    try:
        repo_display = describe_repo(provider.parse_repo_ref(raw_remote))
    except ValueError:
        pass  # Instructions fall back to the generic "your-repository" text.

    _show_auth_instructions(provider, repo_display)
    if provider_is_github(provider):
        token_prompt = __("Paste your Token (PAT) here")
    else:
        token_prompt = __("Paste your {provider} token here", provider=label)
    raw_token = click.prompt(token_prompt, hide_input=True).strip()

    for attempt in range(1, _SCM_INIT_ATTEMPTS + 1):
        try:
            provider.with_token(raw_token).test_connection()
        except ScmProviderError as exc:
            if exc.http_status == 401:
                # Invalid/expired token — warn and re-prompt while attempts last.
                click.secho(
                    _no_longer_valid_message(provider, _error_message(exc, provider_is_github(provider), label)),
                    fg="yellow",
                )
                if attempt < _SCM_INIT_ATTEMPTS:
                    raw_token = click.prompt(token_prompt, hide_input=True).strip()
                    continue
                click.secho(
                    __(
                        "❌ Could not validate the {provider} token after {attempts} attempts. Run 'gitpr --init' again with a valid token.",
                        provider=label,
                        attempts=_SCM_INIT_ATTEMPTS,
                    ),
                    fg="red",
                )
                return
            # Network/server-side failures cannot be fixed by re-prompting.
            click.secho(
                __(
                    "❌ {provider} configuration failed: {error}",
                    provider=label,
                    error=_error_message(exc, provider_is_github(provider), label),
                ),
                fg="red",
            )
            return
        break

    # Persist only on success (validation above passed).
    project_path = project_config_path()
    if write_override:
        try:
            # Preserves pull_request: and every other key in the file.
            write_project_field_values(
                {SCM_PROVIDER_FIELD: provider_key}, path=project_path
            )
        except (OSError, ValueError) as exc:
            click.secho(
                __(
                    "⚠️ Could not record the forge in the project configuration: {error}",
                    error=str(exc),
                ),
                fg="yellow",
            )

    try:
        set_key(ENV_FILE, TOKEN_KEYS[provider_key], encrypt_data(raw_token))
        if clear_base_url:
            set_key(ENV_FILE, BASE_URL_KEYS[provider_key], "")
        for env_key, value in (
            (BASE_URL_KEYS[provider_key], base_url),
            (EXTRA_ENV_KEYS["organization"], extras.get("organization")),
            (EXTRA_ENV_KEYS["project"], extras.get("project")),
            (EXTRA_ENV_KEYS["username"], extras.get("username")),
        ):
            if value:
                set_key(ENV_FILE, env_key, value)
    except OSError as exc:
        click.secho(
            __(
                "⚠️ The {provider} token was validated but could not be saved in {path}: {error}",
                provider=label,
                path=ENV_FILE,
                error=str(exc),
            ),
            fg="yellow",
        )
        return

    click.secho(
        __(
            "✅ {provider} is the forge of {repo}! Pull requests and issues will use it from now on.\n",
            provider=label,
            repo=repo_display or raw_remote,
        ),
        fg="green",
        bold=True,
    )

    if write_override:
        click.secho(
            __(
                "📌 Recorded in {path}. Commit it to share the forge with your team.\n",
                path=project_path,
            ),
            dim=True,
        )

    # Configured forge means pull requests are about to be published, and those
    # carry the GitPR badge. Said here, once, at the moment that starts being
    # true — never as a prompt, and never again after this wizard.
    click.secho(
        __(
            "🏷️ Pull requests published by GitPR carry a GitPR badge with the linter counts of the diff.\n"
            "Set GITPR_BADGE=false to publish without it.\n"
        ),
        dim=True,
    )


def get_branch_history_text():
    """Compiles the Git Log and PR Cache of the current branch to generate the epic context."""
    branch = get_current_branch()
    base_branch = get_base_branch()
    repo_name = get_repo_name()

    click.secho(
        __(
            "🔄 Compiling history of repository '{repo_name}', branch '{branch}' against '{base_branch}'...",
            repo_name=repo_name,
            branch=branch,
            base_branch=base_branch,
        ),
        fg="cyan",
    )

    hybrid_context = __(
        "Repository: {repo_name}\nBranch History Summary: {branch}\n\n",
        repo_name=repo_name,
        branch=branch,
    )

    # Get the real Git Commits
    try:
        # Get the timeline since the merge base
        merge_base_res = subprocess.run(
            ["git", "merge-base", f"origin/{base_branch}", "HEAD"],
            capture_output=True,
            stdin=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
        )
        ancestor_hash = merge_base_res.stdout.strip()

        # Format: Hash | Date | Author | Message
        git_log_res = subprocess.run(
            [
                "git",
                "log",
                f"{ancestor_hash}..HEAD",
                "--format=%h | %ad | %an | %s",
                "--date=short",
            ],
            capture_output=True,
            stdin=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
        )
        git_log = git_log_res.stdout.strip()

        hybrid_context += __("=== REGISTERED COMMITS ===\n")
        if git_log:
            hybrid_context += f"{git_log}\n\n"
        else:
            hybrid_context += __("No exclusive commits found in this branch.\n\n")

    except subprocess.CalledProcessError as e:
        click.secho(
            __("⚠️ Warning: Could not get Git Log: {error}", error=e.stderr), fg="yellow"
        )

    # Get the historical AI memory (Cache of old PRs from this repo + branch)
    cached_prs = get_cached_pr_descriptions(repo_name, branch)
    if cached_prs:
        hybrid_context += f"{cached_prs}\n"
    else:
        hybrid_context += __(
            "=== AI PR HISTORY ===\nNo previous AI-generated PR found in cache for this branch.\n"
        )

    return hybrid_context


def has_uncommitted_changes():
    """Returns True if there are uncommitted changes (staged or unstaged)."""
    try:
        result = subprocess.run(
            ["git", "diff", "HEAD", "--stat"],
            capture_output=True,
            stdin=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        return bool(result.stdout.strip())
    except Exception:
        return False


def get_uncommitted_summary():
    """Returns {'staged': [...], 'unstaged': [...], 'untracked': [...]} path lists
    parsed from 'git status --porcelain'.

    A file may appear in both 'staged' and 'unstaged' when it has staged changes
    AND additional unstaged modifications (e.g. 'MM' = staged mod + unstaged mod,
    'AM' = staged add + unstaged mod).
    """
    try:
        result = subprocess.run(
            ["git", "-c", "core.quotepath=false", "status", "--porcelain"],
            capture_output=True,
            stdin=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        summary = {"staged": [], "unstaged": [], "untracked": []}
        for line in result.stdout.splitlines():
            if not line.strip():
                continue
            x, y = line[0], line[1]
            path = line[3:].strip()
            if x == "?" and y == "?":
                summary["untracked"].append(path)
            else:
                if x in ("M", "D", "A", "R", "C"):
                    summary["staged"].append(path)
                if y in ("M", "D"):
                    summary["unstaged"].append(path)
        return summary
    except Exception:
        return {"staged": [], "unstaged": [], "untracked": []}


def get_unstaged_files():
    """Returns list of (filepath, status_label) for files with working-tree changes.

    status_label: 'new' (untracked '??'), 'mod' (any unstaged modification:
    ' M', 'MM', 'AM', 'RM', ...), 'del' (any unstaged deletion: ' D', 'MD', 'AD', ...).
    Staged-only changes ('M ', 'A ', 'D ') are NOT returned.
    """
    try:
        result = subprocess.run(
            ["git", "-c", "core.quotepath=false", "status", "--porcelain"],
            capture_output=True,
            stdin=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        files = []
        for line in result.stdout.splitlines():
            if not line.strip():
                continue
            status_x = line[0] if len(line) > 0 else ""
            status_y = line[1] if len(line) > 1 else ""
            filepath = line[3:].strip()
            if status_y in ("M", "D") or (status_x == "?" and status_y == "?"):
                if status_x == "?" and status_y == "?":
                    status_label = "new"
                elif status_y == "M":
                    status_label = "mod"
                else:  # status_y == "D"
                    status_label = "del"
                files.append((filepath, status_label))
        return files
    except Exception:
        return []


def get_unstaged_categorized():
    """Returns {'new': [...], 'modified': [...], 'deleted': [...]} with unstaged
    file paths, using the canonical labels from get_unstaged_files()."""
    result = {"new": [], "modified": [], "deleted": []}
    for filepath, label in get_unstaged_files():
        if label == "new":
            result["new"].append(filepath)
        elif label == "mod":
            result["modified"].append(filepath)
        else:  # label == "del"
            result["deleted"].append(filepath)
    return result


def stage_files(filepaths):
    """Run git add on the given file paths.

    Returns (success, message): on failure, message carries git's error
    output so callers can surface the real reason instead of a generic
    warning (empty string when the staging succeeded).
    """
    if not filepaths:
        return True, ""
    try:
        result = subprocess.run(
            ["git", "add"] + filepaths,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if result.returncode == 0:
            return True, ""
        return False, (result.stderr or result.stdout).strip()
    except Exception as e:
        return False, str(e)


COAUTHOR_TRAILER = "Co-Authored-By: Gitpr-cli <gitpr@natanfiuza.dev.br>"


def append_coauthor_trailer(message):
    """Append the Gitpr-cli co-author trailer to a commit message (idempotent).

    The extra blank line keeps the trailer out of the first body line, so it
    does not show up in GitHub's collapsed commit previews at first glance.
    """
    message = (message or "").strip()
    if not coauthor_enabled() or COAUTHOR_TRAILER in message:
        return message
    if not message:
        return COAUTHOR_TRAILER
    return f"{message}\n\n\n{COAUTHOR_TRAILER}"


def execute_git_commit(message, no_verify=False):
    """Executes git commit -m with optional --no-verify. Returns (success: bool, output: str)."""
    cmd = ["git", "commit", "-m", message]
    if no_verify:
        cmd.insert(2, "--no-verify")
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, encoding="utf-8", errors="replace"
        )
        return (result.returncode == 0, result.stdout + result.stderr)
    except Exception as e:
        return (False, str(e))
