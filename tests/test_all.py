"""Offline tests: `python3 -m unittest -v tests.test_all` (no network, no API keys)."""
import json
import pathlib
import shutil
import sys
import unittest
import urllib.error
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from hgs import llm, stages  # noqa: E402
from hgs.core import Store, fetch, load_config, _merge  # noqa: E402
from hgs.validate import check_physics, check_math, check_atlas, norm_title  # noqa: E402


def test_cfg(tag):
    cfg = load_config(str(ROOT / "config" / "config.example.toml"))
    return _merge(cfg, {"project": {"data_dir": f"data/_test_{tag}", "catalogue_dir": f"data/_test_{tag}/catalogue"},
                        "llm": {"grunt_provider": "fake", "review_provider": "fake"},
                        "solve": {"use_docker": "false", "timeout_s": 120}})


class TestValidate(unittest.TestCase):
    def test_seed_catalogue_passes(self):
        cfg = load_config(str(ROOT / "config" / "config.example.toml"))
        recs = stages.catalogue_records(cfg)
        self.assertGreaterEqual(len(recs), 15)
        for r in recs:
            kind = stages.SHELF_KIND.get(r["_shelf"])
            if kind:
                clean = {k: v for k, v in r.items() if not k.startswith("_")}
                errs, _ = {"physics": check_physics, "math": check_math, "atlas": check_atlas}[kind](
                    clean, pathlib.Path(r["_file"]).name)
                self.assertEqual(errs, [], r["_file"])

    def test_rejects_bad_records(self):
        good = json.loads((ROOT / "catalogue/open/physics/ocn-square-lattice-critical-energy-constant.json").read_text())
        bad = dict(good, verify="lean")  # quantity no longer allowed
        self.assertTrue(any("quantity" in e for e in check_physics(bad)[0]))
        bad = dict(good, fields=["Hydrology"])
        self.assertTrue(any("fields" in e for e in check_physics(bad)[0]))
        bad = dict(good, statement="<script>x</script>" + good["statement"])
        self.assertTrue(any("HTML" in e for e in check_physics(bad)[0]))
        bad = dict(good, references=["http://insecure.example.com"])
        self.assertTrue(any("references" in e for e in check_physics(bad)[0]))
        self.assertTrue(any("placeholder" in w for w in check_physics(dict(good, proposer="YOUR-GITHUB-LOGIN"))[1]))
        good_m = json.loads((ROOT / "catalogue/open/math/scheidegger-river-network-horton-tokunaga-ratios.json").read_text())
        self.assertEqual(check_math(good_m)[0], [])
        self.assertTrue(any("fields" in e for e in check_math(dict(good_m, fields=["Hydrology"]))[0]))

    def test_atlas_refuses_pipeline_talk_and_odd_years(self):
        good = json.loads((ROOT / "catalogue/atlas/nash-cascade-is-gamma-distribution.json").read_text())
        self.assertEqual(check_atlas(good)[0], [])
        self.assertTrue(check_atlas(dict(good, years=[1957]))[0])
        self.assertTrue(check_atlas(dict(good, mapping="The item gives no explicit dictionary. " + good["mapping"]))[0])

    def test_norm_title_matches_upstream_rule(self):
        self.assertEqual(norm_title("The Conjecture of a River"), "")  # under 8 characters: no key
        self.assertEqual(norm_title("On the Horton law of the Scheidegger network"), "hortonlawscheideggernetwork")

    def test_parity_with_real_left_to_solve_files(self):
        """If the Left to Solve repo is cloned, every physics and math-proposal file must pass our port."""
        lts = [ROOT / "data" / "lts", pathlib.Path("/home/claude/ext/open-math-agents")]
        d = next((p for p in lts if (p / "content/physics/problems").exists()), None)
        if d is None:
            self.skipTest("Left to Solve repo not cloned (run hgs sync-lts)")
        files = sorted((d / "content/physics/problems").glob("*.json"))
        fails = [(f.name, check_physics(json.loads(f.read_text()), f.name)[0]) for f in files]
        fails = [x for x in fails if x[1]]
        self.assertEqual(fails, [], f"{len(fails)} of {len(files)} upstream physics files fail our port")
        mfiles = sorted((d / "content/proposals").glob("*.json"))
        mfails = [(f.name, check_math(json.loads(f.read_text()), f.name)[0]) for f in mfiles]
        mfails = [x for x in mfails if x[1]]
        self.assertEqual(mfails, [], f"{len(mfails)} of {len(mfiles)} upstream math proposals fail our port")


