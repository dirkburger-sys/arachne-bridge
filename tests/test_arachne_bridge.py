import math
import unittest
from arachne_bridge import rewrite, Reject, words, z_profile, profile_at, panel_payload

def fixture():
    s=['G90\n','M83\n','G1 X100 Y100 Z5 F3000\n','; FEATURE: Bridge\n']
    for i in range(23):
        y=-5.5+i*0.5; x=math.sqrt(36-y*y)
        a,b=(-x,x) if i%2==0 else (x,-x)
        s.append(f'G1 X{100+a:.5f} Y{100+y:.5f} F3000\n')
        s.append(f'G1 X{100+b:.5f} Y{100+y:.5f} E{2*x*0.04:.6f} F1200\n')
    s+=['; FEATURE: Outer wall\n','G1 X110 Y110 E0.1 F1800\n']
    return ''.join(s)

class Tests(unittest.TestCase):
    def test_preview(self):
        src=fixture(); out,report,info,paths=rewrite(src,1,None,False)
        self.assertEqual(src,out); self.assertGreater(len(paths),12)
        self.assertAlmostEqual(info['z'],5)
    def test_orca_preview_matches_apply_moves(self):
        source = 'M104 S220\n' + fixture() + 'M104 S0\n'
        preview, *_ = rewrite(source, 1, None, False, lift=0.09, orca_preview=True)
        applied, *_ = rewrite(source, 1, 5, True, apply=True, lift=0.09)
        self.assertIn('PREVIEW ONLY - DO NOT PRINT', preview)
        self.assertIn('G90\nM83\n', preview)
        self.assertIn(';TYPE:Bridge\n; FEATURE: Bridge\n', preview)
        self.assertEqual(preview.split('; ARACHNE_BEGIN')[1],
                         applied.split('; ARACHNE_BEGIN')[1].split('; FEATURE: Outer wall')[0])
        commands = [words(line)[0] for line in preview.splitlines()]
        self.assertLessEqual(set(commands), {'', 'G90', 'M83', 'G1'})
    def test_docked_preview_uses_emitted_xyz(self):
        source = fixture()
        _, vertices = panel_payload(source, 1)
        preview, _, info, _ = rewrite(source, 1, None, False, orca_preview=True)
        self.assertEqual(vertices[0], [*info['p0'], info['z'], 'start'])
        self.assertEqual({point[3] for point in vertices}, {'start', 'travel', 'spoke', 'ring'})
        extrusions = [list(point[:3]) for point in vertices if point[3] in {'spoke', 'ring'}]
        expected = []
        for line in preview.splitlines():
            command, axes = words(line)
            if command == 'G1' and axes.get('E', 0) > 0:
                expected.append([axes[axis] for axis in 'XYZ'])
        self.assertEqual(extrusions, expected)
        self.assertAlmostEqual(max(point[2] for point in extrusions), 5.10)
    def test_apply(self):
        src=fixture(); out,report,info,paths=rewrite(src,1,5,True,apply=True)
        self.assertIn('; ARACHNE_BEGIN',out); self.assertIn('; ARACHNE ring',out)
        self.assertTrue(out.endswith('; FEATURE: Outer wall\nG1 X110 Y110 E0.1 F1800\n'))
        block=out.split('; ARACHNE_BEGIN')[1].split('; ARACHNE_END')[0]
        z=5; up=down=False
        for line in block.splitlines():
            cmd,w=words(line)
            if cmd=='G1' and 'Z' in w:
                if w.get('E',0)>0:
                    up |= w['Z']>z+0.00001
                    down |= w['Z']<z-0.00001
                    self.assertLessEqual(w['Z'],5.10001)
                z=w['Z']
        self.assertTrue(up and down)
        self.assertAlmostEqual(z,5)
    def test_crossing_profile(self):
        p,n=z_profile((-2,0),(2,0),[('spoke',(0,-2),(0,2),[(0,0),(1,0)])])
        self.assertEqual(n,1)
        self.assertAlmostEqual(profile_at(p,0.5),0.1)
        self.assertEqual(p[0][1],0)
        self.assertEqual(p[-1][1],0)
    def test_reject_stacked_crossing(self):
        with self.assertRaises(Reject):
            z_profile((-2,0),(2,0),[('spoke',(0,-2),(0,2),[(0,0.1),(1,0.1)])])
    def test_lift_guard(self):
        with self.assertRaises(Reject): rewrite(fixture(),1,None,False,lift=0.3)
    def test_guard(self):
        for z,c in [(None,True),(5,False),(6,True)]:
            with self.assertRaises(Reject): rewrite(fixture(),1,z,c,apply=True)
    def test_absolute_e(self):
        with self.assertRaises(Reject): rewrite(fixture().replace('M83','M82'),1,5,True,apply=True)
    def test_retraction(self):
        with self.assertRaises(Reject): rewrite(fixture().replace('E0.191833 F1200','E0.191833 F1200\nG1 E-0.8 F1800',1) if False else fixture().replace('F1200\n','F1200\nG1 E-0.8 F1800\n',1),1,5,True,apply=True)
    def test_duplicate(self):
        out,*_=rewrite(fixture(),1,5,True,apply=True)
        with self.assertRaises(Reject): rewrite(out,1,5,True,apply=True)
if __name__=='__main__': unittest.main()
