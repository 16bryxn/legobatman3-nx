# legobatman3-nx (2026-12-24): the draws between RDC_FIRST and RDC_LAST with their marker label, index count,
# vertex offset / first index and the vertex shader / pixel shader ids (run inside qrenderdoc, tools/rdc_run.ps1).
import os, traceback
import renderdoc as rd
OUT = os.environ["RDC_OUT"]; log = open(os.path.join(OUT, "list.txt"), "w")
FIRST = int(os.environ.get("RDC_FIRST", "0")); LAST = int(os.environ.get("RDC_LAST", "1000000"))
def say(*a): log.write(" ".join(str(x) for x in a) + "\n"); log.flush()
def flatten(actions, out):
    for a in actions:
        out.append(a); flatten(a.children, out)
    return out
try:
    cap = rd.OpenCaptureFile(); cap.OpenFile(os.environ["RDC_IN"], "", None)
    st, c = cap.OpenCapture(rd.ReplayOptions(), None)
    sf = c.GetStructuredFile(); label = ""
    for a in flatten(c.GetRootActions(), []):
        if a.flags & rd.ActionFlags.SetMarker: label = a.GetName(sf); continue
        if not (a.flags & (rd.ActionFlags.Drawcall | rd.ActionFlags.Clear | rd.ActionFlags.Copy | rd.ActionFlags.Dispatch)): continue
        if a.eventId < FIRST or a.eventId > LAST: continue
        extra = ""
        if a.flags & rd.ActionFlags.Drawcall:
            c.SetFrameEvent(a.eventId, False)
            ps = c.GetPipelineState()
            extra = "vs %s ps %s" % (ps.GetShader(rd.ShaderStage.Vertex), ps.GetShader(rd.ShaderStage.Pixel))
        say(a.eventId, "|", label[:90], "|", a.GetName(sf)[:60], "idx", a.numIndices, "first", a.indexOffset, "base", a.baseVertex, extra)
    say("done")
except Exception:
    say(traceback.format_exc())
import os as _o; _o._exit(0)
