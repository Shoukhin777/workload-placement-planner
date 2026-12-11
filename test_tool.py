# Created and owned by Shoukhin.
import unittest
from tool import plan
def n(i,cpu=1000,mem=1000,cap=None):
    return dict(id=i,cpu_millicores=cpu,memory_mib=mem,capabilities=cap or [])
def j(i,cpu=100,mem=100,req=None,p=0):
    return dict(id=i,cpu_millicores=cpu,memory_mib=mem,requires=req or [],priority=p)
class Tests(unittest.TestCase):
    def test_priority(self):
        r=plan([n("a",100,100)],[j("low"),j("high",p=2)])
        self.assertEqual(r["assignments"][0]["job"],"high")
        self.assertEqual(r["unplaced"],[{"job":"low","reason":"insufficient_capacity"}])
    def test_capability(self):
        r=plan([n("a"),n("b",cap=["gpu"])],[j("x",req=["gpu"])])
        self.assertEqual(r["assignments"][0]["node"],"b")
    def test_no_capability(self):
        self.assertEqual(plan([n("a")],[j("x",req=["gpu"])])["unplaced"][0]["reason"],"no_capable_node")
    def test_best_fit(self):
        r=plan([n("large",1000,1000),n("small",200,200)],[j("x")])
        self.assertEqual(r["assignments"][0]["node"],"small")
    def test_memory_bottleneck(self):
        r=plan([n("a",1000,50)],[j("x",100,100)])
        self.assertFalse(r["assignments"])
    def test_stable_tie(self):
        self.assertEqual(plan([n("b"),n("a")],[j("x")])["assignments"][0]["node"],"a")
    def test_conservation(self):
        nodes=[n("a",200,300),n("b",100,100)]
        r=plan(nodes,[j(str(i),50,60) for i in range(8)])
        for row in r["remaining"]:
            assigned=[x for x in r["assignments"] if x["node"]==row["node"]]
            original=next(x for x in nodes if x["id"]==row["node"])
            for key in ("cpu_millicores","memory_mib"):
                self.assertEqual(row[key]+sum(x[key] for x in assigned),original[key])
                self.assertGreaterEqual(row[key],0)
    def test_invalid(self):
        for nodes,jobs in (([n("a"),n("a")],[]),([n("a",True)],[]),([n("a")],[j("x",0)]),([n("a")],[j("x"),j("x")]),([n("a",cap=["gpu","gpu"])],[])):
            with self.assertRaises(ValueError): plan(nodes,jobs)
