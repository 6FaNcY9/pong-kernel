import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import check_pins  # noqa: E402

SHA = "a" * 40
REPO = Path(__file__).resolve().parent.parent


def tree(files):
    d = Path(tempfile.mkdtemp())
    for name, text in files.items():
        p = d / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    return d


class CheckPins(unittest.TestCase):
    def test_tag_ref_rejected(self):
        d = tree({".github/actions/x/action.yml": "steps:\n  - uses: actions/checkout@v7\n"})
        p = check_pins.check(d)
        self.assertEqual(len(p), 1)
        self.assertIn(".github/actions/x/action.yml", p[0])
        self.assertIn("actions/checkout@v7", p[0])

    def test_sha_ref_ok(self):
        d = tree({".github/workflows/a.yml": f"steps:\n  - uses: actions/checkout@{SHA} # v7\n"})
        self.assertEqual(check_pins.check(d), [])

    def test_local_ref_ok(self):
        d = tree({".github/workflows/a.yml": "steps:\n  - uses: ./.github/actions/foo\n"})
        self.assertEqual(check_pins.check(d), [])

    def test_secret_ref_rejected(self):
        bad = tree({".github/workflows/a.yml": "env:\n  T: ${{ secrets.TELEGRAM_TOKEN }}\n"})
        ok = tree({".github/workflows/a.yml": "env:\n  T: ${{ secrets.GITHUB_TOKEN }}\n"})
        self.assertEqual(len(check_pins.check(bad)), 1)
        self.assertEqual(check_pins.check(ok), [])

    def test_secret_files_rejected(self):
        d = tree({"keybox.xml": "x", "a/cert.pem": "x", "b/boot_key": "x"})
        self.assertEqual(len(check_pins.check(d)), 3)

    def test_branch_pin_rejected(self):
        d = tree({".github/workflows/pong.yml": f"with:\n  root_commit: main\n  susfs_commit: {SHA}\n"})
        p = check_pins.check(d)
        self.assertEqual(len(p), 1)
        self.assertIn("root_commit", p[0])

    def test_pong_workflow_pins(self):
        text = (REPO / ".github/workflows/pong.yml").read_text()
        for pin in ("3048ad8f707e6b72bb9f49da910a1a8e703f085a", "6f9968f20f0afa11a21f40ed159262c3b3881c73",
                    "3c8e224d3ff47da40d223bd6c9cd2957a97ed208", "b261b9ed5404280df2fe545f0d7dc07d5852290e",
                    "0595f961392fe755ef0da6dacc592064d41cc3a7", "e1e9dce98430c5c6f231f7094a8c7f4ecaf50948",
                    "48d9fdea643bcb41d204541400e9d8656b97a54f"):
            self.assertIn(pin, text)
        for line in ("config_file: .github/config/android12-5.10.json", "os_patch_level: lts",
                     "root_flavor: bakasu", "brand_name: Wild", "page_size: 4k",
                     "keep_kmi: false", "allow_version_mismatch: false"):
            self.assertIn(line, text)
        import json
        rows = [r for r in json.loads((REPO / ".github/config/android12-5.10.json").read_text())["include"]
                if r.get("date") == "lts"]
        self.assertEqual(rows, [{"sublevel": "X", "date": "lts"}])   # exactly one target: android12-5.10-lts
        on = text.split("\non:", 1)[1].split("\njobs:", 1)[0]
        self.assertIn("workflow_dispatch", on)
        for trigger in ("push", "schedule", "pull_request", "workflow_run"):
            self.assertNotIn(trigger, on)
        self.assertEqual([p for p in check_pins.check(REPO) if "pong.yml" in p], [])

    def test_bbg_is_pinned_end_to_end(self):
        # BBG is in pong.yml's feature_set; upstream piped setup.sh from main into bash
        action = (REPO / ".github/actions/bbg/action.yml").read_text()
        self.assertNotIn("/main/setup.sh", action)
        self.assertIn("${{ inputs.commit }}/setup.sh", action)
        self.assertIn('rev-parse HEAD)" = "${{ inputs.commit }}"', action)
        build = (REPO / ".github/workflows/build.yml").read_text()
        self.assertIn("commit: ${{ inputs.bbg_commit }}", build)
        prepare = (REPO / ".github/workflows/prepare.yml").read_text()
        self.assertIn("bbg_commit: ${{ inputs.bbg_commit }}", prepare)

    def test_stock_config_is_committed(self):
        # stock-config/action.yml prefers config/stock_defconfig over a live download from AOSP main;
        # it is the config the kernel shows in /proc/config.gz (no KSU lines), not the build's real one
        cfg = (REPO / "config/stock_defconfig").read_text()
        self.assertIn("CONFIG_LOCALVERSION_AUTO=y", cfg)
        self.assertNotIn("CONFIG_KSU", cfg)
        self.assertGreater(len(cfg.splitlines()), 5000)

    def test_build_token_cannot_write(self):
        # remote scripts run inside the build; its token must not be able to push to this public repo
        for wf in ("pong.yml", "build.yml"):
            head = (REPO / ".github/workflows" / wf).read_text().split("\njobs:", 1)[0]
            self.assertIn("contents: read", head, wf)
            self.assertNotIn(": write", head, wf)

    def test_kernel_source_is_pinned(self):
        # the android12-5.10-lts branch keeps moving; build exactly 5.10.276 at this commit
        self.assertIn("common_commit: 5d61024e7d2e8ef69dfa5406dd20dc91c28b7f95",
                      (REPO / ".github/workflows/pong.yml").read_text())
        dl = (REPO / ".github/actions/download-kernel/action.yml").read_text()
        self.assertIn('[ "$(git -C common rev-parse HEAD)" = "${{ inputs.common_commit }}" ]', dl)
        self.assertIn("common_commit: ${{ inputs.common_commit }}", (REPO / ".github/workflows/build.yml").read_text())
        self.assertIn("common_commit: ${{ inputs.common_commit }}", (REPO / ".github/workflows/prepare.yml").read_text())

    def test_abi_gate_and_config_checks_stay_on(self):
        build = (REPO / ".github/workflows/build.yml").read_text()
        for action in ("abi-gate", "verify-fragment"):
            step = build.split(f"uses: ./.github/actions/{action}\n")
            self.assertEqual(len(step), 2, action)
            header = step[0].rsplit("- name:", 1)[1]
            self.assertNotIn("if:", header, action)
            self.assertNotIn("continue-on-error", header, action)
        self.assertNotIn("continue-on-error", build)
        susfs = (REPO / ".github/actions/susfs-config/enable-susfs-kernel-configs.fragment").read_text()
        self.assertIn("CONFIG_KSU_SUSFS_HIDE_KSU_SUSFS_SYMBOLS=y\n", susfs)
        self.assertIn("CONFIG_USB_CONFIGFS_F_HID=y\n", (REPO / ".github/fragments/hid-gadget.fragment").read_text())
        self.assertIn("+HID", (REPO / ".github/workflows/pong.yml").read_text())


if __name__ == "__main__":
    unittest.main()
