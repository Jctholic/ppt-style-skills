from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HOME = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HOME/"scripts"))
import plan


def example(name):
    return plan.read(HOME/"examples"/(name+".json"))


def block(b, name):
    return next(x for x in plan.build(b)["sections"] if x["key"] == name)


def skill(b, name):
    return block(b,name)["selection"]["id"]


class Planner(unittest.TestCase):
    def test_examples(self):
        for name, count in zip(("startup-pitch","saas-demo","ted-talk","academic","executive"),(13,9,6,6,5)):
            b = example(name)
            p = plan.build(b)
            self.assertTrue(p["example"])
            self.assertEqual(p["slides"],count)
            self.assertTrue(all(not r["gaps"] for r in p["sections"]))
            self.assertEqual(sum(r["seconds"] for r in p["sections"]), b["seconds"])
            self.assertEqual([i for r in p["sections"] for i in range(r["pages"][0],r["pages"][1]+1)],
                             list(range(1,count+1)))
            sample = HOME.parent/"examples"/"muse"/(name+".md")
            if sample.exists():
                self.assertEqual(sample.read_text(encoding="utf-8"),plan.storyboard(p))
            for r in p["sections"]:
                self.assertTrue(set(r["refs"]) <= set(b["sources"]))

    def test_catalog(self):
        self.assertEqual(len(plan.CATALOG),len(plan.INDEX))
        self.assertEqual(len(plan.INDEX),170)
        self.assertEqual(len(plan.ROUTES),len(plan.RULES))
        self.assertEqual(len(plan.RULES),15)
        for key,r in plan.RULES.items():
            entry = plan.INDEX[key]
            self.assertEqual(len(entry["decks"]),1)
            self.assertEqual(entry["decks"][0]["links"],bool(r["links"]))
            if r["method"] != "manual":
                self.assertTrue(entry["scripts"])
        for word in ("折扇","folding fan","ppt-folding-fan-morph"):
            self.assertIn("ppt-folding-fan-morph",[x["id"] for x in plan.search(word)])
        self.assertTrue(plan.search("spring","cover"))

    def test_routes_can_be_reached(self):
        for r in plan.ROUTES:
            b = example("ted-talk")
            custom = {"ascending-8":list(range(2000,2008)), "five-bases":["target"]*5,
                      "year-pair":example("executive")["sections"]["performance"]["facts"]["series"],
                      "five-percent":[0,1,25,78,99]}
            facts = {k:custom.get(v,v) for k,v in r["requires"].items()}
            b.update(mode="interactive",max_slides=20,seconds=900)
            b["sections"]["opening"].update(intent=r["intent"],facts=facts,prefer=r["id"])
            self.assertEqual(skill(b,"opening"),r["id"])

    def test_saas_links(self):
        b = example("saas-demo")
        flow = block(b,"walkthrough")["flow"]
        self.assertEqual(flow["entry"],3)
        self.assertEqual(flow["exits_to_add"],[[3,8]])
        self.assertEqual(flow["internal_links"],[[3,4],[4,3],[3,5],[5,3],[3,6],[6,3],[3,7],[7,3]])
        b["sections"]["walkthrough"].update(intent="agenda",facts={"items":5})
        row = block(b,"walkthrough")
        self.assertEqual(len(row["flow"]["internal_links"]),25)
        self.assertEqual(len(row["flow"]["exits_to_add"]),5)
        self.assertEqual(row["selection"]["method"],"partial")

    def test_delivery(self):
        for opt in [dict(mode="linear"),dict(allow_morph=False),dict(max_slides=8),
                    dict(motion_budget=0),dict(seconds=65)]:
            b = example("saas-demo")
            b.update(opt)
            self.assertIsNone(skill(b,"walkthrough"))
        for name in plan.SCENARIOS:
            b = example(name)
            b.update(mode="static")
            p = plan.build(b)
            self.assertEqual(p["motions"],0)
            self.assertEqual(p["slides"],len(p["sections"]))

    def test_hotspot_requires_fit(self):
        for opt in [dict(items=3),dict(images=2),dict(aligned=False),dict(aligned=1),dict(image_type="png")]:
            b = example("saas-demo")
            b["sections"]["walkthrough"]["facts"].update(opt)
            self.assertIsNone(skill(b,"walkthrough"))

    def test_speaker_changes_selection(self):
        b = example("academic")
        b.update(seconds=900,max_slides=13)
        b["sections"]["context"]["facts"]["panorama"] = True
        self.assertEqual(skill(b,"context"),"ppt-lakeside-light-trail-timeline")
        b["audience_type"]="learner"
        self.assertEqual(skill(b,"context"),"ppt-turntable-timeline")
        b["sections"]["context"]["facts"]["years"]=[2001]*8
        self.assertEqual(skill(b,"context"),"ppt-lakeside-light-trail-timeline")

    def test_numerical_constraints(self):
        b = example("executive")
        self.assertEqual(skill(b,"performance"),"ppt-native-cylinder-comparison")
        for opt in [dict(unit="USD"),dict(metric="profits"),dict(series={})]:
            b = example("executive")
            b["sections"]["performance"]["facts"].update(opt)
            self.assertIsNone(skill(b,"performance"))
        for opt in [dict(previous_year=2019),dict(current=[1,2,-1,3]),dict(previous=[1,2,3]),
                    dict(previous=[True]*4)]:
            b = example("executive")
            b["sections"]["performance"]["facts"]["series"].update(opt)
            self.assertIsNone(skill(b,"performance"))

    def test_rollover(self):
        b = example("executive")
        b["max_slides"]=10
        b["sections"]["performance"].update(intent="progress",facts={"denominators":["Q1","Q2","Q3","Q4","Year"]})
        facts = b["sections"]["performance"]["facts"]
        for values in [[1]*4,[1]*6,[100,1,1,1,1],[9.2]*5,[-1]*5]:
            facts["values"]=values
            self.assertIsNone(skill(b,"performance"))
            self.assertEqual(block(b,"performance")["facts"]["values"],values)
        facts["values"]=[0,5,21,79,99]
        self.assertEqual(skill(b,"performance"),"ppt-cylinder-reel-progress")
        del facts["denominators"]
        self.assertIsNone(skill(b,"performance"))

    def test_global_budget(self):
        b = example("startup-pitch")
        b["sections"]["team"]["priority"]=3
        b["max_slides"]=10
        self.assertIsNone(skill(b,"solution"))
        self.assertEqual(skill(b,"team"),"ppt-team-spotlight-scale-morph")
        b["max_slides"]=6
        with self.assertRaises(ValueError):
            plan.build(b)
        options = [[dict(score=25,pages=5)], [dict(score=17,pages=3)], [dict(score=18,pages=3)]]
        self.assertEqual([bool(x) for x in plan.choose(options,4,2)],[False,True,True])

    def test_missing_and_custom(self):
        b = example("ted-talk")
        b.update(language="zh",sections={},sources={})
        self.assertFalse(plan.build(b)["motions"])
        self.assertIn("待补",plan.storyboard(plan.build(b)))
        b.update(order=["custom"],sections={"custom":{"question":"先解决哪个问题？"}})
        self.assertEqual(block(b,"custom")["seconds"],b["seconds"])
        self.assertFalse(block(b,"custom")["takeaway"])
        b["sections"]["custom"]["refs"]=["missing"]
        with self.assertRaises(ValueError):
            plan.build(b)
        b.update(order=["opening"])
        with self.assertRaises(ValueError):
            plan.build(b)

    def test_validation(self):
        for opts in [dict(seconds=True),dict(language="jp"),dict(scenario="unknown"),
                     dict(order=["opening"]*2),dict(allow_morph="true"),dict(bogus=42)]:
            with self.assertRaises(ValueError):
                plan.build({**example("ted-talk"),**opts})
        b = example("ted-talk")
        b["sections"]["opening"]["prefer"]="ppt-dual-folding-fan"
        with self.assertRaises(ValueError):
            plan.build(b)

    def test_cli_guards(self):
        with tempfile.TemporaryDirectory() as d:
            def cli(verb):
                return subprocess.run([sys.executable,"-B","-S",str(HOME/"scripts/plan.py"),verb,
                                       str(HOME/"examples/saas-demo.json"),d],capture_output=True).returncode
            self.assertEqual(cli("plan"),0)
            self.assertEqual(cli("check"),0)
            self.assertNotEqual(cli("plan"),0)
            for path in ("plan.json","storyboard.md"):
                f=Path(d)/path
                old=f.read_bytes()
                f.write_bytes(b"edited")
                self.assertNotEqual(cli("check"),0)
                f.write_bytes(old)


if __name__=="__main__":
    unittest.main()
