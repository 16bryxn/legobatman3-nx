# legobatman3-nx (2026-12-24): at RDC_EVENTS, how a draw's post-VS positions sit against the far plane (z/w > 1),
# per vertex and per triangle (all three beyond: the triangle is clipped away), and the vertex shader's disassembly
# lines that write the position. Run inside qrenderdoc (tools/rdc_run.ps1).
import os, struct, math, traceback
import renderdoc as rd
OUT = os.environ["RDC_OUT"]; log = open(os.path.join(OUT, "farclip.txt"), "w")
EVENTS = [int(e) for e in os.environ.get("RDC_EVENTS", "324").split(",")]
def say(*a): log.write(" ".join(str(x) for x in a) + "\n"); log.flush()
try:
    cap = rd.OpenCaptureFile(); cap.OpenFile(os.environ["RDC_IN"], "", None)
    st, c = cap.OpenCapture(rd.ReplayOptions(), None)
    for ev in EVENTS:
        c.SetFrameEvent(ev, True)
        m = c.GetPostVSData(0, 0, rd.MeshDataStage.VSOut)
        data = c.GetBufferData(m.vertexResourceId, m.vertexByteOffset, 0)
        stride = m.vertexByteStride
        nv = len(data) // stride
        pos = [struct.unpack_from("4f", data, i * stride) for i in range(nv)]
        idx = list(range(m.numIndices))
        if m.indexResourceId != rd.ResourceId.Null():
            ib = c.GetBufferData(m.indexResourceId, m.indexByteOffset, m.numIndices * m.indexByteStride)
            fmt = "H" if m.indexByteStride == 2 else "I"
            idx = list(struct.unpack_from("%d%s" % (m.numIndices, fmt), ib))
        ratios = [p[2] / p[3] for p in pos if p[3] > 0]
        beyond = sum(1 for r in ratios if r > 1.0)
        say("event", ev, "vertices", nv, "indices", len(idx), "w>0", len(ratios), "z/w>1", beyond,
            "z/w min %.7f max %.7f" % (min(ratios), max(ratios)) if ratios else "")
        hist = {}
        for r in ratios:
            k = "%.5f" % r; hist[k] = hist.get(k, 0) + 1
        say("  z/w histogram", sorted(hist.items())[:40])
        tri_far = tri_near = tri_vis = 0
        for t in range(0, len(idx) - 2, 3):
            vs = [pos[idx[t + k]] for k in range(3) if idx[t + k] < nv]
            if len(vs) < 3: continue
            if all(v[2] > v[3] for v in vs): tri_far += 1
            elif all(v[2] < 0 for v in vs): tri_near += 1
            else: tri_vis += 1
        say("  triangles all-beyond-far", tri_far, "all-before-near", tri_near, "other", tri_vis)
        # z - w for vertices nearest the far plane
        diffs = sorted(((p[2] - p[3]), p) for p in pos if p[3] > 0)
        say("  largest z-w", ["%.4f (%.3f %.3f %.3f %.3f)" % (d, *p) for d, p in diffs[-8:]])
        say("  smallest z-w", ["%.4f (%.3f %.3f %.3f %.3f)" % (d, *p) for d, p in diffs[:4]])
        refl = c.GetPipelineState().GetShaderReflection(rd.ShaderStage.Vertex)
        pipe = c.GetPipelineState().GetGraphicsPipelineObject()
        targets = c.GetDisassemblyTargets(True)
        dis = c.DisassembleShader(pipe, refl, targets[0])
        lines = dis.splitlines()
        say("  VS disassembly lines", len(lines))
        for i, l in enumerate(lines):
            if "Position" in l or "gl_Position" in l or "OpStore" in l and "out" in l.lower():
                say("   ", i, l.strip()[:200])
        open(os.path.join(OUT, "vs_%d.txt" % ev), "w").write(dis)
    say("done")
except Exception:
    say(traceback.format_exc())
import os as _o; _o._exit(0)