class TestSolve(unittest.TestCase):
    def setUp(self):
        self.cfg = test_cfg("solve")
        self.bench = ROOT / "catalogue/benchmarks/ocn-grid-min-energy"

    def test_benchmark_reproduces(self):
        code, out, err = stages.run_sandboxed(self.cfg, self.bench, ["4"])
        self.assertEqual(code, 0, err)
        res = stages.check_certified(self.bench, out)
        self.assertTrue(res["ok"], res)

    def test_tampered_claim_fails_and_floats_refused(self):
        tmp = ROOT / "data/_test_solve/bench"
        shutil.rmtree(tmp, ignore_errors=True)
        shutil.copytree(self.bench, tmp)
        (tmp / "claim.json").write_text(json.dumps({"interval": ["24.31", "25"]}))
        code, out, _ = stages.run_sandboxed(self.cfg, tmp, ["3"])
        self.assertFalse(stages.check_certified(tmp, out)["ok"])
        with self.assertRaises(ValueError):
            stages._frac(24.3)

    def test_annealing_never_beats_exact(self):
        sys.path.insert(0, str(self.bench))
        import run  # noqa: E402
        lo_exact, _, _ = run.exact(4)
        _, hi_anneal = run.anneal(4, steps=20000)
        self.assertGreaterEqual(hi_anneal, lo_exact)

    def tearDown(self):
        shutil.rmtree(ROOT / "data/_test_solve", ignore_errors=True)


class TestPipelineOffline(unittest.TestCase):
    def test_find_review_formalise_publish(self):
        cfg = test_cfg("pipe")
        shutil.rmtree(ROOT / cfg["project"]["data_dir"], ignore_errors=True)
        store = Store(cfg)
        store.upsert_doc({"doc_id": "fixture:1", "source": "fixture", "url": "https://arxiv.org/abs/cond-mat/9808244",
                          "title": "Unified view of scaling laws for river networks",
                          "abstract": "For Scheidegger's model there are no analytic results for the Tokunaga ratio.",
                          "year": 1999})
        store.upsert_doc({"doc_id": "fixture:2", "source": "fixture", "url": "https://example.org/x",
                          "title": "Cooking with lentils", "abstract": "No hydrology here.", "year": 2020})
        self.assertEqual(stages.find(cfg, store, 10), 1)
        self.assertEqual(stages.review(cfg, store, 10, offline=True), 1)
        self.assertEqual(stages.formalise(cfg, store, 10), 1)
        f = ROOT / cfg["project"]["catalogue_dir"] / "open/math/toy-drainage-model-tokunaga-ratio.json"
        self.assertTrue(f.exists())
        self.assertEqual(json.loads(f.read_text())["proposer"], cfg["github"]["login"])
        with mock.patch.object(stages, "ROOT", ROOT / cfg["project"]["data_dir"]), mock.patch("hgs.index.write_index"):
            item = store.items("formalised")[0]
            store.put_item(item["id"], item["doc_id"], "formalised", item["shelf"], item["title"], item["data"] | {
                "file": "catalogue/open/math/toy-drainage-model-tokunaga-ratio.json",
                "review": {"openness": "unclear", "recency_queries": ["tokunaga ratio proof"]}})
            stages.publish(_merge(cfg, {"project": {"data_dir": ".", "catalogue_dir": "catalogue"}}), store, git=False)
        packet = (ROOT / cfg["project"]["data_dir"] / "submissions/lts/toy-drainage-model-tokunaga-ratio.md").read_text()
        self.assertIn("Openness: unclear", packet)
        self.assertIn("- tokunaga ratio proof", packet)
        # second run is idempotent: nothing new found
        self.assertEqual(stages.find(cfg, store, 10), 0)
        shutil.rmtree(ROOT / cfg["project"]["data_dir"], ignore_errors=True)


