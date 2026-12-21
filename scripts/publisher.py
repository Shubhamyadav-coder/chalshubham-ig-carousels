#!/usr/bin/env python3
"""
Daily 6:00 PM IST Instagram Graph API Carousel Publisher for @chalshubham.

Hard safety guarantees:
  - Strictly publishes AT MOST 1 carousel per run.
  - NEVER publishes a 'draft' carousel (only status == 'approved').
  - If no 'approved' carousel exists, skips cleanly and reports so the user is notified.
  - Creates Meta child & parent containers right at publish time (never pre-created).
  - Retries transient Meta image-fetch errors (2207003, 2207052, 2207032, 2207053, 5xx, code 1/2)
    with exponential backoff before failing.
  - Reconciles uncertain media_publish errors against recent live posts to prevent duplicates.
  - Logs published topic, hook, caption hash, and slide hashes to published_log.json.
  - Uses Authorization: Bearer $INSTAGRAM_ACCESS_TOKEN header only (never in URLs or logs).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import queue_manager as qm  # noqa: E402

DEFAULT_CONFIG_PATH = REPO_ROOT / "config.json"
DEFAULT_QUEUE_PATH = REPO_ROOT / "queue.json"
DEFAULT_LOG_PATH = REPO_ROOT / "published_log.json"
TOKEN_ENV_VAR = "INSTAGRAM_ACCESS_TOKEN"

EXIT_OK = 0
EXIT_ERROR = 1
EXIT_AUTH_ERROR = 2

TRANSIENT_FETCH_SUBCODES = {2207003, 2207052, 2207032, 2207053, 2207008}


class InstagramAPIError(Exception):
    def __init__(
        self,
        message: str,
        *,
        http_status: int | None = None,
        code: int | None = None,
        subcode: int | None = None,
        is_transient: bool = False,
        raw: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.http_status = http_status
        self.code = code
        self.subcode = subcode
        self.is_transient = is_transient
        self.raw = raw or {}

    @property
    def is_auth_error(self) -> bool:
        return self.code == 190 or self.http_status == 401

    @property
    def is_retryable_fetch_error(self) -> bool:
        if self.is_auth_error:
            return False
        if self.is_transient:
            return True
        if self.http_status is None or self.http_status >= 500 or self.http_status == 429:
            return True
        if self.code in {1, 2}:
            return True
        if self.subcode in TRANSIENT_FETCH_SUBCODES:
            return True
        return False

    @property
    def is_uncertain_publish_error(self) -> bool:
        if self.is_auth_error:
            return False
        if self.http_status is None or self.http_status >= 500:
            return True
        if self.code in {1, 2}:
            return True
        if self.code == 24 and self.subcode == 2207006:
            return True
        return False


def parse_iso_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    cleaned = value.strip()
    if cleaned.endswith("Z"):
        cleaned = cleaned[:-1] + "+00:00"
    if re.search(r"[+-]\d{4}$", cleaned):
        cleaned = cleaned[:-2] + ":" + cleaned[-2:]
    try:
        dt = datetime.fromisoformat(cleaned)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except ValueError:
        return None


def check_raw_github_via_gh_api(url: str) -> list[str] | None:
    """
    When raw.githubusercontent.com is outside the local VM DNS allowlist during
    unattended scheduled runs, verify the slide file exists on GitHub via the
    sanctioned `gh api` plugin (api.github.com). Returns [] if valid, [errors]
    if missing/invalid, or None if URL is not a raw.githubusercontent.com URL.
    """
    parsed = urllib.parse.urlparse(url)
    if parsed.hostname != "raw.githubusercontent.com":
        return None
    parts = [urllib.parse.unquote(p) for p in parsed.path.lstrip("/").split("/", 3)]
    if len(parts) < 4:
        return [f"Malformed raw.githubusercontent.com URL: {url}"]
    owner, repo, branch, rel_path = parts
    if not rel_path.lower().endswith((".jpg", ".jpeg")):
        return [f"Slide file on GitHub is not a JPEG: {url}"]
    endpoint = f"repos/{owner}/{repo}/contents/{urllib.parse.quote(rel_path, safe='/')}?ref={urllib.parse.quote(branch)}"
    try:
        proc = subprocess.run(
            ["gh", "api", endpoint, "--jq", "{size, type}"],
            capture_output=True,
            text=True,
            timeout=20,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return [f"Could not verify slide on GitHub API ({exc}): {url}"]
    if proc.returncode != 0:
        return [f"Slide not found on GitHub ({branch}): {url} ({proc.stderr.strip()[:160]})"]
    try:
        meta = json.loads(proc.stdout.strip() or "{}")
    except json.JSONDecodeError:
        return [f"Unexpected GitHub API response verifying slide: {url}"]
    if meta.get("type") != "file" or int(meta.get("size") or 0) <= 0:
        return [f"GitHub slide path is not a non-empty file: {url}"]
    return []


def check_slide_url(url: str, timeout: int = 15) -> list[str]:
    """Verify public HTTPS JPEG reachability before asking Meta to fetch it."""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return [f"Slide URL is not valid HTTP(S): {url}"]
    if parsed.hostname in {"localhost", "127.0.0.1"}:
        if os.environ.get("IG_PUBLISHER_ALLOW_LOCALHOST") != "1":
            return [f"Slide URL points to non-public localhost: {url}"]

    headers = {"User-Agent": "ChalshubhamIGPublisher/1.0"}
    resp_headers: dict[str, str] = {}
    status_code: int | None = None

    for method in ("HEAD", "GET"):
        req_headers = dict(headers)
        if method == "GET":
            req_headers["Range"] = "bytes=0-0"
        req = urllib.request.Request(url, headers=req_headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                status_code = resp.status
                resp_headers = {k.lower(): v for k, v in resp.headers.items()}
                break
        except urllib.error.HTTPError as exc:
            if method == "HEAD" and exc.code in {403, 405, 501}:
                continue
            return [f"Slide URL returned HTTP {exc.code}: {url}"]
        except urllib.error.URLError as exc:
            gh_fallback = check_raw_github_via_gh_api(url)
            if gh_fallback is not None:
                return gh_fallback
            return [f"Slide URL unreachable ({exc.reason}): {url}"]
        except TimeoutError:
            return [f"Slide URL timed out: {url}"]

    if status_code not in {200, 206}:
        return [f"Slide URL returned HTTP {status_code}: {url}"]

    ct = (resp_headers.get("content-type") or "").split(";")[0].strip().lower()
    if ct.startswith("text/html"):
        return [f"Slide URL returned text/html instead of JPEG: {url}"]
    if ct and ct not in {"image/jpeg", "image/jpg"}:
        return [f"Slide URL returned Content-Type '{ct}' (Meta requires image/jpeg): {url}"]
    return []


class InstagramGraphClient:
    def __init__(
        self,
        *,
        token: str,
        api_host: str = "graph.facebook.com",
        api_version: str = "v27.0",
        base_url_override: str | None = None,
        timeout: int = 30,
    ) -> None:
        if not token:
            raise InstagramAPIError(
                f"Missing {TOKEN_ENV_VAR} environment variable.",
                code=190,
                http_status=401,
            )
        self._token = token
        self.api_host = api_host.strip().rstrip("/")
        self.api_version = api_version.strip().strip("/")
        self.base_url = (
            base_url_override.rstrip("/")
            if base_url_override
            else f"https://{self.api_host}/{self.api_version}"
        )
        self.timeout = timeout

    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        payload: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        url = f"{self.base_url}/{path.lstrip('/')}"
        if params:
            encoded = urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})
            if encoded:
                url = f"{url}?{encoded}"

        headers = {
            "Authorization": f"Bearer {self._token}",
            "Accept": "application/json",
        }
        body: bytes | None = None
        if payload is not None:
            body = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"

        req = urllib.request.Request(url, data=body, headers=headers, method=method.upper())
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8")
                return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as exc:
            raw = exc.read().decode("utf-8", errors="replace")
            try:
                parsed = json.loads(raw)
            except json.JSONDecodeError:
                parsed = {}
            err = parsed.get("error") if isinstance(parsed, dict) else None
            if isinstance(err, dict):
                msg = err.get("error_user_msg") or err.get("message") or f"HTTP {exc.code}"
                raise InstagramAPIError(
                    msg,
                    http_status=exc.code,
                    code=err.get("code"),
                    subcode=err.get("error_subcode"),
                    is_transient=bool(err.get("is_transient", False)),
                    raw=err,
                ) from exc
            raise InstagramAPIError(f"HTTP {exc.code}: {raw[:300]}", http_status=exc.code) from exc
        except urllib.error.URLError as exc:
            raise InstagramAPIError(
                f"Network error contacting {self.api_host}: {exc.reason}",
                is_transient=True,
            ) from exc
        except TimeoutError as exc:
            raise InstagramAPIError(f"Timed out contacting {self.api_host}", is_transient=True) from exc

    def get_account_info(self, ig_user_id: str) -> dict[str, Any]:
        return self.request("GET", ig_user_id, params={"fields": "id,username"})

    def get_publishing_limit(self, ig_user_id: str) -> dict[str, int]:
        resp = self.request(
            "GET",
            f"{ig_user_id}/content_publishing_limit",
            params={"fields": "config,quota_usage"},
        )
        entry = (resp.get("data") or [resp])[0] if isinstance(resp, dict) else {}
        cfg = entry.get("config") if isinstance(entry, dict) else {}
        usage = int(entry.get("quota_usage", 0)) if isinstance(entry, dict) else 0
        total = int((cfg or {}).get("quota_total", 50))
        return {
            "quota_usage": usage,
            "quota_total": total,
            "quota_remaining": max(0, total - usage),
        }

    def create_container(self, ig_user_id: str, payload: dict[str, Any]) -> str:
        resp = self.request("POST", f"{ig_user_id}/media", payload=payload)
        cid = str(resp.get("id") or "")
        if not cid:
            raise InstagramAPIError(f"Container creation returned no id: {resp}")
        return cid

    def get_container_status(self, container_id: str) -> dict[str, Any]:
        return self.request("GET", container_id, params={"fields": "status_code,status"})

    def publish_container(self, ig_user_id: str, container_id: str) -> str:
        resp = self.request("POST", f"{ig_user_id}/media_publish", payload={"creation_id": container_id})
        mid = str(resp.get("id") or "")
        if not mid:
            raise InstagramAPIError(f"media_publish returned no id: {resp}")
        return mid

    def get_media_details(self, media_id: str) -> dict[str, Any]:
        return self.request("GET", media_id, params={"fields": "id,permalink,timestamp,caption"})

    def list_recent_media(self, ig_user_id: str, limit: int = 5) -> list[dict[str, Any]]:
        resp = self.request(
            "GET",
            f"{ig_user_id}/media",
            params={"fields": "id,caption,timestamp,permalink", "limit": limit},
        )
        return list(resp.get("data") or [])


def extract_subcode_from_status(status_text: str) -> int | None:
    m = re.search(r"\b(220\d{4})\b", str(status_text or ""))
    return int(m.group(1)) if m else None


def wait_for_container(
    client: InstagramGraphClient,
    container_id: str,
    *,
    poll_interval: float,
    poll_timeout: float,
) -> str:
    deadline = time.monotonic() + poll_timeout
    last_status = "UNKNOWN"
    while True:
        info = client.get_container_status(container_id)
        status_code = str(info.get("status_code") or "FINISHED").upper()
        last_status = status_code
        if status_code in {"FINISHED", "PUBLISHED"}:
            return status_code
        if status_code in {"ERROR", "EXPIRED"}:
            detail = str(info.get("status") or "")
            subcode = extract_subcode_from_status(detail)
            raise InstagramAPIError(
                f"Container {container_id} ended with {status_code}" + (f" ({detail})" if detail else ""),
                subcode=subcode,
                is_transient=(subcode in TRANSIENT_FETCH_SUBCODES),
            )
        if time.monotonic() >= deadline:
            raise InstagramAPIError(
                f"Timed out waiting for container {container_id} (last status: {last_status})",
                is_transient=True,
            )
        time.sleep(poll_interval)


def create_and_wait_with_retry(
    client: InstagramGraphClient,
    ig_user_id: str,
    payload: dict[str, Any],
    *,
    max_attempts: int,
    backoffs: list[float],
    poll_interval: float,
    poll_timeout: float,
    retries_log: list[dict[str, Any]],
    label: str,
) -> str:
    """Create a container and wait until FINISHED, retrying transient Meta image-fetch errors."""
    last_exc: InstagramAPIError | None = None
    for attempt in range(1, max(1, max_attempts) + 1):
        try:
            cid = client.create_container(ig_user_id, payload)
            wait_for_container(
                client,
                cid,
                poll_interval=poll_interval,
                poll_timeout=poll_timeout,
            )
            return cid
        except InstagramAPIError as exc:
            last_exc = exc
            if not exc.is_retryable_fetch_error or attempt >= max_attempts:
                raise
            delay = float(backoffs[min(attempt - 1, len(backoffs) - 1)]) if backoffs else 5.0
            retries_log.append(
                {
                    "label": label,
                    "attempt": attempt,
                    "error": str(exc),
                    "code": exc.code,
                    "subcode": exc.subcode,
                    "retry_after_seconds": delay,
                }
            )
            time.sleep(delay)
    assert last_exc is not None
    raise last_exc


def reconcile_uncertain_publish(
    client: InstagramGraphClient,
    ig_user_id: str,
    container_id: str,
    expected_caption: str,
    *,
    attempt_started_utc: datetime,
    poll_interval: float,
    poll_timeout: float,
) -> dict[str, str] | None:
    status_info = client.get_container_status(container_id)
    status_code = str(status_info.get("status_code") or "").upper()

    if status_code == "IN_PROGRESS":
        wait_for_container(client, container_id, poll_interval=poll_interval, poll_timeout=poll_timeout)
        mid = client.publish_container(ig_user_id, container_id)
        return {"id": mid, "permalink": ""}

    if status_code in {"ERROR", "EXPIRED"}:
        return None

    target_norm = qm.normalize_text(expected_caption)
    window_start = attempt_started_utc - timedelta(minutes=5)
    for item in client.list_recent_media(ig_user_id, limit=5):
        ts = parse_iso_datetime(item.get("timestamp"))
        if ts and ts < window_start:
            continue
        if target_norm and qm.normalize_text(item.get("caption") or "") == target_norm:
            return {
                "id": str(item.get("id") or ""),
                "permalink": str(item.get("permalink") or ""),
            }
    return None


def git_sync_state(repo_root: Path, carousel_id: str, branch: str) -> dict[str, Any]:
    """Commit updated queue.json & published_log.json and push to GitHub."""
    try:
        subprocess.run(
            ["git", "add", "queue.json", "published_log.json"],
            cwd=repo_root,
            check=True,
            capture_output=True,
            text=True,
        )
        diff = subprocess.run(
            ["git", "diff", "--cached", "--quiet"],
            cwd=repo_root,
            capture_output=True,
            text=True,
        )
        if diff.returncode == 0:
            return {"synced": True, "detail": "No state changes to commit."}
        subprocess.run(
            ["git", "commit", "-m", f"chore: mark {carousel_id} published"],
            cwd=repo_root,
            check=True,
            capture_output=True,
            text=True,
        )
        subprocess.run(
            ["git", "push", "origin", branch],
            cwd=repo_root,
            check=True,
            capture_output=True,
            text=True,
        )
        return {"synced": True, "detail": f"Committed and pushed state for {carousel_id}."}
    except subprocess.CalledProcessError as exc:
        return {"synced": False, "error": (exc.stderr or exc.stdout or str(exc)).strip()}


def make_client(config: dict[str, Any], base_url_override: str | None = None) -> InstagramGraphClient:
    token = os.environ.get(TOKEN_ENV_VAR, "").strip()
    return InstagramGraphClient(
        token=token,
        api_host=str(config.get("api_host") or "graph.facebook.com"),
        api_version=str(config.get("api_version") or "v27.0"),
        base_url_override=base_url_override,
    )


def cmd_verify(args: argparse.Namespace) -> int:
    config = qm.load_json(Path(args.config))
    queue_data = qm.load_json(Path(args.queue))
    log_data = qm.load_json(Path(args.log))
    ig_user_id = str(config.get("ig_user_id") or "").strip()

    try:
        client = make_client(config, base_url_override=args.base_url)
        account = client.get_account_info(ig_user_id)
        limit = client.get_publishing_limit(ig_user_id)
    except InstagramAPIError as exc:
        print(json.dumps({"ok": False, "auth_error": exc.is_auth_error, "error": str(exc)}, indent=2))
        return EXIT_AUTH_ERROR if exc.is_auth_error else EXIT_ERROR

    carousels = queue_data.get("carousels") or []
    print(
        json.dumps(
            {
                "ok": True,
                "account": account,
                "publishing_limit": limit,
                "queue_counts": {
                    "approved": sum(1 for c in carousels if c.get("status") == "approved"),
                    "draft": sum(1 for c in carousels if c.get("status") == "draft"),
                    "published": sum(1 for c in carousels if c.get("status") == "published"),
                },
                "published_log_total": len(log_data.get("entries") or []),
            },
            indent=2,
        )
    )
    return EXIT_OK


def cmd_run(args: argparse.Namespace) -> int:
    config_path = Path(args.config)
    queue_path = Path(args.queue)
    log_path = Path(args.log)
    repo_root = Path(args.repo_root)

    config = qm.load_json(config_path)
    queue_data = qm.load_json(queue_path)
    log_data = qm.load_json(log_path)
    pub_cfg = config.get("publishing") or {}
    tz_name = str(config.get("timezone") or "Asia/Kolkata")
    now_local = datetime.now(ZoneInfo(tz_name))

    carousels: list[dict[str, Any]] = queue_data.get("carousels") or []
    log_entries: list[dict[str, Any]] = log_data.setdefault("entries", [])

    # HARD SAFETY RULE: strictly status == "approved" only; NEVER publish drafts.
    approved_carousels = [c for c in carousels if c.get("status") == "approved"]
    draft_count = sum(1 for c in carousels if c.get("status") == "draft")

    report: dict[str, Any] = {
        "ok": True,
        "dry_run": bool(args.dry_run),
        "run_time_local": now_local.isoformat(),
        "timezone": tz_name,
        "action": None,
        "published": None,
        "retries": [],
        "remaining_approved": len(approved_carousels),
        "drafts_waiting": draft_count,
        "errors": [],
    }

    if not approved_carousels:
        report["action"] = "skipped_no_approved"
        report["message"] = (
            "No approved carousels left in queue.json. Skipped publishing (drafts are never auto-published)."
        )
        print(json.dumps(report, indent=2))
        return EXIT_OK

    # Spacing guard against published_log.json
    min_hours = float(pub_cfg.get("min_hours_between_posts", 18))
    if not args.ignore_spacing and min_hours > 0 and log_entries:
        latest_dt: datetime | None = None
        for entry in log_entries:
            dt = parse_iso_datetime(entry.get("published_at"))
            if dt and (latest_dt is None or dt > latest_dt):
                latest_dt = dt
        if latest_dt is not None:
            elapsed = (datetime.now(timezone.utc) - latest_dt).total_seconds() / 3600.0
            if elapsed < min_hours:
                report["action"] = "skipped_spacing_guard"
                report["hours_since_last"] = round(elapsed, 2)
                report["message"] = (
                    f"Spacing guard active: last carousel published {elapsed:.1f}h ago "
                    f"(minimum spacing is {min_hours:.1f}h). Skipped to protect reach."
                )
                print(json.dumps(report, indent=2))
                return EXIT_OK

    # Pick strictly the NEXT approved carousel (index 0 among approved items)
    target = approved_carousels[0]
    slides = target.get("slides") or []
    combined_caption = qm.full_caption_text(target)
    slide_urls = [str(s.get("public_url") or "").strip() for s in slides]
    media_hash = qm.sha256_text("|".join(slide_urls))

    # Anti-repeat verification against published_log.json
    dup_errors = qm.check_duplicates(
        topic=str(target.get("topic") or ""),
        topic_slug=str(target.get("topic_slug") or qm.slugify(target.get("topic") or "")),
        hook=str(target.get("hook") or ""),
        caption=combined_caption,
        queue_data={"carousels": []},
        log_data=log_data,
    )
    for entry in log_entries:
        if entry.get("media_hash") == media_hash:
            dup_errors.append(f"Slide URLs already published in published_log.json ({entry.get('id')}).")
            break
    if dup_errors:
        report["ok"] = False
        report["action"] = "blocked_duplicate"
        report["errors"] = dup_errors
        print(json.dumps(report, indent=2))
        return EXIT_ERROR

    if not (2 <= len(slides) <= 20):
        report["ok"] = False
        report["action"] = "blocked_validation"
        report["errors"] = [f"Carousel '{target.get('id')}' has {len(slides)} slides (must be 2–20)."]
        print(json.dumps(report, indent=2))
        return EXIT_ERROR

    # Pre-flight URL checks
    if bool(pub_cfg.get("check_media_url_before_publish", True)) and not args.skip_url_check:
        url_errors: list[str] = []
        for url in slide_urls:
            url_errors.extend(check_slide_url(url))
        if url_errors:
            report["ok"] = False
            report["action"] = "blocked_unreachable_media"
            report["errors"] = url_errors
            print(json.dumps(report, indent=2))
            return EXIT_ERROR

    if args.dry_run:
        report["action"] = "dry_run_ready"
        report["published"] = {
            "id": target.get("id"),
            "topic": target.get("topic"),
            "slide_count": len(slides),
            "slide_urls": slide_urls,
            "caption_length": len(combined_caption),
            "hashtag_count": qm.count_hashtags(combined_caption),
            "dry_run": True,
        }
        report["message"] = f"Dry run passed for approved carousel '{target.get('id')}' ({len(slides)} slides)."
        print(json.dumps(report, indent=2))
        return EXIT_OK

    ig_user_id = str(config.get("ig_user_id") or "").strip()
    retry_attempts = int(pub_cfg.get("container_retry_attempts", 3))
    backoffs = [float(x) for x in (pub_cfg.get("container_retry_backoff_seconds") or [5, 15, 30])]
    poll_interval = float(pub_cfg.get("poll_interval_seconds", 10))
    poll_timeout = float(pub_cfg.get("poll_timeout_seconds", 300))

    try:
        client = make_client(config, base_url_override=args.base_url)
        limit = client.get_publishing_limit(ig_user_id)
        report["publishing_limit"] = limit
        if limit["quota_remaining"] <= 0:
            report["action"] = "skipped_quota_exhausted"
            report["message"] = (
                f"Meta daily publishing quota exhausted ({limit['quota_usage']}/{limit['quota_total']})."
            )
            print(json.dumps(report, indent=2))
            return EXIT_OK

        # Step 1: Create child containers RIGHT AT PUBLISH TIME with transient fetch retry
        child_ids: list[str] = []
        for idx, slide in enumerate(slides, start=1):
            child_payload: dict[str, Any] = {
                "is_carousel_item": True,
                "image_url": str(slide["public_url"]).strip(),
            }
            if slide.get("alt_text"):
                child_payload["alt_text"] = str(slide["alt_text"]).strip()
            cid = create_and_wait_with_retry(
                client,
                ig_user_id,
                child_payload,
                max_attempts=retry_attempts,
                backoffs=backoffs,
                poll_interval=poll_interval,
                poll_timeout=poll_timeout,
                retries_log=report["retries"],
                label=f"slide_{idx:02d}",
            )
            child_ids.append(cid)

        # Step 2: Create parent CAROUSEL container and poll until FINISHED
        parent_payload: dict[str, Any] = {
            "media_type": "CAROUSEL",
            "children": child_ids,
            "caption": combined_caption,
        }
        parent_container_id = create_and_wait_with_retry(
            client,
            ig_user_id,
            parent_payload,
            max_attempts=retry_attempts,
            backoffs=backoffs,
            poll_interval=poll_interval,
            poll_timeout=poll_timeout,
            retries_log=report["retries"],
            label="carousel_parent",
        )

        # Persist container_id before media_publish
        target["container_id"] = parent_container_id
        target["status"] = "publishing"
        target["last_error"] = None
        qm.save_json_atomic(queue_path, queue_data)

        attempt_started = datetime.now(timezone.utc)
        published_media_id = ""
        permalink = ""

        try:
            published_media_id = client.publish_container(ig_user_id, parent_container_id)
        except InstagramAPIError as exc:
            if exc.is_auth_error:
                target["status"] = "approved"
                target["last_error"] = f"AUTH_ERROR: {exc}"
                qm.save_json_atomic(queue_path, queue_data)
                raise
            if exc.is_uncertain_publish_error:
                reconciled = reconcile_uncertain_publish(
                    client,
                    ig_user_id,
                    parent_container_id,
                    combined_caption,
                    attempt_started_utc=attempt_started,
                    poll_interval=poll_interval,
                    poll_timeout=poll_timeout,
                )
                if reconciled and reconciled.get("id"):
                    published_media_id = reconciled["id"]
                    permalink = reconciled.get("permalink", "")
                else:
                    target["status"] = "needs_manual_check"
                    target["last_error"] = (
                        f"Uncertain publish response ({exc}); halted to avoid duplicate publishing."
                    )
                    qm.save_json_atomic(queue_path, queue_data)
                    raise
            else:
                target["status"] = "approved"
                target["last_error"] = str(exc)
                qm.save_json_atomic(queue_path, queue_data)
                raise

        if not permalink and published_media_id:
            try:
                details = client.get_media_details(published_media_id)
                permalink = str(details.get("permalink") or "")
            except InstagramAPIError:
                pass

    except InstagramAPIError as exc:
        report["ok"] = False
        report["auth_error"] = exc.is_auth_error
        report["action"] = "auth_error" if exc.is_auth_error else "publish_error"
        report["errors"].append(str(exc))
        print(json.dumps(report, indent=2))
        return EXIT_AUTH_ERROR if exc.is_auth_error else EXIT_ERROR

    now_iso = datetime.now(timezone.utc).isoformat()
    target["status"] = "published"
    target["published_media_id"] = published_media_id
    target["permalink"] = permalink or None
    target["published_at"] = now_iso
    target["last_error"] = None
    qm.save_json_atomic(queue_path, queue_data)

    log_entries.append(
        {
            "id": target.get("id"),
            "batch_id": target.get("batch_id"),
            "topic": target.get("topic"),
            "topic_slug": target.get("topic_slug"),
            "pillar": target.get("pillar"),
            "hook": target.get("hook"),
            "hook_hash": target.get("hook_hash") or qm.sha256_text(qm.normalize_text(target.get("hook") or "")),
            "caption_hash": qm.sha256_text(qm.normalize_text(combined_caption)),
            "media_hash": media_hash,
            "slide_urls": slide_urls,
            "published_media_id": published_media_id,
            "permalink": permalink or None,
            "published_at": now_iso,
        }
    )
    qm.save_json_atomic(log_path, log_data)

    remaining_after = sum(1 for c in carousels if c.get("status") == "approved")
    report["action"] = "published"
    report["remaining_approved"] = remaining_after
    report["published"] = {
        "id": target.get("id"),
        "topic": target.get("topic"),
        "slide_count": len(slides),
        "container_id": parent_container_id,
        "published_media_id": published_media_id,
        "permalink": permalink or None,
        "published_at": now_iso,
    }
    report["message"] = (
        f"Published carousel '{target.get('id')}' ({len(slides)} slides). "
        f"{remaining_after} approved carousel(s) remaining in queue."
    )

    if args.git_sync:
        branch = str((config.get("github") or {}).get("branch") or "main")
        report["git_sync"] = git_sync_state(repo_root, str(target.get("id")), branch)

    print(json.dumps(report, indent=2))
    return EXIT_OK


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Daily reach-safe Instagram Graph API carousel publisher.")
    parser.add_argument("--config", default=str(DEFAULT_CONFIG_PATH))
    parser.add_argument("--queue", default=str(DEFAULT_QUEUE_PATH))
    parser.add_argument("--log", default=str(DEFAULT_LOG_PATH))
    parser.add_argument("--repo-root", default=str(REPO_ROOT))
    parser.add_argument("--base-url", default=None, help=argparse.SUPPRESS)

    sub = parser.add_subparsers(dest="command", required=True)

    p_verify = sub.add_parser("verify", help="Verify token, account access, and live publishing quota")
    p_verify.set_defaults(func=cmd_verify)

    p_run = sub.add_parser("run", help="Publish strictly 1 next approved carousel from queue.json")
    p_run.add_argument("--dry-run", action="store_true")
    p_run.add_argument("--ignore-spacing", action="store_true")
    p_run.add_argument("--skip-url-check", action="store_true")
    p_run.add_argument("--git-sync", action="store_true", help="Commit and push updated queue.json & published_log.json")
    p_run.set_defaults(func=cmd_run)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
