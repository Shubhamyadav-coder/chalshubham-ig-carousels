#!/usr/bin/env python3
"""End-to-end tests for renderer.py, queue_manager.py, and publisher.py."""

from __future__ import annotations

import io
import json
import os
import sys
import tempfile
import threading
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import publisher  # noqa: E402
import queue_manager as qm  # noqa: E402


class MockMetaState:
    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self.requests: list[dict[str, Any]] = []
        self.container_counter = 100
        self.media_counter = 900
        self.containers: dict[str, dict[str, Any]] = {}
        self.published_media: list[dict[str, Any]] = []
        self.fail_child_fetch_once: set[str] = set()
        self.fail_auth = False
        self.uncertain_publish_already_live = False
        self.assets_dir: Path | None = None


STATE = MockMetaState()


class MockServerHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return

    def _send_json(self, status: int, data: dict[str, Any]) -> None:
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _check_auth(self) -> bool:
        auth = self.headers.get("Authorization", "")
        if STATE.fail_auth or auth != "Bearer mock-ig-token":
            self._send_json(401, {"error": {"message": "Token expired", "code": 190}})
            return False
        return True

    def do_HEAD(self) -> None:  # noqa: N802
        if self.path.startswith("/assets/") and STATE.assets_dir:
            rel = self.path.lstrip("/")
            fpath = STATE.assets_dir.parent / rel
            if fpath.exists() and fpath.suffix.lower() == ".jpg":
                self.send_response(200)
                self.send_header("Content-Type", "image/jpeg")
                self.send_header("Content-Length", str(fpath.stat().st_size))
                self.end_headers()
                return
        self.send_response(404)
        self.end_headers()

    def do_GET(self) -> None:  # noqa: N802
        if self.path.startswith("/assets/"):
            self.do_HEAD()
            return

        if not self._check_auth():
            return

        path_only = self.path.split("?", 1)[0]
        STATE.requests.append({"method": "GET", "path": path_only, "full": self.path})

        if path_only.endswith("/content_publishing_limit"):
            self._send_json(200, {"data": [{"config": {"quota_total": 100}, "quota_usage": 0}]})
            return

        if path_only.endswith("/media"):
            self._send_json(200, {"data": STATE.published_media})
            return

        node_id = path_only.strip("/")
        if node_id in STATE.containers:
            self._send_json(200, {"id": node_id, "status_code": "FINISHED"})
            return

        for m in STATE.published_media:
            if m["id"] == node_id:
                self._send_json(200, m)
                return

        self._send_json(200, {"id": node_id, "username": "chalshubham"})

    def do_POST(self) -> None:  # noqa: N802
        if not self._check_auth():
            return

        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8") if length else "{}"
        payload = json.loads(body) if body else {}
        path_only = self.path.split("?", 1)[0]
        STATE.requests.append({"method": "POST", "path": path_only, "full": self.path, "payload": payload})

        if path_only.endswith("/media"):
            img_url = payload.get("image_url", "")
            for needle in list(STATE.fail_child_fetch_once):
                if needle in img_url:
                    STATE.fail_child_fetch_once.remove(needle)
                    self._send_json(
                        400,
                        {
                            "error": {
                                "message": "Media download has failed.",
                                "code": 9004,
                                "error_subcode": 2207052,
                                "is_transient": True,
                            }
                        },
                    )
                    return

            STATE.container_counter += 1
            cid = f"cid_{STATE.container_counter}"
            STATE.containers[cid] = payload
            self._send_json(200, {"id": cid})
            return

        if path_only.endswith("/media_publish"):
            cid = payload.get("creation_id", "")
            parent = STATE.containers.get(cid, {})
            STATE.media_counter += 1
            mid = f"ig_{STATE.media_counter}"
            entry = {
                "id": mid,
                "caption": parent.get("caption", ""),
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "permalink": f"https://www.instagram.com/p/{mid}/",
            }
            STATE.published_media.insert(0, entry)
            if STATE.uncertain_publish_already_live:
                self._send_json(
                    500,
                    {"error": {"message": "Unexpected error", "code": 2, "is_transient": True}},
                )
                return
            self._send_json(200, {"id": mid})
            return

        self._send_json(404, {"error": {"message": "Not found"}})


