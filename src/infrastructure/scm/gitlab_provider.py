"""GitLabProvider — GitLab REST API v4 implementation of the ScmProvider contract.

Behavioral notes:
  - Auth header is "PRIVATE-TOKEN: {token}" (Personal Access Token).
  - The project is addressed as `quote(f"{workspace}/{name}", safe="")` — the
    full namespace including subgroups, URL-encoded as one path segment.
    Never embed a raw namespace into a project URL.
  - The MR number the user sees is the merge request *iid* (project-scoped),
    never the global MR id — PullRequestResult.id/number both carry the iid.
  - GitLab v4 has no draft flag on MR creation: a draft request is expressed
    as the "Draft: " title prefix, which GitLab renders as the draft badge.
  - The v4 merge endpoint takes no merge_method: the strategy argument exists
    for interface parity only and is ignored (GitLab merges server-side).
  - Errors RAISE ScmProviderError like every provider (http_status 0 = network).
"""

import re
from urllib.parse import quote

import requests

from src.i18n import __
from src.infrastructure.scm.base import (
    IssueInfo,
    IssueRequest,
    IssueResult,
    PullRequestRequest,
    PullRequestResult,
    RepoRef,
    ScmProvider,
    ScmProviderError,
    TransferTargetRepo,
    within_window,
)

# Matches any git remote URL: optional user@, host (with optional port), then
# ":" (ssh) or "/" (https) and the namespace path. The host is deliberately
# permissive — self-managed GitLab instances live on arbitrary hostnames.
_REMOTE_RE = re.compile(r"^(?:[^/@]+@)?(?P<host>[^/:]+(?::\d+)?)[:/](?P<path>.+?)(?:\.git)?/?$")

DISPLAY_NAME = "GitLab"


def _extract_error_message(response):
    """Best-effort extraction of GitLab's error payload.

    GitLab answers with either a plain string, `{"message": "<str>"}` or
    `{"message": {"field": ["reason", ...]}}` for validation errors.
    """
    try:
        j = response.json()
    except Exception:
        return response.text
    if isinstance(j, dict):
        message = j.get("message")
        if isinstance(message, str):
            return message
        if isinstance(message, dict):
            parts = []
            for field, reasons in message.items():
                if isinstance(reasons, list):
                    parts.append(f"{field}: {', '.join(str(r) for r in reasons)}")
                else:
                    parts.append(f"{field}: {reasons}")
            if parts:
                return "; ".join(parts)
        if "error" in j:
            return str(j["error"])
    return response.text


