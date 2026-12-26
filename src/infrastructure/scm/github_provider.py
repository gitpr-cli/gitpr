"""GitHubProvider — GitHub REST implementation of the ScmProvider contract.

Extracted from the legacy src/github_api.py helpers (which now act as a thin
deprecated shim over this class). Behavioral notes:
  - Auth header stays "Authorization: token {token}" (deliberate deviation from
    the spec's "Bearer" — GitHub accepts both and the migrated tests pin the
    original header).
  - Payloads, URLs, expected status codes and timeouts mirror the legacy code
    byte-for-byte (create 30s, everything else 15s, test_connection 10s).
  - Errors RAISE ScmProviderError instead of the old (ok, data, status)
    tuples: http_status carries the HTTP code, 0 means no HTTP response.
"""

import re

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


def _extract_error_message(response):
    """Best-effort extraction of GitHub's error payload (message + errors[])."""
    try:
        j = response.json()
        details = j.get("message", "")
        for err in j.get("errors", []):
            field = err.get("field", "")
            msg = err.get("message", "")
            if field:
                details += f" [{field}: {msg}]"
            elif msg:
                details += f" {msg}"
        return details.strip() or response.text
    except Exception:
        return response.text


# GitHub logins: 1-39 chars, alphanumeric plus hyphens, no leading/trailing
# hyphen. Bot addresses (dependabot[bot]@...) never match this charset.
_USERNAME_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$")


def _handle_from_noreply(email):
    """Login from a GitHub noreply address, or None when not one.

    GitHub private emails come as ``{id}+{login}@users.noreply.github.com``;
    older accounts may emit the bare ``{login}@users.noreply.github.com``
    form. Anything else (or an invalid login charset) yields None.
    """
    email = (email or "").strip()
    parts = email.rsplit("@", 1)
    if len(parts) != 2 or parts[1].lower() != "users.noreply.github.com":
        return None
    local = parts[0]
    if "+" in local:
        local = local.rsplit("+", 1)[1]
    return local if _USERNAME_RE.match(local) else None


# Matches any git remote URL: optional user@, host (with optional port), then
# ":" (ssh) or "/" (https) and the repository path. The host is permissive so
# GitHub Enterprise Server domains (e.g. github.acme.com) parse alongside
# github.com, while parse_repo_ref still enforces a two-segment owner/repo.
_REMOTE_RE = re.compile(
    r"^(?:[^/@]+@)?(?P<host>[^/:]+(?::\d+)?)[:/](?P<path>.+?)(?:\.git)?/?$"
)

# GitHub issue web URL: https://github.com/owner/repo/issues/123
_ISSUE_URL_RE = re.compile(
    r"^https?://(?:www\.)?github\.com/"
    r"(?P<owner>[^/]+)/(?P<name>[^/]+)/issues/(?P<number>\d+)/?$"
)


def parse_issue_url(url: str) -> tuple[RepoRef, int] | None:
    """RepoRef + number for a GitHub issue web URL, or None when not one.

    Query strings and fragments (e.g. ``#issuecomment-1``) are ignored, and
    the host must be ``github.com`` — the same restriction ``parse_repo_ref``
    places on GitHub remotes.
    """
    raw = (url or "").strip()
    if not raw:
        return None
    for separator in ("#", "?"):
        if separator in raw:
            raw = raw.split(separator, 1)[0]
    match = _ISSUE_URL_RE.match(raw)
    if not match:
        return None
    number = int(match.group("number"))
    if number <= 0:
        return None
    repo = RepoRef(
        raw=url.strip(),
        workspace=match.group("owner"),
        name=match.group("name"),
        provider="github",
    )
    return repo, number