class TestFailureHandling(unittest.TestCase):
    """Each of these broke, or would have silently corrupted state, before the first live run."""

    def setUp(self):
        self.cfg = _merge(test_cfg("fail"), {"http": {"min_interval_s": 0}})
        self.clean()
        self.store = Store(self.cfg)
        self.addCleanup(self.clean)

    def clean(self):
        shutil.rmtree(ROOT / "data/_test_fail", ignore_errors=True)

    def llm(self, **kw):
        m = mock.patch.object(stages.llm, "call", **kw)
        self.addCleanup(m.stop)
        return m.start()

    def doc(self, i):
        self.store.upsert_doc({"doc_id": f"d{i}", "source": "x", "url": "https://example.org", "title": f"River {i}",
                               "abstract": "It remains open whether the law holds.", "year": 2000})

    def test_http_error_is_never_cached_as_success(self):
        err = urllib.error.HTTPError("https://example.org/x", 404, "gone", {}, None)
        with mock.patch("urllib.request.urlopen", side_effect=err):
            for _ in range(2):
                with self.assertRaises(RuntimeError):
                    fetch(self.cfg, self.store, "https://example.org/x", "t")

    def test_find_retries_documents_after_llm_failure(self):
        for i in range(5):
            self.doc(i)
        call = self.llm(side_effect=RuntimeError("HTTP 429"))
        self.assertEqual(stages.find(self.cfg, self.store, 10), 0)
        self.assertEqual(call.call_count, 3)  # gives up after three failures in a row
        self.assertEqual(len(self.store.docs_without_items(10)), 5)

    def test_failed_later_work_search_blocks_the_verdict(self):
        self.store.put_item("i", "d", "found", "", "Some unique river title", {"candidate": {}, "doc": {"year": 2000}})
        call = self.llm(return_value={"shelf": "open-math"})
        with mock.patch.object(stages, "fetch", side_effect=RuntimeError("HTTP 503")):
            self.assertEqual(stages.review(self.cfg, self.store, 10), 0)
        call.assert_not_called()
        self.assertEqual(len(self.store.items("found")), 1)

    def test_declined_record_is_parked(self):
        self.store.put_item("i", "d", "reviewed", "open-math", "T", {"candidate": {}})
        self.store.upsert_doc({"doc_id": "d", "source": "x", "url": "u", "title": "T", "abstract": "FULL ABSTRACT"})
        call = self.llm(return_value={"record": None, "reason": "too vague"})
        self.assertEqual(stages.formalise(self.cfg, self.store, 10), 0)
        self.assertEqual(self.store.items("parked")[0]["data"]["reason"], "too vague")
        self.assertIn("FULL ABSTRACT", call.call_args.args[4])

    def test_claude_cli_is_isolated_and_logs_true_cost(self):
        cfg = _merge(self.cfg, {"llm": {"review_provider": "claude-cli"}})
        reply = mock.Mock(returncode=0, stdout=json.dumps({"result": '{"a": 1}', "total_cost_usd": 0.5, "usage": {
            "input_tokens": 2, "cache_creation_input_tokens": 3000, "output_tokens": 10}}))
        with mock.patch.object(llm.shutil, "which", return_value="/bin/claude"), \
                mock.patch.object(llm.subprocess, "run", return_value=reply) as run:
            self.assertEqual(llm.call(cfg, self.store, "review", "review", "x"), {"a": 1})
        cmd = run.call_args.args[0]
        self.assertEqual(cmd[cmd.index("--tools") + 1], "")
        self.assertIn("--safe-mode", cmd)
        self.assertAlmostEqual(self.store.spend_today(), 0.5)


if __name__ == "__main__":
    unittest.main()