class GitLabProvider(ScmProvider):
    """GitLab (gitlab.com SaaS and self-managed base_urls)."""

    name = "gitlab"

    def default_base_url(self) -> str:
        return "https://gitlab.com/api/v4"

    # -- parsing ---------------------------------------------------------

    def parse_repo_ref(self, remote_url: str) -> RepoRef:
        url = remote_url.strip()
        if "://" in url:
            url = url.split("://", 1)[1]
        match = _REMOTE_RE.match(url)
        if not match:
            raise ValueError(
                __(
                    "Could not parse {provider} repository from remote URL: {remote_url}",
                    provider="GitLab",
                    remote_url=remote_url,
                )
            )
        path = match.group("path")
        if "/" not in path:
            raise ValueError(
                __(
                    "Could not parse {provider} repository from remote URL: {remote_url}",
                    provider="GitLab",
                    remote_url=remote_url,
                )
            )
        workspace, name = path.rsplit("/", 1)
        return RepoRef(
            raw=remote_url,
            workspace=workspace,
            name=name,
            provider=self.name,
        )

    # -- HTTP plumbing ---------------------------------------------------

    def _headers(self) -> dict:
        return {"PRIVATE-TOKEN": self.token}

    def _project_url(self, repo: RepoRef, *parts) -> str:
        """.../projects/{urlencoded namespace}[/part/...]"""
        project = quote(f"{repo.workspace}/{repo.name}", safe="")
        url = f"{self.base_url}/projects/{project}"
        if parts:
            url += "/" + "/".join(str(part) for part in parts)
        return url

    def _network_error_message(self, exc: Exception, *, create: bool = False) -> str:
        """Map a transport failure to a localized message."""
        if isinstance(exc, requests.exceptions.ConnectionError):
            if create:
                return __("No internet connection. Cannot create the pull request.")
            return __("No internet connection.")
        if isinstance(exc, requests.exceptions.Timeout):
            return __(
                "{provider} API timeout. Check your connection and try again.",
                provider=DISPLAY_NAME,
            )
        if create:
            return __(
                "Failed to connect to {provider}: {error}",
                provider=DISPLAY_NAME,
                error=str(exc),
            )
        return str(exc)

    def _request(self, verb, url, expected, timeout, *, create=False, **kwargs):
        """Run one REST call; convert failures into ScmProviderError."""
        headers = self._headers()
        headers.update(kwargs.pop("headers", {}))
        try:
            response = getattr(requests, verb)(
                url, headers=headers, timeout=timeout, **kwargs
            )
        except requests.exceptions.RequestException as exc:
            raise ScmProviderError(
                self.name, 0, self._network_error_message(exc, create=create)
            ) from exc
        except Exception as exc:
            raise ScmProviderError(
                self.name, 0, self._network_error_message(exc, create=create)
            ) from exc
        if response.status_code not in expected:
            raise ScmProviderError(
                self.name, response.status_code, _extract_error_message(response)
            )
        return response

    def _to_result(self, j: dict, source: str = "", target: str = "") -> PullRequestResult:
        """Map a GitLab MR object to the normalized result (number = iid)."""
        return PullRequestResult(
            id=j.get("iid"),
            url=j.get("web_url", ""),
            number=j.get("iid"),
            state=j.get("state", "opened"),
            source_branch=j.get("source_branch", source),
            target_branch=j.get("target_branch", target),
            provider=self.name,
            created_at=j.get("created_at") or "",
            merged_at=j.get("merged_at") or "",
            closed_at=j.get("closed_at") or "",
            title=j.get("title") or "",
            description=j.get("description") or "",
        )

    # -- merge requests --------------------------------------------------

    def create_pull_request(
        self, repo: RepoRef, req: PullRequestRequest, timeout: int = 30
    ) -> PullRequestResult:
        title = f"Draft: {req.title}" if req.draft else req.title
        payload = {
            "title": title,
            "description": req.description,
            "source_branch": req.source_branch,
            "target_branch": req.target_branch,
        }
        response = self._request(
            "post",
            self._project_url(repo, "merge_requests"),
            {201},
            timeout,
            create=True,
            json=payload,
        )
        return self._to_result(
            response.json(), source=req.source_branch, target=req.target_branch
        )

    def check_existing_pull_request(
        self, repo: RepoRef, source_branch: str, timeout: int = 15
    ):
        params = {"state": "opened", "source_branch": source_branch}
        response = self._request(
            "get",
            self._project_url(repo, "merge_requests"),
            {200},
            timeout,
            params=params,
        )
        mrs = response.json()
        if not mrs:
            return None
        return self._to_result(mrs[0], source=source_branch)

    def update_pull_request(
        self,
        repo: RepoRef,
        pr_id: str | int,
        title=None,
        description=None,
        timeout: int = 15,
    ) -> PullRequestResult:
        payload = {}
        if title:
            payload["title"] = title
        if description:
            payload["description"] = description
        response = self._request(
            "put",
            self._project_url(repo, "merge_requests", pr_id),
            {200},
            timeout,
            json=payload,
        )
        return self._to_result(response.json())

    def merge_pull_request(
        self, repo: RepoRef, pr_id: str | int, strategy: str = "merge", timeout: int = 15
    ) -> None:
        # GitLab v4's merge endpoint takes no merge_method: the merge itself is
        # resolved server-side. strategy is accepted for interface parity.
        self._request(
            "put",
            self._project_url(repo, "merge_requests", pr_id, "merge"),
            {200},
            timeout,
        )

    def get_pull_request_diff(self, repo: RepoRef, pr_id: str | int) -> str:
        """Rebuild a unified diff from the MR changes.

        GitLab's `diff` field holds the hunk body ALONE — unlike GitHub and
        Bitbucket, which serve a complete unified patch. The file identity lives
        in old_path/new_path, so the `diff --git`, `---` and `+++` headers are
        synthesized here. Without them the review engine sees orphan hunks: it
        cannot tell which file a change belongs to, the chunker (which splits on
        `^diff --git a/`) degenerates into one giant chunk, and smart-excludes
        has no path to match on.
        """
        response = self._request(
            "get",
            self._project_url(repo, "merge_requests", pr_id, "changes"),
            {200},
            15,
        )
        j = response.json()
        if j.get("overflow"):
            # GitLab truncates the payload past a size limit and flags it here.
            # Reviewing the fragment silently would publish a review of half a
            # merge request, so the caller gets a hard failure instead.
            raise ScmProviderError(
                self.name,
                0,
                __(
                    "GitLab truncated the diff of merge request !{pr_id} "
                    "(it exceeds the API size limit). Review it locally instead.",
                    pr_id=pr_id,
                ),
            )
        parts = []
        for item in j.get("changes", []):
            body = item.get("diff", "")
            if not body:
                continue
            old_path = item.get("old_path", "")
            new_path = item.get("new_path", "")
            # Git's convention for added/removed files: /dev/null on the side
            # that does not exist. A rename keeps both real paths.
            old_side = "/dev/null" if item.get("new_file") else f"a/{old_path}"
            new_side = "/dev/null" if item.get("deleted_file") else f"b/{new_path}"
            parts.append(
                f"diff --git a/{old_path} b/{new_path}\n"
                f"--- {old_side}\n"
                f"+++ {new_side}\n"
                f"{body}"
            )
        return "\n".join(parts)

    def get_pull_request(self, repo: RepoRef, pr_id: str | int) -> PullRequestResult:
        response = self._request(
            "get",
            self._project_url(repo, "merge_requests", pr_id),
            {200},
            15,
        )
        return self._to_result(response.json())

    def list_pull_requests(
        self, repo: RepoRef, state: str = "all", since=None, until=None
    ) -> list[PullRequestResult]:
        # GitLab distinguishes opened/merged/closed itself, so "all" is the
        # absence of the filter — its own default already returns every state
        # the token can see, and asking for a value it may not accept would be
        # a way to get a 400 instead of an answer.
        asked = {"open": "opened", "closed": "closed", "merged": "merged"}
        params = {"order_by": "updated_at", "sort": "desc", "per_page": 100}
        if state in asked:
            params["state"] = asked[state]

        results = []
        url = self._project_url(repo, "merge_requests")
        while url:
            response = self._request("get", url, {200}, 15, params=params or None)
            page = response.json()
            for mr in page:
                if not self._matches_state(mr, state):
                    continue
                if not within_window(self._state_date(mr, state), since, until):
                    continue
                results.append(self._to_result(mr))
            # Newest updated first, and an MR is updated at or after it is
            # merged: a page whose entries all predate the window closes it.
            if since and self._page_left_the_window(page, since):
                break
            # X-Next-Page carries the page number, empty on the last one. A
            # header that is not a number is no next page, and asking the API
            # for page "anything" is how a walk turns into a loop.
            next_page = response.headers.get("X-Next-Page") or ""
            next_page = next_page.strip() if isinstance(next_page, str) else ""
            url = url if next_page.isdigit() else None
            params = {"page": next_page} if next_page.isdigit() else None
        return results

    @staticmethod
    def _matches_state(mr: dict, state: str) -> bool:
        """Whether an MR is in the canonical state the caller asked for."""
        asked = {"open": "opened", "closed": "closed", "merged": "merged"}
        if state not in asked:
            return True
        return str(mr.get("state", "")) == asked[state]

    @staticmethod
    def _state_date(mr: dict, state: str) -> str:
        """The date the state implies: merged_at, closed_at, or created_at."""
        if state == "merged":
            return mr.get("merged_at") or ""
        if state == "closed":
            return mr.get("closed_at") or ""
        return mr.get("created_at") or ""

    @staticmethod
    def _page_left_the_window(page: list, since: str) -> bool:
        """Whether every MR on this page was last updated before ``since``."""
        stamps = [str(mr.get("updated_at") or "")[:10] for mr in page]
        return bool(page) and all(stamp and stamp < str(since)[:10] for stamp in stamps)

    def add_comment(self, repo: RepoRef, pr_id: str | int, body: str) -> None:
        self._request(
            "post",
            self._project_url(repo, "merge_requests", pr_id, "notes"),
            {201},
            15,
            json={"body": body},
        )

    # -- issues ----------------------------------------------------------

    def create_issue(
        self, repo: RepoRef, req: IssueRequest, timeout: int = 15
    ) -> IssueResult:
        response = self._request(
            "post",
            self._project_url(repo, "issues"),
            {201},
            timeout,
            json={"title": req.title, "description": req.description},
        )
        j = response.json()
        return IssueResult(
            id=j.get("iid"),
            url=j.get("web_url", ""),
            number=j.get("iid"),
            provider=self.name,
        )

    def get_issue(
        self, repo: RepoRef, number: int, timeout: int = 5
    ) -> IssueInfo:
        """GET /projects/:id/issues/:issue_iid — the closed-issue read-back.

        GitLab issues are separate resources from merge requests, so
        is_pull_request is always False. State 'opened' is normalized to
        'open' with is_open=True.
        """
        response = self._request(
            "get", self._project_url(repo, "issues", number), {200}, timeout
        )
        j = response.json()
        raw_state = str(j.get("state") or "").strip().lower()
        is_open = raw_state == "opened"
        return IssueInfo(
            number=int(j.get("iid") or number),
            title=str(j.get("title") or ""),
            url=str(j.get("web_url") or ""),
            state="open" if is_open else raw_state,
            is_pull_request=False,
            is_open=is_open,
        )

    def get_default_branch(self, repo: RepoRef, timeout: int = 5) -> str:
        """GET /projects/:id → default_branch ("" when absent)."""
        response = self._request("get", self._project_url(repo), {200}, timeout)
        return str(response.json().get("default_branch") or "")

    def closing_line(self, number: int) -> str:
        """GitLab closing keyword syntax: ``Closes #N``."""
        return f"Closes #{number}"

    def closing_line_for_url(self, url: str) -> str:
        """GitLab cross-project closing keyword syntax: ``Closes <url>``."""
        return f"Closes {url}"

    def list_transferable_repos(
        self, repo: RepoRef, limit: int = 100, timeout: int = 15
    ) -> list[TransferTargetRepo]:
        """List non-archived accessible GitLab projects, same namespace first."""
        response = self._request(
            "get",
            f"{self.base_url}/projects",
            {200},
            timeout,
            params={
                "membership": "true",
                "archived": "false",
                "order_by": "last_activity_at",
                "per_page": min(max(int(limit), 1), 100),
                "min_access_level": 20,
            },
        )
        source_full = repo.display.casefold()
        source_owner = repo.workspace.casefold()
        candidates: list[TransferTargetRepo] = []
        for item in response.json() or []:
            if not isinstance(item, dict) or item.get("archived"):
                continue
            project_id = item.get("id")
            full_name = str(item.get("path_with_namespace") or "").strip()
            namespace = item.get("namespace") or {}
            owner = str(namespace.get("full_path") or "").strip()
            name = str(item.get("path") or item.get("name") or "").strip()
            if project_id is None or not full_name or not name:
                continue
            if not owner and "/" in full_name:
                owner, _, name = full_name.rpartition("/")
            if full_name.casefold() == source_full:
                continue
            visibility = str(item.get("visibility") or "").strip().lower()
            candidates.append(
                TransferTargetRepo(
                    id=str(project_id),
                    full_name=full_name,
                    owner=owner,
                    name=name,
                    provider=self.name,
                    same_owner=owner.casefold() == source_owner,
                    private=visibility != "public",
                )
            )
        candidates.sort(key=lambda r: (not r.same_owner, r.full_name.casefold()))
        return candidates[:limit]

    def transfer_issue(
        self,
        source_repo: RepoRef,
        number: int,
        target_repo: TransferTargetRepo,
        timeout: int = 15,
    ) -> IssueResult:
        """Move an issue to another GitLab project via POST /projects/:id/issues/:iid/move."""
        response = self._request(
            "post",
            self._project_url(source_repo, "issues", number, "move"),
            {200, 201},
            timeout,
            json={"to_project_id": int(target_repo.id)},
        )
        j = response.json()
        moved_number = int(j.get("iid") or 0)
        moved_url = str(j.get("web_url") or "")
        if moved_number <= 0 or not moved_url:
            raise ScmProviderError(
                self.name,
                502,
                __("GitLab issue move did not return the destination issue."),
            )
        return IssueResult(
            id=moved_number,
            url=moved_url,
            number=moved_number,
            provider=self.name,
        )

    # -- releases --------------------------------------------------------

    def create_release(
        self,
        repo: RepoRef,
        tag: str,
        title: str,
        body: str,
        draft: bool = False,
        timeout: int = 30,
    ) -> str:
        """Create a GitLab release and return its URL.

        GitLab has no native draft concept (the CLI warns and publishes
        directly) and the tag must already exist on the forge — a missing tag
        answers 404, which surfaces as ScmProviderError. ``draft`` is accepted
        for interface parity only.
        """
        response = self._request(
            "post",
            self._project_url(repo, "releases"),
            {201},
            timeout,
            json={"tag_name": tag, "name": title, "description": body},
        )
        links = (response.json() or {}).get("_links") or {}
        if links.get("self"):
            return links["self"]
        # Fallback: derive the HTML page from the API base URL
        # (https://gitlab.com/api/v4 -> https://gitlab.com).
        host = (
            self.base_url.rsplit("/api", 1)[0]
            if "/api" in self.base_url
            else self.base_url
        )
        return f"{host}/{repo.workspace}/{repo.name}/-/releases/{quote(tag, safe='')}"

    # -- connection ------------------------------------------------------

    def test_connection(self, timeout: int = 10) -> bool:
        response = self._request(
            "get", f"{self.base_url}/user", {200}, timeout
        )
        return response.status_code == 200
