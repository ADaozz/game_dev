"""TDD Unit Tests for APIYI Gemini 3 Pro Image Adapter (tools/v5/apiyi_image_adapter.py)."""
from __future__ import annotations

import base64
import io
import json
import pathlib
import tempfile
import unittest

from PIL import Image

import sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from apiyi_image_adapter import (  # noqa: E402
    ApiImageGenerationError,
    ApiyiImageAdapter,
    ApprovedMasterProtectedError,
    HttpResponse,
    ImageGenRequest,
    MissingApiKeyError,
    load_tasks_from_prompt_source,
)


def make_jpeg_b64(w: int = 32, h: int = 32, color=(120, 115, 108)) -> str:
    buf = io.BytesIO()
    Image.new("RGB", (w, h), color).save(buf, format="JPEG", quality=92)
    return base64.b64encode(buf.getvalue()).decode("ascii")


class TestApiyiImageAdapter(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.tdir = pathlib.Path(self.tmp.name)
        self.reg_path = self.tdir / "approved_masters.json"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_missing_api_key_raises(self):
        adapter = ApiyiImageAdapter(
            approved_registry_path=self.reg_path,
            env_getter=lambda _k: None,
        )
        req = ImageGenRequest(task_id="t1", prompt="test", output_path=self.tdir / "out.png")
        with self.assertRaises(MissingApiKeyError):
            adapter.generate(req)

    def test_traverses_non_zero_part_and_saves_verified_png_without_leaking_key(self):
        secret = "sk-UNITTEST-SUPER-SECRET-KEY-DO-NOT-LEAK"
        ref_img = self.tdir / "ref.png"
        Image.new("RGB", (16, 16), (90, 95, 100)).save(ref_img)

        seen_payloads = []
        seen_headers = []

        def fake_post(url, headers, payload_bytes, timeout):
            seen_headers.append(headers)
            seen_payloads.append(json.loads(payload_bytes.decode("utf-8")))
            body = json.dumps({
                "candidates": [{
                    "content": {
                        "parts": [
                            {"text": "Thought note before image"},
                            {"inlineData": {"mimeType": "image/jpeg", "data": make_jpeg_b64(64, 48)}, "thought": True},
                            {"inlineData": {"mimeType": "image/jpeg", "data": make_jpeg_b64(128, 128)}},
                        ]
                    }
                }],
                "usageMetadata": {"promptTokenCount": 120, "candidatesTokenCount": 2000},
            }).encode("utf-8")
            return HttpResponse(status_code=200, body=body)

        adapter = ApiyiImageAdapter(
            approved_registry_path=self.reg_path,
            http_post=fake_post,
            env_getter=lambda k: secret if k == "APIYI_API_KEY" else None,
        )
        out_png = self.tdir / "wall_c.png"
        req = ImageGenRequest(
            task_id="v5_wall_cand_C_dressed",
            prompt="hand-crafted limestone wall",
            output_path=out_png,
            reference_images=(ref_img,),
            aspect_ratio="1:1",
            image_size="4K",
        )
        res = adapter.generate(req)
        self.assertEqual(res.status, "SUCCESS")
        self.assertEqual(res.actual_resolution, [128, 128])
        self.assertTrue(out_png.is_file())
        with Image.open(out_png) as im:
            self.assertEqual(im.format, "PNG")
            self.assertEqual(im.size, (128, 128))

        # Check request structure: Bearer header, inlineData ref image, imageConfig 4K & 1:1
        self.assertEqual(seen_headers[0]["Authorization"], f"Bearer {secret}")
        p0 = seen_payloads[0]
        self.assertEqual(p0["generationConfig"]["responseModalities"], ["IMAGE"])
        self.assertEqual(p0["generationConfig"]["imageConfig"], {"aspectRatio": "1:1", "imageSize": "4K"})
        self.assertIn("inlineData", p0["contents"][0]["parts"][0])

        # Verify ZERO credential leakage in metadata file
        meta_text = pathlib.Path(res.metadata_path).read_text(encoding="utf-8")
        self.assertNotIn(secret, meta_text)
        meta = json.loads(meta_text)
        self.assertEqual(meta["actual_resolution"], [128, 128])
        self.assertEqual(len(meta["reference_images"]), 1)
        self.assertEqual(len(meta["reference_images"][0]["sha256"]), 64)

    def test_http_200_without_image_must_fail(self):
        def fake_post(url, headers, payload_bytes, timeout):
            body = json.dumps({"candidates": [{"content": {"parts": [{"text": "Sorry cannot draw"}]}}]}).encode("utf-8")
            return HttpResponse(status_code=200, body=body)

        adapter = ApiyiImageAdapter(
            approved_registry_path=self.reg_path,
            http_post=fake_post,
            env_getter=lambda k: "sk-test" if k == "APIYI_API_KEY" else None,
        )
        out_png = self.tdir / "no_img.png"
        with self.assertRaises(ApiImageGenerationError) as ctx:
            adapter.generate(ImageGenRequest(task_id="t2", prompt="x", output_path=out_png))
        self.assertEqual(ctx.exception.error_kind, "NO_IMAGE_IN_200")
        self.assertFalse(out_png.exists())

    def test_client_timeout_never_retries(self):
        calls = {"n": 0}

        def fake_post(url, headers, payload_bytes, timeout):
            calls["n"] += 1
            raise TimeoutError("Read timed out")

        adapter = ApiyiImageAdapter(
            approved_registry_path=self.reg_path,
            http_post=fake_post,
            sleep_fn=lambda _s: None,
            env_getter=lambda k: "sk-test" if k == "APIYI_API_KEY" else None,
        )
        with self.assertRaises(ApiImageGenerationError) as ctx:
            adapter.generate(ImageGenRequest(task_id="t3", prompt="x", output_path=self.tdir / "to.png"))
        self.assertEqual(ctx.exception.error_kind, "CLIENT_TIMEOUT_NO_RETRY")
        self.assertEqual(calls["n"], 1)

    def test_429_and_503_retry_with_exponential_backoff(self):
        calls = {"n": 0}
        sleeps = []

        def fake_post(url, headers, payload_bytes, timeout):
            calls["n"] += 1
            if calls["n"] == 1:
                return HttpResponse(status_code=429, body=b'{"error":"rate limit"}')
            if calls["n"] == 2:
                return HttpResponse(status_code=503, body=b'{"error":"busy"}')
            body = json.dumps({
                "candidates": [{"content": {"parts": [{"inlineData": {"mimeType": "image/jpeg", "data": make_jpeg_b64(64, 64)}}]}}]
            }).encode("utf-8")
            return HttpResponse(status_code=200, body=body)

        adapter = ApiyiImageAdapter(
            approved_registry_path=self.reg_path,
            http_post=fake_post,
            base_backoff_sec=5.0,
            sleep_fn=lambda s: sleeps.append(s),
            env_getter=lambda k: "sk-test" if k == "APIYI_API_KEY" else None,
        )
        res = adapter.generate(ImageGenRequest(task_id="t4", prompt="x", output_path=self.tdir / "ok.png"))
        self.assertEqual(res.attempts, 3)
        self.assertEqual(sleeps, [5.0, 10.0])

    def test_approved_master_cannot_be_overwritten(self):
        out_png = self.tdir / "approved.png"
        Image.new("RGB", (16, 16), (1, 2, 3)).save(out_png)
        self.reg_path.write_text(json.dumps({"approved_task_ids": ["v5_wall_cand_C_dressed"], "approved_paths": []}), encoding="utf-8")

        adapter = ApiyiImageAdapter(
            approved_registry_path=self.reg_path,
            env_getter=lambda k: "sk-test" if k == "APIYI_API_KEY" else None,
        )
        with self.assertRaises(ApprovedMasterProtectedError):
            adapter.generate(
                ImageGenRequest(
                    task_id="v5_wall_cand_C_dressed",
                    prompt="x",
                    output_path=out_png,
                    overwrite_unapproved=True,
                )
            )

    def test_prompt_loader_supports_both_json_and_md(self):
        root = pathlib.Path(r"d:\GameDev\cathedral-demo\art_sources\benchmark_v5\params")
        t_json = load_tasks_from_prompt_source(root / "wave2_targeted_refinement_prompts.json")
        self.assertIn("v5_floor_B_v2_ceremonial", t_json)
        self.assertIn("v5_moss_atlas_1_colonies_base_plinth", t_json)

        t_md = load_tasks_from_prompt_source(root / "p0_art_master_prompts.md")
        self.assertIn("v5_floor_cand_B_ceremonial", t_md)
        self.assertIn("v5_wall_cand_A_sedimentary", t_md)

    def test_openai_images_protocol_sunburst_decodes_b64_and_fails_on_empty_200(self):
        seen_url = []
        seen_payload = []

        def fake_post(url, headers, payload_bytes, timeout):
            seen_url.append(url)
            seen_payload.append(json.loads(payload_bytes.decode("utf-8")))
            body = json.dumps({
                "data": [{"b64_json": make_jpeg_b64(96, 96)}],
                "usage": {"input_tokens": 200, "output_tokens": 1200},
            }).encode("utf-8")
            return HttpResponse(status_code=200, body=body)

        adapter = ApiyiImageAdapter(
            model="gpt-image-2.6-sunburst",
            approved_registry_path=self.reg_path,
            http_post=fake_post,
            env_getter=lambda k: "sk-sunburst-test" if k == "APIYI_API_KEY" else None,
        )
        self.assertEqual(adapter.protocol, "openai_images")
        out_png = self.tdir / "sunburst.png"
        res = adapter.generate(ImageGenRequest(task_id="sb1", prompt="moss", output_path=out_png, openai_background="transparent"))
        self.assertEqual(res.status, "SUCCESS")
        self.assertEqual(res.actual_resolution, [96, 96])
        self.assertTrue(seen_url[0].endswith("/v1/images/generations"))
        self.assertEqual(seen_payload[0]["model"], "gpt-image-2.6-sunburst")
        self.assertEqual(seen_payload[0]["background"], "transparent")

        # Empty data[] in 200 must fail
        adapter_empty = ApiyiImageAdapter(
            model="gpt-image-2.6-sunburst",
            approved_registry_path=self.reg_path,
            http_post=lambda u, h, p, t: HttpResponse(200, b'{"data":[]}'),
            env_getter=lambda k: "sk-sunburst-test" if k == "APIYI_API_KEY" else None,
        )
        with self.assertRaises(ApiImageGenerationError) as ctx:
            adapter_empty.generate(ImageGenRequest(task_id="sb2", prompt="stone", output_path=self.tdir / "sb2.png"))
        self.assertEqual(ctx.exception.error_kind, "NO_IMAGE_IN_200")


if __name__ == "__main__":
    unittest.main()
