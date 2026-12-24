# legobatman3-nx (2026-12-24): at RDC_EVENTS, a sanity check of a draw's triangles: degenerate (repeated index or zero
# area), the spread of edge lengths in clip space, outliers past 4x the median, and the vertex input words of the
# outliers' vertices next to a normal vertex. Run inside qrenderdoc (tools/rdc_run.ps1).
import os, struct, math, traceback
import renderdoc as rd
OUT = os.environ["RDC_OUT"]; log = open(os.path.join(OUT, "meshcheck.txt"), "w")
EVENTS = [int(e) for e in os.environ.get("RDC_EVENTS", "324").split(",")]
def say(*a): log.write(" ".join(str(x) for x in a) + "\n"); log.flush()
try:
    cap = rd.OpenCaptureFile(); cap.OpenFile(os.environ["RDC_IN"], "", None)
    st, c = cap.OpenCapture(rd.ReplayOptions(), None)
    for ev in EVENTS:
        c.SetFrameEvent(ev, True)
        m = c.GetPostVSData(0, 0, rd.MeshDataStage.VSOut)
        data = c.GetBufferData(m.vertexResourceId, m.vertexByteOffset, 0)
        stride = m.vertexByteStride; nv = len(data) // stride
        pos = [struct.unpack_from("4f", data, i * stride) for i in range(nv)]
        ib = c.GetBufferData(m.indexResourceId, m.indexByteOffset, m.numIndices * m.indexByteStride)
        idx = list(struct.unpack_from("%d%s" % (m.numIndices, "H" if m.indexByteStride == 2 else "I"), ib))
        say("event", ev, "indices", len(idx), "index range", min(idx), max(idx), "vertices", nv, "index stride", m.indexByteStride)
        # the draw's own index buffer (before RenderDoc's remap) for the raw range
        ps = c.GetPipelineState()
        ibd = ps.GetIBuffer()
        a = None
        for act in c.GetRootActions():
            pass
        raw = c.GetBufferData(ibd.resourceId, ibd.byteOffset, len(idx) * ibd.byteStride)
        ridx = list(struct.unpack_from("%d%s" % (len(idx), "H" if ibd.byteStride == 2 else "I"), raw))
        say("  raw index buffer stride", ibd.byteStride, "range", min(ridx), max(ridx), "distinct", len(set(ridx)),
            "first 24", ridx[:24])
        degen = 0; lens = []
        for t in range(0, len(ridx) - 2, 3):
            a3 = ridx[t:t + 3]
            if len(set(a3)) < 3: degen += 1
        say("  degenerate (repeated raw index) triangles", degen, "of", len(ridx) // 3)
        # direction of each vertex from the eye: clip x,y,w give it up to the projection; use NDC-free angle
        dirs = []
        for p in pos:
            L = math.sqrt(p[0] ** 2 + p[1] ** 2 + p[3] ** 2)
            dirs.append((p[0] / L, p[1] / L, p[3] / L) if L > 0 else (0, 0, 0))
        el = []
        for t in range(0, len(idx) - 2, 3):
            ids = idx[t:t + 3]
            d = [dirs[i] for i in ids]
            e = max(math.acos(max(-1, min(1, sum(d[k][j] * d[(k + 1) % 3][j] for j in range(3))))) for k in range(3))
            el.append((e, t // 3, ids))
        el.sort()
        med = el[len(el) // 2][0]
        out = [x for x in el if x[0] > 4 * med]
        say("  angular edge median %.4f rad, max %.4f, outliers >4x: %d" % (med, el[-1][0], len(out)))
        for x in out[-10:]:
            say("   tri", x[1], "edge %.3f" % x[0], "ids", x[2], ["(%.1f %.1f %.1f %.1f)" % pos[i] for i in x[2]])
        # coverage of directions: the front hemisphere cells (w > 0) with no vertex
        cells = set()
        for d in dirs:
            if d[2] > 0:
                cells.add((int((math.atan2(d[0], d[2]) + math.pi) / (2 * math.pi) * 36), int((math.asin(max(-1, min(1, d[1]))) + math.pi / 2) / math.pi * 18)))
        say("  front direction cells with a vertex", len(cells))
        # vertex inputs
        vbs = ps.GetVBuffers()
        for i, vb in enumerate(vbs[:2]):
            if vb.resourceId == rd.ResourceId.Null(): continue
            say("  vb%d stride %d size %d offset %d" % (i, vb.byteStride, vb.byteSize, vb.byteOffset))
    say("done")
except Exception:
    say(traceback.format_exc())
import os as _o; _o._exit(0)