class GitHubProvider(ScmProvider):
    """GitHub (github.com SaaS and GitHub Enterprise base_urls)."""

    name = "github"

    def default_base_url(self) -> str:
        return "https://api.github.com"

    # -- parsing ---------------------------------------------------------

    def parse_repo_ref(self, remote_url: str) -> RepoRef:
        url = (remote_url or "").strip()
        if "://" in url:
            url = url.split("://", 1)[1]
        match = _REMOTE_RE.match(url)
        if not match:
            raise ValueError(
                __(
                    "Could not parse {provider} repository from remote URL: {remote_url}",
                    provider="GitHub",
                    remote_url=remote_url,
                )
            )
        path = match.group("path").strip("/")
        parts = [p for p in path.split("/") if p]
        if len(parts) != 2:
            raise ValueError(
                __(
                    "Could not parse {provider} repository from remote URL: {remote_url}",
                    provider="GitHub",
                    remote_url=remote_url,
                )
            )
        workspace, name = parts
        return RepoRef(
            raw=remote_url,
            workspace=workspace,
            name=name,
            provider=self.name,
        )

    # -- HTTP plumbing ---------------------------------------------------

    def _headers(self) -> dict:
        return {
            "Authorization": f"token {self.token}",
            "Accept": "application/vnd.github.v3+json",
        }

    def _repo_url(self, repo: RepoRef, *parts) -> str:
        """.../repos/{workspace}/{name}[/part/...]"""
        url = f"{self.base_url}/repos/{repo.workspace}/{repo.name}"
        if parts:
            url += "/" + "/".join(str(part) for part in parts)
        return url

    def _network_error_message(self, exc: Exception, *, create: bool = False) -> str:
        """Map a transport failure to the message the legacy layer surfaced."""
        if isinstance(exc, requests.exceptions.ConnectionError):
            if create:
                return __("No internet connection. Cannot create the pull request.")
            return __("No internet connection.")
        if isinstance(exc, requests.exceptions.Timeout):
            return __("GitHub API timeout. Check your connection and try again.")
        if create:
            return __("Failed to connect to GitHub: {error}", error=str(exc))
        return str(exc)

    def _request(self, verb, url, expected, timeout, *, create=False, **kwargs):
        """Run one REST call; convert failures into ScmProviderError.

        expected is the set of status codes treated as success. Anything else
        (or any transport error) raises.
        """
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

    # -- pull requests ---------------------------------------------------

    def create_pull_request(
        self, repo: RepoRef, req: PullRequestRequest, timeout: int = 30
    ) -> PullRequestResult:
        payload = {
            "title": req.title,
            "body": req.description,
            "head": req.source_branch,
            "base": req.target_branch,
        }
        if req.draft:
            payload["draft"] = True
        response = self._request(
            "post",
            self._repo_url(repo, "pulls"),
            {201},
            timeout,
            create=True,
            json=payload,
        )
        j = response.json()
        return PullRequestResult(
            id=j.get("number"),
            url=j.get("html_url", ""),
            number=j.get("number"),
            state=j.get("state", "open"),
            source_branch=req.source_branch,
            target_branch=req.target_branch,
            provider=self.name,
        )

    def check_existing_pull_request(
        self, repo: RepoRef, source_branch: str, timeout: int = 15
    ):
        params = {
            "head": f"{repo.workspace}:{source_branch}",
            "state": "open",
        }
        response = self._request(
            "get",
            self._repo_url(repo, "pulls"),
            {200},
            timeout,
            params=params,
        )
        prs = response.json()
        if not prs:
            return None
        pr = prs[0]
        return PullRequestResult(
            id=pr.get("number"),
            url=pr.get("html_url", ""),
            number=pr.get("number"),
            state=pr.get("state", "open"),
            source_branch=pr.get("head", {}).get("ref", source_branch),
            target_branch=pr.get("base", {}).get("ref", ""),
            provider=self.name,
        )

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
            payload["body"] = description
        response = self._request(
            "patch",
            self._repo_url(repo, "pulls", pr_id),
            {200},
            timeout,
            json=payload,
        )
        j = response.json()
        return PullRequestResult(
            id=j.get("number"),
            url=j.get("html_url", ""),
            number=j.get("number"),
            state=j.get("state", "open"),
            source_branch="",
            target_branch="",
            provider=self.name,
        )

    def request_pull_request_reviewers(
        self,
        repo: RepoRef,
        pr_id: str | int,
        reviewers: list[str],
        timeout: int = 15,
    ) -> list[str]:
        """Request reviewers on an existing pull request (GitHub API).

        GitHub attaches reviewers after creation via
        POST /repos/{o}/{r}/pulls/{n}/requested_reviewers — there is no
        reviewer field on the create payload. Existing-but-ineligible users
        (the PR author, a non-collaborator) answer 422 and reject the WHOLE
        batch, which raises ScmProviderError like any other API failure.

        The 201 body carries the reviewers actually attached, and that
        read-back is the only way to notice a login GitHub accepted but
        silently ignored — a nonexistent login returns 201 with an empty
        requested_reviewers list.
        """
        response = self._request(
            "post",
            self._repo_url(repo, "pulls", pr_id, "requested_reviewers"),
            {201},
            timeout,
            json={"reviewers": reviewers},
        )
        try:
            attached = response.json().get("requested_reviewers") or []
        except Exception:
            return []
        return [entry.get("login") for entry in attached if entry.get("login")]

    def get_commit_author_login(self, repo: RepoRef, sha: str, timeout: int = 10):
        """GitHub login of the account linked to a commit's author email.

        Returns None when the commit is unknown to the forge (never pushed, or
        a shallow clone), when the email is not linked to any account
        (``author`` comes back null or empty), or on a transport failure.
        Never raises — callers treat None as "could not resolve".
        """
        if not sha:
            return None
        try:
            response = self._request(
                "get", self._repo_url(repo, "commits", sha), {200}, timeout
            )
        except ScmProviderError:
            return None
        try:
            author = response.json().get("author") or {}
        except Exception:
            return None
        return author.get("login") or None

    def get_user_login(self, login: str, timeout: int = 10):
        """Canonical login for a user handle, or None when it does not exist.

        Values that cannot be a GitHub login (spaces, punctuation) return None
        without a request — that is what keeps a typed display name from being
        sent as if it were a handle. A 404 is "no such user"; any other failure
        raises ScmProviderError, so a transient error is never mistaken for a
        nonexistent account.
        """
        candidate = (login or "").strip()
        if not _USERNAME_RE.match(candidate):
            return None
        response = self._request(
            "get", f"{self.base_url}/users/{candidate}", {200, 404}, timeout
        )
        if response.status_code == 404:
            return None
        try:
            return response.json().get("login") or candidate
        except Exception:
            return candidate

    def merge_pull_request(
        self, repo: RepoRef, pr_id: str | int, strategy: str = "merge", timeout: int = 15
    ) -> None:
        payload = {} if strategy == "merge" else {"merge_method": strategy}
        self._request(
            "put",
            self._repo_url(repo, "pulls", pr_id, "merge"),
            {200},
            timeout,
            json=payload,
        )

    def get_pull_request_diff(self, repo: RepoRef, pr_id: str | int) -> str:
        response = self._request(
            "get",
            self._repo_url(repo, "pulls", pr_id),
            {200},
            15,
            headers={"Accept": "application/vnd.github.v3.diff"},
        )
        return response.text

    def get_pull_request(self, repo: RepoRef, pr_id: str | int) -> PullRequestResult:
        response = self._request(
            "get",
            self._repo_url(repo, "pulls", pr_id),
            {200},
            15,
        )
        j = response.json()
        return PullRequestResult(
            id=j.get("number"),
            url=j.get("html_url", ""),
            number=j.get("number"),
            state=j.get("state", "open"),
            source_branch=j.get("head", {}).get("ref", ""),
            target_branch=j.get("base", {}).get("ref", ""),
            provider=self.name,
            created_at=j.get("created_at") or "",
            merged_at=j.get("merged_at") or "",
            closed_at=j.get("closed_at") or "",
            title=j.get("title") or "",
            description=j.get("body") or "",
        )

    def list_pull_requests(
        self, repo: RepoRef, state: str = "all", since=None, until=None
    ) -> list[PullRequestResult]:
        # GitHub has no "merged" state: asking for closed and keeping the rows
        # that carry a merged_at is the only way the API answers the question.
        asked = {"open": "open", "closed": "closed", "merged": "closed", "all": "all"}
        api_state = asked.get(state, "all")
        params = {
            "state": api_state,
            "sort": "updated",
            "direction": "desc",
            "per_page": 100,
        }

        results = []
        url = self._repo_url(repo, "pulls")
        while url:
            response = self._request("get", url, {200}, 15, params=params or None)
            page = response.json()
            for pr in page:
                if not self._matches_state(pr, state):
                    continue
                if not within_window(self._state_date(pr, state), since, until):
                    continue
                results.append(
                    PullRequestResult(
                        id=pr.get("number"),
                        url=pr.get("html_url", ""),
                        number=pr.get("number"),
                        state=pr.get("state", "open"),
                        source_branch=pr.get("head", {}).get("ref", ""),
                        target_branch=pr.get("base", {}).get("ref", ""),
                        provider=self.name,
                        created_at=pr.get("created_at") or "",
                        merged_at=pr.get("merged_at") or "",
                        closed_at=pr.get("closed_at") or "",
                        title=pr.get("title") or "",
                        description=pr.get("body") or "",
                    )
                )
            # Sorted by updated desc, and a pull request is updated at or after
            # it is merged: everything past this page was last touched before
            # the window opened, so nothing below can be in it.
            if since and self._page_left_the_window(page, since):
                break
            # The next page arrives as a Link header, and it carries the query
            # string with it — sending our params again would be wrong twice.
            # A header that is not a URL is no next page (a client that does
            # not implement Link must end the walk, not loop on it).
            next_url = (getattr(response, "links", None) or {}).get("next", {}) or {}
            next_url = next_url.get("url") if isinstance(next_url, dict) else None
            url = next_url if isinstance(next_url, str) and next_url else None
            params = None
        return results

    @staticmethod
    def _matches_state(pr: dict, state: str) -> bool:
        """Whether a pull request is in the canonical state the caller asked for."""
        merged = bool(pr.get("merged_at"))
        if state == "merged":
            return merged
        if state == "closed":
            return not merged
        if state == "open":
            return str(pr.get("state", "")) == "open"
        return True

    @staticmethod
    def _state_date(pr: dict, state: str) -> str:
        """The date the state implies: merged_at, closed_at, or created_at."""
        if state == "merged":
            return pr.get("merged_at") or ""
        if state == "closed":
            return pr.get("closed_at") or ""
        return pr.get("created_at") or ""

    @staticmethod
    def _page_left_the_window(page: list, since: str) -> bool:
        """Whether every row on this page was last updated before ``since``."""
        stamps = [str(pr.get("updated_at") or "")[:10] for pr in page]
        return bool(page) and all(stamp and stamp < str(since)[:10] for stamp in stamps)

    def add_comment(self, repo: RepoRef, pr_id: str | int, body: str) -> None:
        self._request(
            "post",
            self._repo_url(repo, "issues", pr_id, "comments"),
            {201},
            15,
            json={"body": body},
        )

    # -- issues ----------------------------------------------------------

    def create_issue(
        self, repo: RepoRef, req: IssueRequest, timeout: int = 15
    ) -> IssueResult:
        payload: dict = {"title": req.title, "body": req.description}
        if req.labels:
            payload["labels"] = list(req.labels)
        response = self._request(
            "post",
            self._repo_url(repo, "issues"),
            {201},
            timeout,
            json=payload,
        )
        j = response.json()
        return IssueResult(
            id=j.get("number"),
            url=j.get("html_url", ""),
            number=j.get("number"),
            provider=self.name,
        )

    def get_issue(
        self, repo: RepoRef, number: int, timeout: int = 5
    ) -> IssueInfo:
        """GET /repos/{owner}/{repo}/issues/{n} — the closed-issue read-back.

        The issue endpoint answers pull request numbers too, so the payload's
        ``pull_request`` object is what tells them apart (SPEC risk list).
        The default timeout is short on purpose: the answer only decides
        whether one question is asked before the PR flow, and a slow forge
        must not hold up the run.
        """
        response = self._request(
            "get", self._repo_url(repo, "issues", number), {200}, timeout
        )
        j = response.json()
        return IssueInfo(
            number=int(j.get("number") or number),
            title=str(j.get("title") or ""),
            url=str(j.get("html_url") or ""),
            state=str(j.get("state") or ""),
            is_pull_request=j.get("pull_request") is not None,
        )

    def get_default_branch(self, repo: RepoRef, timeout: int = 5) -> str:
        """GET /repos/{owner}/{repo} → default_branch ("" when absent)."""
        response = self._request("get", self._repo_url(repo), {200}, timeout)
        return str(response.json().get("default_branch") or "")

    def closing_line(self, number: int) -> str:
        """GitHub closing keyword syntax: ``close #N``."""
        return f"close #{number}"

    def closing_line_for_url(self, url: str) -> str:
        """GitHub cross-repository closing keyword syntax: ``close <url>``."""
        return f"close {url}"

    def _graphql_url(self) -> str:
        base = self.base_url.rstrip("/")
        if base.endswith("/api/v3"):
            return f"{base[:-3]}/graphql"
        return f"{base}/graphql"

    def _graphql(self, query: str, variables: dict | None = None, timeout: int = 15) -> dict:
        """Run one GraphQL request against GitHub and surface errors via ScmProviderError."""
        payload: dict = {"query": query}
        if variables:
            payload["variables"] = variables
        response = self._request("post", self._graphql_url(), {200}, timeout, json=payload)
        body = response.json()
        errors = body.get("errors")
        if errors:
            message = "; ".join(
                str(err.get("message") or err) for err in errors if isinstance(err, dict)
            ) or str(errors)
            raise ScmProviderError(self.name, 422, message)
        return body.get("data") or {}

    def list_transferable_repos(
        self, repo: RepoRef, limit: int = 100, timeout: int = 15
    ) -> list[TransferTargetRepo]:
        """List non-archived repos under the same owner (GitHub transferIssue rule)."""
        response = self._request(
            "get",
            f"{self.base_url}/user/repos",
            {200},
            timeout,
            params={
                "per_page": min(max(int(limit), 1), 100),
                "sort": "updated",
                "affiliation": "owner,collaborator,organization_member",
            },
        )
        source_full = repo.display.casefold()
        source_owner = repo.workspace.casefold()
        candidates: list[TransferTargetRepo] = []
        for item in response.json() or []:
            if not isinstance(item, dict) or item.get("archived"):
                continue
            full_name = str(item.get("full_name") or "").strip()
            owner = str((item.get("owner") or {}).get("login") or "").strip()
            name = str(item.get("name") or "").strip()
            node_id = str(item.get("node_id") or "").strip()
            if not full_name or not owner or not name or not node_id:
                continue
            if full_name.casefold() == source_full:
                continue
            # GitHub's transferIssue mutation only allows moving within the same owner/org.
            if owner.casefold() != source_owner:
                continue
            perms = item.get("permissions")
            if isinstance(perms, dict) and not (
                perms.get("push") or perms.get("admin") or perms.get("triage")
            ):
                continue
            candidates.append(
                TransferTargetRepo(
                    id=node_id,
                    full_name=full_name,
                    owner=owner,
                    name=name,
                    provider=self.name,
                    same_owner=True,
                    private=bool(item.get("private", False)),
                )
            )
        candidates.sort(key=lambda r: r.full_name.casefold())
        return candidates[:limit]

    def _resolve_issue_node_id(
        self, repo: RepoRef, number: int, timeout: int = 15
    ) -> str:
        """Resolve the GitHub GraphQL node ID for issue *number*."""
        lookup = self._graphql(
            """
            query($owner: String!, $name: String!, $number: Int!) {
              repository(owner: $owner, name: $name) {
                issue(number: $number) {
                  id
                }
              }
            }
            """,
            {
                "owner": repo.workspace,
                "name": repo.name,
                "number": int(number),
            },
            timeout=timeout,
        )
        issue_node = (lookup.get("repository") or {}).get("issue") or {}
        issue_id = issue_node.get("id")
        if not issue_id:
            raise ScmProviderError(
                self.name,
                404,
                __(
                    "Could not resolve GraphQL node ID for issue #{number}.",
                    number=number,
                ),
            )
        return str(issue_id)

    def add_sub_issue(
        self,
        repo: RepoRef,
        parent_number: int,
        child_number: int,
        timeout: int = 15,
        parent_repo: RepoRef | None = None,
    ) -> None:
        """Link *child_number* as a native sub-issue of *parent_number* via GraphQL.

        *parent_repo* (default *repo*) lets the parent live in another
        repository on the same GitHub host.
        """
        parent_id = self._resolve_issue_node_id(
            parent_repo or repo, parent_number, timeout=timeout
        )
        child_id = self._resolve_issue_node_id(repo, child_number, timeout=timeout)
        self._graphql(
            """
            mutation($issueId: ID!, $subIssueId: ID!) {
              addSubIssue(input: { issueId: $issueId, subIssueId: $subIssueId }) {
                subIssue {
                  number
                }
              }
            }
            """,
            {"issueId": parent_id, "subIssueId": child_id},
            timeout=timeout,
        )

    def remove_issue_from_projects(
        self,
        repo: RepoRef,
        number: int,
        timeout: int = 15,
    ) -> int:
        """Remove *number* from all attached GitHub Projects v2 items."""
        nodes: list[dict] = []
        cursor: str | None = None
        while True:
            lookup = self._graphql(
                """
                query($owner: String!, $name: String!, $number: Int!, $after: String) {
                  repository(owner: $owner, name: $name) {
                    issue(number: $number) {
                      projectItems(first: 100, after: $after) {
                        nodes {
                          id
                          project {
                            id
                          }
                        }
                        pageInfo {
                          hasNextPage
                          endCursor
                        }
                      }
                    }
                  }
                }
                """,
                {
                    "owner": repo.workspace,
                    "name": repo.name,
                    "number": int(number),
                    "after": cursor,
                },
                timeout=timeout,
            )
            issue_node = (lookup.get("repository") or {}).get("issue") or {}
            project_items = issue_node.get("projectItems") or {}
            nodes.extend(
                item for item in (project_items.get("nodes") or []) if isinstance(item, dict)
            )
            page_info = project_items.get("pageInfo") or {}
            if not page_info.get("hasNextPage") or not page_info.get("endCursor"):
                break
            cursor = page_info.get("endCursor")
        removed = 0
        for item in nodes:
            if not isinstance(item, dict):
                continue
            item_id = item.get("id")
            project_id = (item.get("project") or {}).get("id")
            if not item_id or not project_id:
                continue
            self._graphql(
                """
                mutation($projectId: ID!, $itemId: ID!) {
                  deleteProjectV2Item(input: { projectId: $projectId, itemId: $itemId }) {
                    deletedItemId
                  }
                }
                """,
                {"projectId": project_id, "itemId": item_id},
                timeout=timeout,
            )
            removed += 1
        return removed

    def list_open_issues(
        self,
        repo: RepoRef,
        limit: int = 50,
        timeout: int = 15,
    ) -> list[IssueInfo]:
        """List open issues (excluding pull requests) in *repo*."""
        response = self._request(
            "get",
            self._repo_url(repo, "issues"),
            {200},
            timeout,
            params={
                "state": "open",
                "per_page": min(max(int(limit), 1), 100),
            },
        )
        issues: list[IssueInfo] = []
        for item in response.json() or []:
            if not isinstance(item, dict) or item.get("pull_request") is not None:
                continue
            issues.append(
                IssueInfo(
                    number=int(item.get("number") or 0),
                    title=str(item.get("title") or ""),
                    url=str(item.get("html_url") or ""),
                    state=str(item.get("state") or "open"),
                    is_pull_request=False,
                    is_open=True,
                )
            )
        return issues

    def transfer_issue(
        self,
        source_repo: RepoRef,
        number: int,
        target_repo: TransferTargetRepo,
        timeout: int = 15,
    ) -> IssueResult:
        """Transfer an issue to another repository using GitHub GraphQL transferIssue."""
        issue_id = self._resolve_issue_node_id(source_repo, number, timeout=timeout)

        data = self._graphql(
            """
            mutation($input: TransferIssueInput!) {
              transferIssue(input: $input) {
                issue {
                  id
                  number
                  url
                }
              }
            }
            """,
            {
                "input": {
                    "issueId": issue_id,
                    "repositoryId": target_repo.id,
                    "createLabelsIfMissing": True,
                }
            },
            timeout=timeout,
        )
        moved = ((data.get("transferIssue") or {}).get("issue") or {})
        moved_number = int(moved.get("number") or 0)
        moved_url = str(moved.get("url") or "")
        if moved_number <= 0 or not moved_url:
            raise ScmProviderError(
                self.name,
                502,
                __("GitHub transferIssue did not return the destination issue."),
            )
        return IssueResult(
            id=moved_number,
            url=moved_url,
            number=moved_number,
            provider=self.name,
        )

    # -- releases ---------------------------------------------------------

    def create_release(
        self,
        repo: RepoRef,
        tag: str,
        title: str,
        body: str,
        draft: bool = False,
        timeout: int = 30,
    ) -> str:
        """Create a GitHub release and return its html_url.

        When the tag does not exist yet, the GitHub API creates it pointing to
        the repository's default branch (never to the local HEAD) — documented
        behavior of ``gitpr release --publish``.
        """
        response = self._request(
            "post",
            self._repo_url(repo, "releases"),
            {201},
            timeout,
            json={
                "tag_name": tag,
                "name": title,
                "body": body,
                "draft": bool(draft),
            },
        )
        return response.json().get("html_url", "")

    # -- email -> handle mapping ------------------------------------------

    def email_to_handle(self, email: str, timeout: int = 15):
        """Best-effort GitHub handle for an email; None when unresolvable.

        Never raises. Primary path: GitHub noreply addresses
        (``{id}+{login}@users.noreply.github.com`` or bare ``{login}@users.
        noreply.github.com``) parse without any request. Fallback: the user
        search API (``q={email} in:email``). Bots like
        ``dependabot[bot]@users.noreply.github.com`` fail the login charset
        check and return None.
        """
        handle = _handle_from_noreply(email)
        if handle:
            return handle
        try:
            response = self._request(
                "get",
                f"{self.base_url}/search/users",
                {200},
                timeout,
                params={"q": f"{(email or '').strip()} in:email"},
            )
        except ScmProviderError:
            return None
        items = response.json().get("items") or []
        login = items[0].get("login") if items else None
        return login or None

    # -- connection ------------------------------------------------------

    def test_connection(self, timeout: int = 10) -> bool:
        response = self._request(
            "get", f"{self.base_url}/user", {200}, timeout
        )
        return response.status_code == 200
