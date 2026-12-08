#!/usr/bin/env python3
"""APIYI Gemini 3 Pro Image (Nano Banana Pro) Production Adapter for Benchmark V5.

Official reference: https://docs.apiyi.com/api-capabilities/nano-banana-dev-guide
Strict engineering & safety guarantees:
  1. API Key is read EXCLUSIVELY from runtime env var `APIYI_API_KEY` — NEVER hardcoded,
     logged, printed, or persisted to disk/Git.
  2. Supports text-only and multi-reference local images via Base64 `inlineData`.
  3. Iterates ALL `candidates[].content.parts[]` (never assumes parts[0]).
  4. Validates decoded image bytes & real resolution via Pillow and saves valid lossless PNG.
  5. Reads tasks from `p0_art_master_prompts.md`, `.json`, or standalone prompt files.
  6. Refuses to overwrite approved masters listed in `approved_masters.json`.
  7. Logs full audit metadata (model, prompt, ref SHA256 hashes, HTTP status, actual resolution,
     elapsed time, estimated cost) with zero credential leakage.
  8. Serial execution by default.
  9. Finite exponential backoff ONLY on explicit HTTP 429 / 503; NEVER retries client read timeouts.
 10. HTTP 200 without a valid image fails explicitly.
 11. NEVER degrades to Python procedural noise textures on failure.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import os
import pathlib
import re
import socket
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Callable, Optional

import requests
from PIL import Image
from requests.adapters import HTTPAdapter
from urllib3.connection import HTTPConnection

ROOT = pathlib.Path(r"d:\GameDev\cathedral-demo")
DEFAULT_ENDPOINT = "https://api.apiyi.com/v1beta/models/gemini-3-pro-image:generateContent"
DEFAULT_OPENAI_IMAGES_ENDPOINT = "https://api.apiyi.com/v1/images/generations"
DEFAULT_MODEL = "gemini-3-pro-image"
DEFAULT_PROVIDER = "APIYI"
DEFAULT_APPROVED_REGISTRY = ROOT / "art_sources/benchmark_v5/approved_masters.json"

# Transparent cost estimate reference (USD per image, official reference tier; actual billing by APIYI)
ESTIMATED_COST_USD_BY_SIZE = {
    "512": 0.08,
    "0.5K": 0.08,
    "1K": 0.134,
    "2K": 0.139,
    "4K": 0.240,
}

MIME_BY_PIL_FORMAT = {
    "PNG": "image/png",
    "JPEG": "image/jpeg",
    "WEBP": "image/webp",
    "GIF": "image/gif",
}


class MissingApiKeyError(RuntimeError):
    """Raised when APIYI_API_KEY is missing from runtime environment."""


class ApprovedMasterProtectedError(PermissionError):
    """Raised when attempting to overwrite a human-approved art master."""


class ApiImageGenerationError(RuntimeError):
    """Raised when API call fails or returns no valid image (never degrades to procedural noise)."""

    def __init__(self, message: str, status_code: Optional[int] = None, error_kind: str = "API_ERROR"):
        super().__init__(message)
        self.status_code = status_code
        self.error_kind = error_kind


@dataclass(frozen=True)
class HttpResponse:
    status_code: int
    body: bytes
    headers: dict = field(default_factory=dict)


@dataclass(frozen=True)
class ImageGenRequest:
    task_id: str
    prompt: str
    output_path: pathlib.Path
    reference_images: tuple[pathlib.Path, ...] = ()
    aspect_ratio: str = "1:1"
    image_size: str = "4K"
    response_modalities: tuple[str, ...] = ("IMAGE",)
    openai_size: str = "1024x1024"
    openai_quality: str = "high"
    openai_output_format: str = "png"
    openai_background: Optional[str] = None
    read_timeout_sec: int = 600
    overwrite_unapproved: bool = False


@dataclass(frozen=True)
class ImageGenResult:
    task_id: str
    status: str
    http_status: Optional[int]
    saved_png_path: Optional[str]
    actual_resolution: Optional[list[int]]
    elapsed_sec: float
    attempts: int
    estimated_cost_usd: float
    metadata_path: str


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def encode_local_reference_image(path: pathlib.Path) -> tuple[dict, dict]:
    """Read local reference image, verify real image format, return (inlineData part, audit record)."""
    if not path.is_file():
        raise FileNotFoundError(f"Reference image not found: {path}")
    raw = path.read_bytes()
    with Image.open(io.BytesIO(raw)) as im:
        fmt = (im.format or "").upper()
        w, h = im.size
        im.verify()
    mime = MIME_BY_PIL_FORMAT.get(fmt)
    if not mime:
        # Re-encode exotic format safely to lossless PNG bytes in memory
        with Image.open(io.BytesIO(raw)) as im2:
            buf = io.BytesIO()
            im2.convert("RGBA").save(buf, format="PNG")
            raw = buf.getvalue()
            mime = "image/png"
            fmt = "PNG"
    b64 = base64.b64encode(raw).decode("ascii")
    part = {"inlineData": {"mimeType": mime, "data": b64}}
    audit = {
        "path": str(path).replace("\\", "/"),
        "sha256": sha256_bytes(raw),
        "mime_type": mime,
        "format": fmt,
        "resolution": [w, h],
        "size_bytes": len(raw),
    }
    return part, audit


def extract_image_parts(response_json: dict) -> list[tuple[bytes, str, bool]]:
    """Traverse ALL candidates[].content.parts[] and extract valid Base64 image blobs.

    Returns list of (raw_bytes, mime_type, is_thought).
    Never assumes the image is at index 0.
    """
    found: list[tuple[bytes, str, bool]] = []
    candidates = response_json.get("candidates")
    if not isinstance(candidates, list):
        return found
    for cand in candidates:
        if not isinstance(cand, dict):
            continue
        content = cand.get("content")
        if not isinstance(content, dict):
            continue
        parts = content.get("parts")
        if not isinstance(parts, list):
            continue
        for part in parts:
            if not isinstance(part, dict):
                continue
            inline = part.get("inlineData") or part.get("inline_data")
            if not isinstance(inline, dict):
                continue
            b64_data = inline.get("data")
            if not isinstance(b64_data, str) or not b64_data.strip():
                continue
            mime = str(inline.get("mimeType") or inline.get("mime_type") or "")
            is_thought = bool(part.get("thought", False))
            try:
                raw = base64.b64decode(b64_data, validate=False)
            except Exception:
                continue
            if raw:
                found.append((raw, mime, is_thought))
    return found


def extract_openai_image_parts(response_json: dict, timeout_sec: int = 120) -> list[tuple[bytes, str, bool]]:
    """Traverse ALL data[] items in OpenAI Images API responses (supports b64_json and url)."""
    found: list[tuple[bytes, str, bool]] = []
    items = response_json.get("data")
    if not isinstance(items, list):
        return found
    for item in items:
        if not isinstance(item, dict):
            continue
        b64_data = item.get("b64_json")
        if isinstance(b64_data, str) and b64_data.strip():
            try:
                raw = base64.b64decode(b64_data, validate=False)
                if raw:
                    found.append((raw, "image/png", False))
                    continue
            except Exception:
                pass
        img_url = item.get("url")
        if isinstance(img_url, str) and img_url.startswith(("http://", "https://")):
            r = requests.get(img_url, timeout=(20, timeout_sec))
            if r.status_code == 200 and r.content:
                found.append((r.content, r.headers.get("Content-Type", "image/png"), False))
    return found


def decode_and_save_verified_png(raw_bytes: bytes, dest_png: pathlib.Path) -> tuple[str, list[int]]:
    """Verify genuine image bytes via Pillow and write an atomic valid PNG file."""
    try:
        with Image.open(io.BytesIO(raw_bytes)) as im_v:
            orig_fmt = (im_v.format or "UNKNOWN").upper()
            im_v.verify()
        with Image.open(io.BytesIO(raw_bytes)) as im:
            im.load()
            w, h = im.size
            if w <= 0 or h <= 0:
                raise ApiImageGenerationError(f"Decoded image has invalid dimensions: {w}x{h}", error_kind="INVALID_IMAGE")
            dest_png.parent.mkdir(parents=True, exist_ok=True)
            tmp_path = dest_png.with_suffix(".tmp.png")
            save_im = im if im.mode in ("RGB", "RGBA", "L") else im.convert("RGB")
            save_im.save(tmp_path, format="PNG", optimize=True)
            os.replace(tmp_path, dest_png)
        return orig_fmt, [w, h]
    except ApiImageGenerationError:
        raise
    except Exception as exc:
        raise ApiImageGenerationError(
            f"Decoded payload is not a valid image ({type(exc).__name__}: {exc})",
            error_kind="INVALID_IMAGE_BYTES",
        ) from exc


def load_approved_registry(registry_path: pathlib.Path) -> dict:
    if not registry_path.is_file():
        return {"approved_task_ids": [], "approved_paths": []}
    try:
        data = json.loads(registry_path.read_text(encoding="utf-8"))
        return {
            "approved_task_ids": list(data.get("approved_task_ids", [])),
            "approved_paths": [str(pathlib.Path(p).resolve()).lower() for p in data.get("approved_paths", [])],
        }
    except Exception:
        return {"approved_task_ids": [], "approved_paths": []}


def assert_not_protected(req: ImageGenRequest, registry_path: pathlib.Path) -> None:
    reg = load_approved_registry(registry_path)
    norm_out = str(req.output_path.resolve()).lower()
    if req.task_id in reg["approved_task_ids"] or norm_out in reg["approved_paths"]:
        raise ApprovedMasterProtectedError(
            f"Refused to overwrite human-approved art master: task_id={req.task_id}, path={req.output_path}"
        )
    if req.output_path.exists() and not req.overwrite_unapproved:
        raise FileExistsError(
            f"Output already exists (pass --overwrite-unapproved to replace unapproved file): {req.output_path}"
        )


class _KeepAliveHTTPAdapter(HTTPAdapter):
    """HTTP/1.1 adapter enabling OS-level TCP keepalive for long-running 4K image requests."""

    def init_poolmanager(self, *args, **kwargs):
        sock_opts = list(HTTPConnection.default_socket_options) + [
            (socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1),
        ]
        if hasattr(socket, "TCP_KEEPIDLE"):
            sock_opts.append((socket.IPPROTO_TCP, socket.TCP_KEEPIDLE, 20))
        if hasattr(socket, "TCP_KEEPINTVL"):
            sock_opts.append((socket.IPPROTO_TCP, socket.TCP_KEEPINTVL, 10))
        if hasattr(socket, "TCP_KEEPCNT"):
            sock_opts.append((socket.IPPROTO_TCP, socket.TCP_KEEPCNT, 6))
        kwargs["socket_options"] = sock_opts
        return super().init_poolmanager(*args, **kwargs)


def _default_requests_post(url: str, headers: dict, payload_bytes: bytes, timeout_sec: int) -> HttpResponse:
    req_headers = dict(headers)
    req_headers.setdefault("Accept", "application/json")
    req_headers.setdefault("Connection", "keep-alive")
    req_headers.setdefault("User-Agent", "CathedralBenchmarkV5/1.0 (requests)")
    sess = requests.Session()
    sess.mount("https://", _KeepAliveHTTPAdapter(max_retries=0))
    sess.mount("http://", _KeepAliveHTTPAdapter(max_retries=0))
    try:
        r = sess.post(url, data=payload_bytes, headers=req_headers, timeout=(20, timeout_sec))
        return HttpResponse(status_code=int(r.status_code), body=r.content, headers=dict(r.headers))
    except requests.exceptions.Timeout as te:
        raise TimeoutError(f"Client read/connect timeout after {timeout_sec}s") from te
    finally:
        sess.close()


def _sanitize_error_snippet(body: bytes, secret: str) -> str:
    txt = body[:800].decode("utf-8", errors="replace")
    if secret and secret in txt:
        txt = txt.replace(secret, "[REDACTED]")
    return txt.strip()


class ApiyiImageAdapter:
    """Clean Architecture adapter for APIYI image models (Gemini generateContent & OpenAI Images API)."""

    def __init__(
        self,
        endpoint: Optional[str] = None,
        model: str = DEFAULT_MODEL,
        provider: str = DEFAULT_PROVIDER,
        protocol: str = "auto",
        approved_registry_path: pathlib.Path = DEFAULT_APPROVED_REGISTRY,
        max_retries_429_503: int = 3,
        base_backoff_sec: float = 15.0,
        http_post: Optional[Callable[[str, dict, bytes, int], HttpResponse]] = None,
        sleep_fn: Callable[[float], None] = time.sleep,
        env_getter: Callable[[str], Optional[str]] = os.environ.get,
    ):
        self.model = model
        self.provider = provider
        if protocol == "auto":
            self.protocol = "openai_images" if model.lower().startswith(("gpt-image", "dall-e")) else "gemini"
        else:
            self.protocol = protocol
        if endpoint:
            self.endpoint = endpoint
        elif self.protocol == "openai_images":
            self.endpoint = DEFAULT_OPENAI_IMAGES_ENDPOINT
        else:
            self.endpoint = f"https://api.apiyi.com/v1beta/models/{model}:generateContent"
        self.approved_registry_path = approved_registry_path
        self.max_retries_429_503 = max_retries_429_503
        self.base_backoff_sec = base_backoff_sec
        self._http_post = http_post or _default_requests_post
        self._sleep = sleep_fn
        self._env_getter = env_getter

    def _require_api_key(self) -> str:
        key = (self._env_getter("APIYI_API_KEY") or "").strip()
        if not key:
            raise MissingApiKeyError(
                "Environment variable APIYI_API_KEY is not set. "
                "Provide it strictly via runtime environment (never hardcode or commit)."
            )
        return key

    def build_payload(self, req: ImageGenRequest) -> tuple[dict, list[dict]]:
        if self.protocol == "openai_images":
            if req.reference_images:
                raise NotImplementedError("Reference images for openai_images require /v1/images/edits multipart (not yet invoked).")
            payload = {
                "model": self.model,
                "prompt": req.prompt,
                "size": req.openai_size,
                "quality": req.openai_quality,
                "output_format": req.openai_output_format,
            }
            if req.openai_background:
                payload["background"] = req.openai_background
            return payload, []

        parts: list[dict] = []
        ref_audits: list[dict] = []
        for ref_p in req.reference_images:
            part, audit = encode_local_reference_image(ref_p)
            parts.append(part)
            ref_audits.append(audit)
        parts.append({"text": req.prompt})

        size_upper = req.image_size.strip().upper()
        payload = {
            "contents": [
                {
                    "role": "user",
                    "parts": parts,
                }
            ],
            "generationConfig": {
                "responseModalities": list(req.response_modalities),
                "imageConfig": {
                    "aspectRatio": req.aspect_ratio,
                    "imageSize": size_upper,
                },
            },
        }
        return payload, ref_audits

    def generate(self, req: ImageGenRequest) -> ImageGenResult:
        # 1. Enforce approved-master protection BEFORE making any paid API call!
        assert_not_protected(req, self.approved_registry_path)

        # 2. Read runtime API key ONLY from environment
        api_key = self._require_api_key()
        payload, ref_audits = self.build_payload(req)
        payload_bytes = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }

        est_cost = float(ESTIMATED_COST_USD_BY_SIZE.get(req.image_size.strip().upper(), 0.24))
        meta_path = req.output_path.with_name(req.output_path.stem + "_apiyi_meta.json")
        meta_path.parent.mkdir(parents=True, exist_ok=True)

        t0 = time.monotonic()
        attempts = 0
        last_status: Optional[int] = None
        last_error_text = ""

        def write_meta(status_str: str, http_code: Optional[int], **extra) -> None:
            record = {
                "provider": self.provider,
                "model": self.model,
                "protocol": self.protocol,
                "endpoint": self.endpoint,
                "task_id": req.task_id,
                "status": status_str,
                "http_status": http_code,
                "attempts": attempts,
                "read_timeout_sec": req.read_timeout_sec,
                "prompt": req.prompt,
                "prompt_sha256": sha256_bytes(req.prompt.encode("utf-8")),
                "reference_images": ref_audits,
                "elapsed_sec": round(time.monotonic() - t0, 3),
                "estimated_cost_usd_ref": est_cost if (status_str == "SUCCESS" and self.protocol == "gemini") else None,
                "cost_note": "See usage_metadata & APIYI dashboard for exact token-based billing.",
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            }
            if self.protocol == "openai_images":
                record["requested_params"] = {
                    "size": req.openai_size,
                    "quality": req.openai_quality,
                    "output_format": req.openai_output_format,
                    "background": req.openai_background or "auto",
                }
            else:
                record["requested_params"] = {
                    "aspect_ratio": req.aspect_ratio,
                    "image_size": req.image_size.strip().upper(),
                    "response_modalities": list(req.response_modalities),
                }
            record.update(extra)
            # Final safety defense: assert API key is never present in serialized metadata!
            serialized = json.dumps(record, indent=2, ensure_ascii=False)
            if api_key in serialized:
                raise RuntimeError("SECURITY VIOLATION: API key leaked into metadata!")
            meta_path.write_text(serialized, encoding="utf-8")

        while True:
            attempts += 1
            try:
                resp = self._http_post(self.endpoint, headers, payload_bytes, req.read_timeout_sec)
            except (TimeoutError, socket.timeout) as te:
                # CRITICAL REQUIREMENT #9: NEVER blindly retry client read timeout to avoid double billing!
                write_meta(
                    "FAILED_CLIENT_TIMEOUT_NO_RETRY",
                    None,
                    error=f"Client read timeout ({req.read_timeout_sec}s) — NOT retried to prevent duplicate billing: {te}",
                )
                raise ApiImageGenerationError(
                    f"Client read timeout after {req.read_timeout_sec}s (NOT retried to avoid duplicate billing).",
                    status_code=None,
                    error_kind="CLIENT_TIMEOUT_NO_RETRY",
                ) from te
            except Exception as exc:
                msg = str(exc).replace(api_key, "[REDACTED]")
                write_meta("FAILED_NETWORK_ERROR", None, error=msg)
                raise ApiImageGenerationError(f"Network error during APIYI request: {msg}", error_kind="NETWORK_ERROR") from exc

            last_status = resp.status_code
            if resp.status_code in (429, 503):
                last_error_text = _sanitize_error_snippet(resp.body, api_key)
                if attempts <= self.max_retries_429_503:
                    delay = self.base_backoff_sec * (2 ** (attempts - 1))
                    print(
                        f"[APIYI] HTTP {resp.status_code} on attempt {attempts}/{self.max_retries_429_503 + 1}; "
                        f"backing off {delay:.1f}s...",
                        file=sys.stderr,
                    )
                    self._sleep(delay)
                    continue
                write_meta("FAILED_HTTP_RETRY_EXHAUSTED", resp.status_code, error=last_error_text)
                raise ApiImageGenerationError(
                    f"APIYI HTTP {resp.status_code} persisted after {attempts} attempts: {last_error_text}",
                    status_code=resp.status_code,
                    error_kind="HTTP_RETRY_EXHAUSTED",
                )

            if resp.status_code != 200:
                last_error_text = _sanitize_error_snippet(resp.body, api_key)
                write_meta("FAILED_HTTP_ERROR", resp.status_code, error=last_error_text)
                raise ApiImageGenerationError(
                    f"APIYI HTTP {resp.status_code}: {last_error_text}",
                    status_code=resp.status_code,
                    error_kind="HTTP_ERROR",
                )

            # HTTP 200 — parse JSON & extract ALL image parts across candidates[].content.parts[]
            try:
                resp_json = json.loads(resp.body.decode("utf-8"))
            except Exception as exc:
                snippet = _sanitize_error_snippet(resp.body, api_key)
                write_meta("FAILED_INVALID_JSON", 200, error=f"{exc}: {snippet}")
                raise ApiImageGenerationError(
                    f"APIYI returned HTTP 200 with invalid JSON: {exc}", status_code=200, error_kind="INVALID_JSON"
                ) from exc

            if self.protocol == "openai_images":
                img_parts = extract_openai_image_parts(resp_json, timeout_sec=min(180, req.read_timeout_sec))
                usage_meta = resp_json.get("usage")
            else:
                img_parts = extract_image_parts(resp_json)
                usage_meta = resp_json.get("usageMetadata")

            if not img_parts:
                # CRITICAL REQUIREMENT #10: HTTP 200 with no image MUST fail explicitly!
                text_parts = []
                for cand in resp_json.get("candidates", []) if isinstance(resp_json.get("candidates"), list) else []:
                    for p in cand.get("content", {}).get("parts", []) if isinstance(cand, dict) else []:
                        if isinstance(p, dict) and isinstance(p.get("text"), str):
                            text_parts.append(p["text"][:200])
                write_meta(
                    "FAILED_NO_IMAGE_IN_200",
                    200,
                    error="HTTP 200 returned without any valid image payload.",
                    returned_text_snippets=text_parts,
                    usage_metadata=usage_meta,
                )
                raise ApiImageGenerationError(
                    "APIYI returned HTTP 200 but contained NO valid image payload.",
                    status_code=200,
                    error_kind="NO_IMAGE_IN_200",
                )

            # Prefer the final non-thought image part; fall back to final image part if all marked thought
            non_thought = [it for it in img_parts if not it[2]]
            raw_bytes, orig_mime, _ = non_thought[-1] if non_thought else img_parts[-1]

            orig_fmt, actual_res = decode_and_save_verified_png(raw_bytes, req.output_path)
            elapsed = round(time.monotonic() - t0, 3)
            write_meta(
                "SUCCESS",
                200,
                protocol=self.protocol,
                saved_png_path=str(req.output_path).replace("\\", "/"),
                saved_png_sha256=sha256_file(req.output_path),
                original_mime_type=orig_mime,
                original_decoded_format=orig_fmt,
                actual_resolution=actual_res,
                extracted_image_part_count=len(img_parts),
                usage_metadata=usage_meta,
            )
            return ImageGenResult(
                task_id=req.task_id,
                status="SUCCESS",
                http_status=200,
                saved_png_path=str(req.output_path),
                actual_resolution=actual_res,
                elapsed_sec=elapsed,
                attempts=attempts,
                estimated_cost_usd=est_cost,
                metadata_path=str(meta_path),
            )

    def run_batch_serial(self, requests: list[ImageGenRequest], inter_request_delay_sec: float = 2.0) -> list[ImageGenResult]:
        """Execute multiple generation tasks strictly serially to avoid upstream bursts."""
        results: list[ImageGenResult] = []
        for idx, req in enumerate(requests):
            res = self.generate(req)
            results.append(res)
            if idx + 1 < len(requests) and inter_request_delay_sec > 0:
                self._sleep(inter_request_delay_sec)
        return results


def load_tasks_from_prompt_source(source_path: pathlib.Path) -> dict[str, dict]:
    """Load tasks from either `p0_art_master_prompts.json` or `p0_art_master_prompts.md`."""
    if not source_path.is_file():
        raise FileNotFoundError(f"Prompt source not found: {source_path}")
    text = source_path.read_text(encoding="utf-8")
    if source_path.suffix.lower() == ".json":
        data = json.loads(text)
        tasks: dict[str, dict] = {}
        for section_val in data.values():
            if isinstance(section_val, list):
                for item in section_val:
                    if isinstance(item, dict) and "id" in item and "prompt" in item:
                        tasks[item["id"]] = item
            elif isinstance(section_val, dict):
                for sub_val in section_val.values():
                    if isinstance(sub_val, list):
                        for item in sub_val:
                            if isinstance(item, dict) and "id" in item and "prompt" in item:
                                tasks[item["id"]] = item
        return tasks

    # Parse Markdown sections (supports both ## and ### headings, plus explicit backtick `task_id`!)
    tasks = {}
    sections = re.split(r"(?m)^#{2,3}\s+", text)[1:]
    for sec in sections:
        header_line = sec.splitlines()[0].strip()
        m_code = re.search(r"```(?:text)?\s*\n(.*?)\n```", sec, flags=re.DOTALL)
        if not m_code:
            continue
        prompt_str = m_code.group(1).strip()
        m_bt = re.search(r"`([a-zA-Z0-9_-]+)`", header_line)
        m_id = re.search(r"(Wall|Floor|Column|Altar)\s+(?:Candidate\s+)?([A-Z])", header_line, re.IGNORECASE)
        if m_bt:
            tid = m_bt.group(1)
        elif m_id:
            tid = f"{m_id.group(1).lower()}_{m_id.group(2).upper()}"
        else:
            tid = re.sub(r"[^a-zA-Z0-9]+", "_", header_line).strip("_").lower()[:40]
        tasks[tid] = {"id": tid, "title": header_line, "prompt": prompt_str, "aspect_ratio": "1:1"}
    return tasks


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="APIYI Gemini 3 Pro Image Adapter (Benchmark V5)")
    parser.add_argument("--prompt-source", type=pathlib.Path, help="Path to p0_art_master_prompts.json or .md")
    parser.add_argument("--task-id", type=str, help="Task ID to run from --prompt-source (e.g. v5_wall_cand_C_dressed or wall_C)")
    parser.add_argument("--prompt-file", type=pathlib.Path, help="Standalone plain-text prompt file")
    parser.add_argument("--prompt", type=str, help="Direct prompt string")
    parser.add_argument("--ref-image", type=pathlib.Path, action="append", default=[], help="Optional local reference image(s)")
    parser.add_argument("--output", type=pathlib.Path, required=True, help="Output PNG path")
    parser.add_argument("--model", type=str, default=DEFAULT_MODEL, help="Model ID (e.g. gemini-3-pro-image or gpt-image-2.6-sunburst)")
    parser.add_argument("--protocol", type=str, default="auto", choices=["auto", "gemini", "openai_images"])
    parser.add_argument("--aspect-ratio", type=str, default="1:1", help="Default 1:1 (Gemini)")
    parser.add_argument("--image-size", type=str, default="4K", help="Default 4K (Gemini)")
    parser.add_argument("--openai-size", type=str, default="1024x1024", help="Size for OpenAI Images API")
    parser.add_argument("--openai-quality", type=str, default="high", help="Quality for OpenAI Images API (medium/high/xhigh/max)")
    parser.add_argument("--openai-background", type=str, default=None, choices=["auto", "opaque", "transparent"], help="Optional background mode for OpenAI Images API")
    parser.add_argument("--timeout", type=int, default=600, help="Read timeout seconds (default 600s)")
    parser.add_argument("--overwrite-unapproved", action="store_true", help="Allow overwriting an unapproved existing file")
    args = parser.parse_args(argv)

    task_id = args.task_id or args.output.stem
    aspect = args.aspect_ratio
    if args.prompt_source:
        tasks = load_tasks_from_prompt_source(args.prompt_source)
        if not args.task_id or args.task_id not in tasks:
            avail = ", ".join(sorted(tasks.keys()))
            print(f"[ERROR] --task-id '{args.task_id}' not found in {args.prompt_source}. Available: {avail}", file=sys.stderr)
            return 2
        t = tasks[args.task_id]
        prompt = t["prompt"]
        aspect = args.aspect_ratio or t.get("aspect_ratio", "1:1")
    elif args.prompt_file:
        prompt = args.prompt_file.read_text(encoding="utf-8").strip()
    elif args.prompt:
        prompt = args.prompt.strip()
    else:
        print("[ERROR] Must supply --prompt-source + --task-id, --prompt-file, or --prompt", file=sys.stderr)
        return 2

    adapter = ApiyiImageAdapter(model=args.model, protocol=args.protocol)
    req = ImageGenRequest(
        task_id=task_id,
        prompt=prompt,
        output_path=args.output,
        reference_images=tuple(args.ref_image),
        aspect_ratio=aspect,
        image_size=args.image_size,
        openai_size=args.openai_size,
        openai_quality=args.openai_quality,
        openai_background=args.openai_background,
        read_timeout_sec=args.timeout,
        overwrite_unapproved=args.overwrite_unapproved,
    )
    res = adapter.generate(req)
    print(json.dumps({
        "task_id": res.task_id,
        "status": res.status,
        "http_status": res.http_status,
        "saved_png_path": res.saved_png_path,
        "actual_resolution": res.actual_resolution,
        "elapsed_sec": res.elapsed_sec,
        "attempts": res.attempts,
        "estimated_cost_usd_ref": res.estimated_cost_usd,
        "metadata_path": res.metadata_path,
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