def sample_spec(cid: str, topic: str, hook: str, caption: str) -> dict[str, Any]:
    return {
        "id": cid,
        "batch_id": "2026-w52",
        "topic": topic,
        "pillar": "Business Mechanics",
        "hook": hook,
        "caption": caption,
        "hashtags": ["#businessmechanics", "#behavioraleconomics", "#incentives", "#strategy"],
        "slides": [
            {
                "layout": "cover_hook",
                "theme": "dark",
                "headline": hook,
                "subtitle": "Hidden economics behind recurring revenue models.",
                "alt_text": f"Cover slide titled: {hook}",
            },
            {
                "layout": "stat_row",
                "theme": "light",
                "headline": "Follow the *renewal*, not the shelf.",
                "rows": [
                    {"value": "72%", "label": "Profit from fees", "detail": "Collected upfront every year."},
                    {"value": "93%", "label": "Annual renewal", "detail": "Locked in by capped markups."},
                ],
                "alt_text": "Statistic slide showing 72 percent of operating profit comes from upfront membership fees with 93 percent renewal.",
            },
            {
                "layout": "step_pill",
                "theme": "dark",
                "badge": "STEP 01 · FLOAT",
                "headline": "Upfront cash funds the *whole* business.",
                "body": "Recurring fees arrive before inventory is even sold. Near-cost goods exist purely to keep renewals high.",
                "alt_text": "Step 01 slide explaining how upfront membership cash finances working capital.",
            },
            {
                "layout": "contrast_split",
                "theme": "light",
                "headline": "Two very *different* games.",
                "left_label": "SURFACE STORY",
                "left_text": "A discount warehouse cutting margins to beat rivals.",
                "right_label": "ACTUAL MECHANIC",
                "right_text": "A subscription club using cheap goods to drive renewals.",
                "alt_text": "Comparison between discount retail perception and subscription retention reality.",
            },
            {
                "layout": "lime_card",
                "theme": "dark",
                "badge": "3 SIGNALS",
                "headline": "Spot an incentive moat.",
                "points": [
                    {"title": "Upfront cash", "detail": "Customers finance inventory first."},
                    {"title": "Capped markups", "detail": "Price ceilings build instant trust."},
                    {"title": "Sunk-cost pull", "detail": "Paid fees discourage switching."},
                ],
                "alt_text": "Volt Lime card listing three signals of an incentive moat: upfront cash, capped markups, and sunk-cost pull.",
            },
            {
                "layout": "cta_close",
                "theme": "dark",
                "eyebrow": "THE MENTAL MODEL",
                "headline": "Follow the *renewal*, not the receipt.",
                "body": "When a product looks absurdly cheap, look one layer up for the tollbooth.",
                "cta_button": "Save this · Follow @chalshubham",
                "alt_text": "Closing takeaway slide: Follow the renewal, not the receipt.",
            },
        ],
    }


