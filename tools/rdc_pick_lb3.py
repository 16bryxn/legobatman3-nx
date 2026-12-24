# legobatman3-nx (2026-12-24): at each event of RDC_EVENTS, the values of the textures RDC_TEX "id,id" (resource ids as
# RenderDoc numbers them) at the pixels RDC_PIXELS "x,y;x,y" (in 1280x720, scaled to each texture), plus the event's
# bound targets, depth state and pixel shader inputs. Run inside qrenderdoc (tools/rdc_run.ps1).
import os, traceback
import renderdoc as rd
OUT = os.environ["RDC_OUT"]; log = open(os.path.join(OUT, "pick_lb3.txt"), "w")
EVENTS = [int(e) for e in os.environ.get("RDC_EVENTS", "928").split(",")]
TEX = [int(t) for t in os.environ.get("RDC_TEX", "").split(",") if t.strip()]
PIXELS = [tuple(int(c) for c in p.split(",")) for p in os.environ.get("RDC_PIXELS", "840,170").split(";")]
def say(*a): log.write(" ".join(str(x) for x in a) + "\n"); log.flush()
try:
    cap = rd.OpenCaptureFile(); cap.OpenFile(os.environ["RDC_IN"], "", None)
    st, c = cap.OpenCapture(rd.ReplayOptions(), None)
    byid = {}
    for t in c.GetTextures():
        byid[int(t.resourceId)] = t
    for ev in EVENTS:
        c.SetFrameEvent(ev, True)
        ps = c.GetPipelineState()
        outs = [int(o.resource) for o in ps.GetOutputTargets() if int(o.resource)]
        d = int(ps.GetDepthTarget().resource)
        ro = []
        try:
            for r in ps.GetReadOnlyResources(rd.ShaderStage.Pixel):
                ro.append(int(r.descriptor.resource))
        except Exception as e:
            ro = ["?", str(e)[:60]]
        vk = c.GetVulkanPipelineState()
        say("event", ev, "colour", outs, "depth", d, "ps reads", ro, "depthfunc", vk.depthStencil.depthFunction,
            "test", vk.depthStencil.depthTestEnable, "write", vk.depthStencil.depthWriteEnable)
        seen = set()
        for tid in TEX + outs + ([d] if d else []) + [r for r in ro if isinstance(r, int) and r]:
            t = byid.get(tid)
            if not t or tid in seen: continue
            seen.add(tid)
            vals = []
            for (x, y) in PIXELS:
                sx = x * t.width // 1280; sy = y * t.height // 720
                v = c.PickPixel(t.resourceId, sx, sy, rd.Subresource(0, 0, 0), rd.CompType.Typeless)
                vals.append("(%d,%d)=[%.5f %.5f %.5f %.5f]" % (sx, sy, *v.floatValue[:4]))
            say("   tex", tid, "%dx%d" % (t.width, t.height), t.format.Name(), " ".join(vals))
    say("done")
except Exception:
    say(traceback.format_exc())
import os as _o; _o._exit(0)
