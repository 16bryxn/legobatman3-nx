# legobatman3-nx (2026-12-24): at chosen events, the depth target, its value at chosen pixels and the draw's depth /
# stencil state (run inside qrenderdoc; tools/rdc_run.ps1 sets RDC_IN / RDC_OUT; RDC_EVENTS, RDC_PIXELS "x,y;x,y").
import os, traceback
import renderdoc as rd
OUT = os.environ["RDC_OUT"]; log = open(os.path.join(OUT, "probe.txt"), "w")
EVENTS = [int(e) for e in os.environ.get("RDC_EVENTS", "50").split(",")]
PIXELS = [tuple(int(c) for c in p.split(",")) for p in os.environ.get("RDC_PIXELS", "0,0").split(";")]
def say(*a): log.write(" ".join(str(x) for x in a) + "\n"); log.flush()
try:
    cap = rd.OpenCaptureFile(); cap.OpenFile(os.environ["RDC_IN"], "", None)
    st, c = cap.OpenCapture(rd.ReplayOptions(), None)
    for ev in EVENTS:
        c.SetFrameEvent(ev, True)
        ps = c.GetPipelineState(); vk = c.GetVulkanPipelineState()
        d = ps.GetDepthTarget(); outs = ps.GetOutputTargets()
        ds = vk.depthStencil
        say("event", ev, "depth target", int(d.resource), "colour", [int(o.resource) for o in outs if int(o.resource)])
        say("  depthTest", ds.depthTestEnable, "write", ds.depthWriteEnable, "func", ds.depthFunction,
            "stencil", ds.stencilTestEnable, "front", ds.frontFace.function, ds.frontFace.passOperation, "ref", ds.frontFace.reference,
            "mask", ds.frontFace.compareMask, "cull", vk.rasterizer.cullMode, "depthClamp", vk.rasterizer.depthClampEnable)
        if int(d.resource):
            for (x, y) in PIXELS:
                v = c.PickPixel(d.resource, x, y, rd.Subresource(0, 0, 0), rd.CompType.Typeless)
                say("  depth at", x, y, "%.6f" % v.floatValue[0], "stencil", v.uintValue[1])
    say("done")
except Exception:
    say(traceback.format_exc())
import os as _o; _o._exit(0)