class PipelineTests(unittest.TestCase):
    server: HTTPServer
    thread: threading.Thread
    base_url: str

    @classmethod
    def setUpClass(cls) -> None:
        cls.server = HTTPServer(("127.0.0.1", 0), MockServerHandler)
        cls.base_url = f"http://127.0.0.1:{cls.server.server_address[1]}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self) -> None:
        STATE.reset()
        self.tmpdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tmpdir.name)
        STATE.assets_dir = self.root / "assets"
        self.config_path = self.root / "config.json"
        self.queue_path = self.root / "queue.json"
        self.log_path = self.root / "published_log.json"

        self.orig_token = os.environ.get(publisher.TOKEN_ENV_VAR)
        self.orig_local = os.environ.get("IG_PUBLISHER_ALLOW_LOCALHOST")
        os.environ[publisher.TOKEN_ENV_VAR] = "mock-ig-token"
        os.environ["IG_PUBLISHER_ALLOW_LOCALHOST"] = "1"

        cfg = {
            "handle": "@chalshubham",
            "api_host": "graph.facebook.com",
            "api_version": "v27.0",
            "ig_user_id": "17841438932461985",
            "timezone": "Asia/Kolkata",
            "github": {"owner": "Shubhamyadav-coder", "repo": "chalshubham-ig-carousels", "branch": "main"},
            "publishing": {
                "max_carousels_per_run": 1,
                "min_hours_between_posts": 18,
                "min_hashtags": 3,
                "max_hashtags": 5,
                "max_caption_length": 2200,
                "check_media_url_before_publish": True,
                "container_retry_attempts": 3,
                "container_retry_backoff_seconds": [0.01, 0.01, 0.01],
                "poll_interval_seconds": 0.01,
                "poll_timeout_seconds": 5,
            },
            "rendering": {
                "width": 1080,
                "height": 1350,
                "jpeg_quality": 94,
                "chrome_executable": "/usr/bin/google-chrome",
            },
        }
        qm.save_json_atomic(self.config_path, cfg)
        qm.save_json_atomic(self.queue_path, {"version": 1, "carousels": []})
        qm.save_json_atomic(self.log_path, {"version": 1, "entries": []})

    def tearDown(self) -> None:
        self.tmpdir.cleanup()
        if self.orig_token is None:
            os.environ.pop(publisher.TOKEN_ENV_VAR, None)
        else:
            os.environ[publisher.TOKEN_ENV_VAR] = self.orig_token
        if self.orig_local is None:
            os.environ.pop("IG_PUBLISHER_ALLOW_LOCALHOST", None)
        else:
            os.environ["IG_PUBLISHER_ALLOW_LOCALHOST"] = self.orig_local

    def _run_qm(self, *args: str) -> tuple[int, dict[str, Any]]:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = qm.main(
                [
                    "--config", str(self.config_path),
                    "--queue", str(self.queue_path),
                    "--log", str(self.log_path),
                    "--repo-root", str(self.root),
                    *args,
                ]
            )
        return rc, json.loads(buf.getvalue())

    def _run_pub(self, *args: str) -> tuple[int, dict[str, Any]]:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = publisher.main(
                [
                    "--config", str(self.config_path),
                    "--queue", str(self.queue_path),
                    "--log", str(self.log_path),
                    "--repo-root", str(self.root),
                    "--base-url", self.base_url,
                    *args,
                ]
            )
        return rc, json.loads(buf.getvalue())

    def _point_urls_to_mock(self, carousel_id: str) -> None:
        q = qm.load_json(self.queue_path)
        for c in q["carousels"]:
            if c["id"] == carousel_id:
                for s in c["slides"]:
                    s["public_url"] = f"{self.base_url}/{s['local_path']}"
        qm.save_json_atomic(self.queue_path, q)

    def test_full_flow_render_draft_guard_promote_retry_publish(self) -> None:
        spec1 = sample_spec(
            "2026-w52-01-membership-float",
            "Why warehouse clubs make most profit from membership fees",
            "Why Costco doesn't care about *grocery* margins.",
            "Everyone talks about Costco's cheap rotisserie chicken. Almost nobody looks at where operating income actually comes from.",
        )
        spec1_path = self.root / "spec1.json"
        qm.save_json_atomic(spec1_path, spec1)

        # 1. Render & add as draft
        rc, out = self._run_qm("add-draft", str(spec1_path))
        self.assertEqual(rc, 0)
        self.assertEqual(out["status"], "draft")
        self.assertEqual(out["slide_count"], 6)

        # Verify every rendered JPEG is exact 1080x1350 baseline RGB JPEG
        for rel in out["slides"]:
            fpath = self.root / rel
            self.assertTrue(fpath.exists())
            with Image.open(fpath) as img:
                self.assertEqual(img.format, "JPEG")
                self.assertEqual(img.mode, "RGB")
                self.assertEqual(img.size, (1080, 1350))
                self.assertFalse(img.info.get("progressive", False))

        # 2. Duplicate topic must be rejected
        spec_dup = sample_spec(
            "2026-w52-dup",
            "Why warehouse clubs make most profit from membership fees",
            "Another hook for same topic",
            "Another caption entirely.",
        )
        dup_path = self.root / "spec_dup.json"
        qm.save_json_atomic(dup_path, spec_dup)
        rc_dup, out_dup = self._run_qm("add-draft", str(dup_path))
        self.assertEqual(rc_dup, 1)
        self.assertFalse(out_dup["ok"])

        # 3. HARD SAFETY RULE: publisher must NEVER publish a draft!
        rc_skip, out_skip = self._run_pub("run")
        self.assertEqual(rc_skip, 0)
        self.assertEqual(out_skip["action"], "skipped_no_approved")
        self.assertEqual(len(STATE.requests), 0)

        # 4. Add a second timely carousel, approve both, and promote #2 to front
        spec2 = sample_spec(
            "2026-w52-02-timely-ai-pricing",
            "Why AI companies lose money on power users",
            "Why flat-rate AI subscriptions punish their *best* customers.",
            "Flat-rate pricing worked for SaaS because marginal cost was near zero. Inference tokens broke that math overnight.",
        )
        spec2_path = self.root / "spec2.json"
        qm.save_json_atomic(spec2_path, spec2)
        rc2, _ = self._run_qm("add-draft", str(spec2_path))
        self.assertEqual(rc2, 0)

        rc_app, out_app = self._run_qm("approve", "--batch", "2026-w52")
        self.assertEqual(rc_app, 0)
        self.assertEqual(len(out_app["approved"]), 2)

        rc_pro, out_pro = self._run_qm("promote", "2026-w52-02-timely-ai-pricing")
        self.assertEqual(rc_pro, 0)
        self.assertEqual(out_pro["promoted_to_front"], "2026-w52-02-timely-ai-pricing")

        # Point slide URLs to mock server and inject transient fetch failure on slide_02.jpg
        self._point_urls_to_mock("2026-w52-02-timely-ai-pricing")
        self._point_urls_to_mock("2026-w52-01-membership-float")
        STATE.fail_child_fetch_once.add("slide_02.jpg")

        # 5. Publish -> strictly 1 carousel (the promoted timely one), retries slide_02 cleanly!
        rc_pub, out_pub = self._run_pub("run")
        self.assertEqual(rc_pub, 0)
        self.assertEqual(out_pub["action"], "published")
        self.assertEqual(out_pub["published"]["id"], "2026-w52-02-timely-ai-pricing")
        self.assertEqual(out_pub["remaining_approved"], 1)
        self.assertEqual(len(out_pub["retries"]), 1)
        self.assertEqual(out_pub["retries"][0]["subcode"], 2207052)

        # Verify published_log.json was updated
        log_data = qm.load_json(self.log_path)
        self.assertEqual(len(log_data["entries"]), 1)
        self.assertEqual(log_data["entries"][0]["id"], "2026-w52-02-timely-ai-pricing")

        # 6. Immediate second run blocked by 18h spacing guard
        rc_sp, out_sp = self._run_pub("run")
        self.assertEqual(rc_sp, 0)
        self.assertEqual(out_sp["action"], "skipped_spacing_guard")

        # 7. Next run with --ignore-spacing + uncertain media_publish error reconciles cleanly without duplicating!
        STATE.uncertain_publish_already_live = True
        rc_rec, out_rec = self._run_pub("run", "--ignore-spacing")
        self.assertEqual(rc_rec, 0)
        self.assertEqual(out_rec["action"], "published")
        self.assertEqual(out_rec["published"]["id"], "2026-w52-01-membership-float")
        self.assertEqual(out_rec["remaining_approved"], 0)
        self.assertEqual(len(STATE.published_media), 2)

        # 8. Auth error returns EXIT_AUTH_ERROR
        STATE.fail_auth = True
        rc_ver, out_ver = self._run_pub("verify")
        self.assertEqual(rc_ver, publisher.EXIT_AUTH_ERROR)
        self.assertTrue(out_ver["auth_error"])


if __name__ == "__main__":
    unittest.main()
