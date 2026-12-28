"""The one the film is about: a tin machine with one round eye. Each joint is an
empty, so a pose is a table of turns. `stage` says how far history has got with
it: 0 is the tin of 1958, 1 has its armour."""
from kit import *

LOOKS = {
    "tin": dict(paint=(.60, .50, .34), second=(.30, .12, .06), wear=.62, dirt=.75, rough=.46, eye=(1, .32, .05)),
    "new": dict(paint=(.78, .74, .66), second=(.86, .24, .06), wear=.22, dirt=.25, rough=.28, eye=(1, .36, .07)),
}


lit = lambda v: 1.7 * (1 - math.exp(-v / 7)) # brighter than this goes white; the glow is added after
class Robot:
    def __init__(self, look="tin", at=(0, 0, 0), yaw=0, stage=0, eye=None, paint=None, second=None, tag="", power=6.0):
        L = dict(LOOKS[look]); L["paint"] = paint or L["paint"]; L["second"] = second or L["second"]; k = f"{look}{tag}"; self.J = {}
        P = mat("paint" + k, L["paint"], L["rough"], wear=L["wear"], dirt=L["dirt"], coat=.25 if stage else 0, scale=4.5); A = mat("second" + k, L["second"], L["rough"], wear=L["wear"] * .9, dirt=L["dirt"] * .7, coat=.3 if stage else 0, scale=5)
        D = mat("dark", (.035, .036, .04), .42, .85, dirt=.4); M = mat("steel", (.52, .50, .47), .27, 1.0, dirt=.25); R = mat("rubber", (.012, .012, .013), .75); self.mats = dict(P=P, A=A, D=D, M=M, R=R)
        E = self.glow = bpy.data.materials.new("eye"); E.use_nodes = True; b = E.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.01, .01, .01, 1); b.inputs["Emission Color"].default_value = (*[v ** 1.9 for v in (eye or L["eye"])], 1); self.light = b.inputs["Emission Strength"]; self.light.default_value = lit(power)
        G = mat("lens", (.02, .03, .04), .03); G.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .10; G.surface_render_method = "BLENDED"
        root = self.root = empty(at, name="robot"); root.rotation_euler.z = rad(yaw); J = self.J
        def joint(name, parent, p): J[name] = empty(p, parent, name); return J[name]
        hips = joint("hips", root, (0, 0, .98)); waist = joint("waist", hips, (0, 0, .10)); neck = joint("neck", waist, (0, 0, .64)); head = joint("head", neck, (0, 0, .07))
        # Hips and belly.
        box((.36, .25, .16), D, (0, 0, 0), parent=hips, bevel=.05); box((.40, .20, .09), P, (0, -.01, .045), parent=hips, bevel=.035); lathe([(.13, -.10), (.13, .13)], R, (0, 0, .10), parent=hips)
        for i in range(4): lathe([(.135, -.012), (.148, 0), (.135, .012)], D, (0, 0, .11 + i * .035), parent=hips)
        # The chest: a barrel, wider at the shoulders, with a round plate in the middle.
        chest = lathe([(.02, 0), (.17, .0), (.225, .03), (.262, .13), (.285, .28), (.285, .40), (.25, .475), (.16, .515), (.02, .52)], P, (0, 0, .11), parent=waist, squash=(1.12, .80), sides=72)
        for z in (.15, .52): lathe([(.268 if z < .3 else .288, -.012), (.279 if z < .3 else .298, 0), (.268 if z < .3 else .288, .012)], M, (0, 0, z - .0), parent=waist, squash=(1.12, .80), sides=72)
        ring = J["chest"] = empty((0, -.236, .37), waist, "chest"); ring.rotation_euler.x = rad(90)
        lathe([(.125, -.05), (.125, .022), (.112, .032), (.098, .022), (.098, -.05)], M, parent=ring); lathe([(.0, .004), (.097, .010), (.097, -.04)], D, parent=ring); self.plate = ring
        for i in range(12): a = i / 12 * math.tau; ball(.0075, M, (.111 * math.cos(a), .111 * math.sin(a), .030), ring)
        rivets([(math.sin(a) * .285 * 1.12, -math.cos(a) * .285 * .80, .47) for a in [rad(v) for v in range(-84, 85, 14)] if abs(a) > .5], M, waist)
        box((.30, .10, .36), D, (0, .235, .34), parent=waist, bevel=.03); self.back = J["back"] = empty((0, .29, .36), waist, "back")
        for s in (-1, 1): lathe([(.045, 0), (.05, .30), (.03, .33), (0, .33)], M, (s * .075, .27, .19), parent=waist)
        for z in range(5): box((.20, .02, .012), M, (0, .289, .24 + z * .05), parent=waist, bevel=.004)
        # Neck, on two rams.
        lathe([(.075, -.06), (.062, .10)], R, parent=neck); [lathe([(.068, -.008), (.080, 0), (.068, .008)], D, (0, 0, -.03 + i * .026), parent=neck) for i in range(5)]
        for s in (-1, 1): lathe([(.012, 0), (.012, .11)], M, (s * .10, .02, -.045), parent=neck, sides=16)
        # Head: a wide rounded box, its face all eye.
        skull = box((.44, .34, .30), P, (0, 0, .17), parent=head, bevel=.115, seg=8); lathe([(.16, 0), (.10, .035), (0, .045)], P, (0, 0, .305), parent=head, squash=(1.15, .85))
        for s in (-1, 1):
            lathe([(.085, 0), (.085, .035), (.068, .055), (.03, .055), (.03, .075), (0, .075)], A, (s * .205, .01, .17), (0, s * 90, 0), head); lathe([(.088, .0), (.094, .01), (.088, .02)], M, (s * .212, .01, .17), (0, s * 90, 0), head)
        lathe([(.012, 0), (.007, .04), (.007, .17), (0, .17)], M, (.155, .06, .30), (0, 8, 0), head, sides=16); self.tip = ball(.019, E, (.180, .06, .478), head)
        eye = J["eye"] = empty((0, -.186, .175), head, "eye"); eye.rotation_euler.x = rad(90)
        lathe([(.142, -.04), (.142, .035), (.128, .052), (.112, .040), (.108, -.03)], M, parent=eye, sides=72, caps=False); lathe([(.150, -.03), (.158, .0), (.150, .014)], D, parent=eye, sides=72, caps=False); lathe([(0, -.012), (.109, -.012)], mat("pit", (.006, .006, .008), .3, .5), parent=eye)
        iris = J["iris"] = empty((0, 0, 0), eye, "iris"); lathe([(.032, .0), (.052, .008), (.056, .008), (.056, -.006)], E, parent=iris, caps=False); lathe([(0, .004), (.026, .004), (.030, -.004)], E, parent=iris)
        for i in range(18): o = box((.0035, .030, .004), M, parent=iris, bevel=0); a = i / 18 * math.tau; o.location = (.078 * math.cos(a), .078 * math.sin(a), .0); o.rotation_euler.z = a + math.pi / 2 + .5
        lathe([(.108, .018), (.095, .034), (.07, .046), (.035, .054), (0, .056), (0, .050), (.035, .048), (.07, .040), (.095, .028), (.108, .012)], G, parent=eye, sides=72)
        # Two lids: all the acting is here.
        for name, up in (("lidt", 1), ("lidb", -1)):
            lid = joint(name, eye, (0, 0, -.02)); n = 24; pts, faces = [], []
            for i in range(n + 1):
                for j in range(9): a, c = i / n * math.pi, j / 8 * math.pi / 2; pts.append((.121 * math.cos(a) * math.cos(c), up * .121 * math.sin(a) * math.cos(c), .02 + .068 * math.sin(c) + .004) if 0 else (.121 * math.cos(a), up * .121 * math.sin(a) * math.cos(c), .012 + .121 * math.sin(a) * math.sin(c) * .72))
            faces = [(i * 9 + j, i * 9 + j + 1, (i + 1) * 9 + j + 1, (i + 1) * 9 + j) for i in range(n) for j in range(8)]; me = bpy.data.meshes.new("lid"); me.from_pydata(pts, [], faces); o = give(me, A, "lid", lid); so = o.modifiers.new("t", 'SOLIDIFY'); so.thickness = .006
        # Arms.
        for s, side in ((-1, "l"), (1, "r")):
            sh = joint("sh" + side, waist, (s * .355, 0, .49)); ball(.088, D, parent=sh); lathe([(.05, -.07), (.05, .07)], M, turn=(0, 90, 0), parent=sh)
            lathe([(.0, .120), (.035, .117), (.068, .106), (.096, .084), (.116, .050), (.126, .010), (.122, -.035), (.108, -.035), (.108, 0)], A if not stage else P, parent=sh, turn=(0, s * 24, 0))
            lathe([(.045, -.04), (.052, -.10), (.052, -.25), (.04, -.30)], P, parent=sh); lathe([(.055, -.17), (.060, -.18), (.055, -.19)], M, parent=sh)
            el = joint("el" + side, sh, (0, 0, -.33)); lathe([(.055, -.055), (.055, .055)], D, turn=(0, 90, 0), parent=el); lathe([(.030, -.066), (.030, .066)], M, turn=(0, 90, 0), parent=el)
            lathe([(.038, -.03), (.055, -.07), (.072, -.13), (.074, -.24), (.060, -.285), (.045, -.29)], P, parent=el); lathe([(.076, -.225), (.080, -.235), (.076, -.245)], A, parent=el)
            for q in (-1, 1): tube([(q * .035, .045, .02), (q * .045, .085, -.05), (q * .04, .07, -.14)], .008, R, el)
            wr = joint("wr" + side, el, (0, 0, -.31)); lathe([(.036, .03), (.036, -.02)], M, parent=wr); box((.105, .05, .095), D, (0, 0, -.055), parent=wr, bevel=.018); box((.085, .012, .07), P, (0, .028, -.052), parent=wr, bevel=.005)
            for f in range(4):
                th = f == 3; b = joint(f"f{side}{f}", wr, (-s * .058, -.01, -.05) if th else ((f - 1) * .036, 0, -.105)); b.rotation_euler = (0, rad(s * 42) if th else 0, 0); l1, l2 = (.05, .042) if th else (.058, .05)
                ball(.0165, M, parent=b); box((.027, .027, l1), P if stage else D, (0, 0, -l1 / 2 - .004), parent=b, bevel=.008); c = joint(f"g{side}{f}", b, (0, 0, -l1 - .008)); ball(.0145, M, parent=c); box((.023, .024, l2), D, (0, 0, -l2 / 2 - .003), parent=c, bevel=.009, taper=1); ball(.0125, R, (0, 0, -l2 - .003), c)
        # Legs.
        for s, side in ((-1, "l"), (1, "r")):
            hp = joint("hp" + side, hips, (s * .125, 0, -.05)); ball(.075, D, parent=hp); lathe([(.05, -.03), (.066, -.09), (.066, -.27), (.05, -.34)], P, parent=hp); lathe([(.069, -.12), (.074, -.13), (.069, -.14)], M, parent=hp)
            kn = joint("kn" + side, hp, (0, 0, -.38)); lathe([(.062, -.062), (.062, .062)], D, turn=(0, 90, 0), parent=kn); ball(.05, A, (0, -.04, 0), kn, (1, .7, 1))
            lathe([(.045, -.03), (.066, -.09), (.082, -.22), (.082, -.34), (.06, -.38)], P, parent=kn, squash=(1, 1.08)); tube([(0, .05, .03), (0, .10, -.08), (0, .085, -.22)], .012, R, kn)
            an = joint("an" + side, kn, (0, 0, -.43)); ball(.05, D, parent=an); box((.17, .30, .085), P, (0, -.055, -.070), parent=an, bevel=.035, taper=.86); box((.175, .31, .03), R, (0, -.055, -.112), parent=an, bevel=.01); box((.172, .09, .05), A, (0, -.165, -.075), parent=an, bevel=.022)
        if stage: self.armour(P, A, D, M)
        self.stand()

    def armour(self, P, A, D, M):
        J = self.J; self.shell = []
        def add(joint, ob):
            ob.modifiers["b"].width *= .5; self.shell.append(ob); return ob
        w = J["waist"]
        for s, side in ((-1, "l"), (1, "r")):
            add("", box((.20, .07, .20), P, (s * .16, -.215, .50), (-22, s * 18, s * 20), w, .03, .82)); add("", box((.13, .03, .10), A, (s * .165, -.262, .49), (-22, s * 18, s * 20), w, .012, .8))
            add("", box((.12, .05, .16), P, (s * .15, -.20, .20), (14, 0, s * 24), w, .025, .8))
            sh, el, hp, kn = (J[n + side] for n in ("sh", "el", "hp", "kn"))
            add("", box((.21, .25, .07), P, (s * .045, 0, .105), (0, s * 22, 0), sh, .03, .8)); add("", box((.19, .27, .035), A, (s * .085, 0, .055), (0, s * 34, 0), sh, .012, .9)); add("", box((.05, .13, .17), P, (s * .062, 0, -.17), parent=sh, bevel=.02))
            add("", box((.07, .16, .25), P, (s * .058, 0, -.16), (0, s * -4, 0), el, .028, .85)); add("", box((.03, .10, .18), A, (s * .090, 0, -.17), (0, s * -4, 0), el, .010, .8)); add("", box((.12, .05, .18), P, (0, .065, -.17), (0, 0, 0), el, .02))
            add("", box((.15, .06, .24), P, (0, -.055, -.18), (4, 0, 0), hp, .028, 1.1)); add("", box((.06, .15, .20), P, (s * .06, 0, -.17), parent=hp, bevel=.024))
            add("", box((.17, .07, .27), P, (0, -.075, -.20), (-4, 0, 0), kn, .032, .82)); add("", box((.06, .02, .20), A, (0, -.112, -.20), (-4, 0, 0), kn, .008, .7)); add("", box((.12, .08, .11), P, (0, -.075, .0), parent=kn, bevel=.035))
        add("", box((.30, .06, .07), P, (0, -.165, .30), (24, 0, 0), J["head"], .025, .86)); add("", box((.10, .20, .035), A, (0, -.02, .345), (-3, 0, 0), J["head"], .014, .8))

    def stand(self): self.pose(0, dict(shl=(4, 9, 0), shr=(4, -9, 0), ell=(-14, 0, 0), elr=(-14, 0, 0), lidt=(0, 0, 0), lidb=(0, 0, 0)), keyed=False); self.lids(.72, .8); self.hand("l", .35); self.hand("r", .35)
    def pose(self, frame, turns, keyed=True):
        """{joint: (x, y, z) in degrees}; `at` moves the whole of it."""
        for name, v in turns.items():
            if name == "at": self.root.location = v; keyed and self.root.keyframe_insert("location", frame=frame); continue
            if name == "yaw": self.root.rotation_euler.z = rad(v); keyed and self.root.keyframe_insert("rotation_euler", frame=frame); continue
            if name == "sink": self.J["hips"].location.z = .98 - v; keyed and self.J["hips"].keyframe_insert("location", frame=frame); continue
            j = self.J[name]; j.rotation_euler = [rad(x) for x in v]; keyed and j.keyframe_insert("rotation_euler", frame=frame)
    def lids(self, top, bottom, frame=None, tilt=0):
        """1 is wide open, 0 shut."""
        for name, k, s in (("lidt", top, -1), ("lidb", bottom, 1)):
            j = self.J[name]; j.rotation_euler = (rad(s * (92 * k)), 0, rad(tilt)); frame is not None and j.keyframe_insert("rotation_euler", frame=frame)
    def hand(self, side, curl, frame=None, point=False):
        for f in range(4):
            c = 0 if point and f == 1 else curl; b, g = self.J[f"f{side}{f}"], self.J[f"g{side}{f}"]; th = f == 3
            b.rotation_euler.x = rad(-70 * c * (.5 if th else 1)); g.rotation_euler.x = rad(-85 * c * (.6 if th else 1))
            if frame is not None: b.keyframe_insert("rotation_euler", frame=frame); g.keyframe_insert("rotation_euler", frame=frame)
    def shine(self, *pairs):
        for f, v in pairs: self.light.default_value = lit(v); self.light.keyframe_insert("default_value", frame=f)
