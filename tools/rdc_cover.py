# legobatman3-nx (2026-12-24): at RDC_EVENTS, which triangles of the draw cover the pixels RDC_PIXELS "x,y;x,y"
# (homogeneous test, so triangles crossing w = 0 count too), with each covering triangle's vertices, the depth z/w and
# the clip distance at the pixel (the VS's clip distance output, located by RDC_CLIPDIST_OFFSET bytes or searched).
# Run inside qrenderdoc (tools/rdc_run.ps1).
import os, struct, traceback
import renderdoc as rd
OUT = os.environ["RDC_OUT"]; log = open(os.path.join(OUT, "cover.txt"), "w")
EVENTS = [int(e) for e in os.environ.get("RDC_EVENTS", "324").split(",")]
PIXELS = [tuple(int(c) for c in p.split(",")) for p in os.environ.get("RDC_PIXELS", "840,170").split(";")]
def say(*a): log.write(" ".join(str(x) for x in a) + "\n"); log.flush()
def solve3(m, r):
    (a, b, c), (d, e, f), (g, h, i) = m
    det = a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
    if abs(det) < 1e-20: return None
    x = (r[0] * (e * i - f * h) - b * (r[1] * i - f * r[2]) + c * (r[1] * h - e * r[2])) / det
    y = (a * (r[1] * i - f * r[2]) - r[0] * (d * i - f * g) + c * (d * r[2] - r[1] * g)) / det
    z = (a * (e * r[2] - r[1] * h) - b * (d * r[2] - r[1] * g) + r[0] * (d * h - e * g)) / det
    return (x, y, z)
try:
    cap = rd.OpenCaptureFile(); cap.OpenFile(os.environ["RDC_IN"], "", None)
    st, c = cap.OpenCapture(rd.ReplayOptions(), None)
    for ev in EVENTS:
        c.SetFrameEvent(ev, True)
        ps = c.GetPipelineState()
        vp = ps.GetViewport(0)
        say("event", ev, "viewport", vp.x, vp.y, vp.width, vp.height, vp.minDepth, vp.maxDepth)
        refl = ps.GetShaderReflection(rd.ShaderStage.Vertex)
        off = 0; clip_off = None
        for sig in refl.outputSignature:
            say("  out", sig.varName, sig.systemValue, "comps", sig.compCount, "offset", off)
            if sig.systemValue == rd.ShaderBuiltin.ClipDistance: clip_off = off
            off += 16
        m = c.GetPostVSData(0, 0, rd.MeshDataStage.VSOut)
        data = c.GetBufferData(m.vertexResourceId, m.vertexByteOffset, 0)
        stride = m.vertexByteStride; nv = len(data) // stride
        say("  stride", stride, "clip offset", clip_off)
        pos = [struct.unpack_from("4f", data, i * stride) for i in range(nv)]
        clipd = [struct.unpack_from("f", data, i * stride + clip_off)[0] for i in range(nv)] if clip_off is not None and clip_off + 4 <= stride else None
        if clipd:
            neg = sum(1 for d in clipd if d < 0)
            say("  clip distance <0 on", neg, "of", nv, "vertices; range %.3f..%.3f" % (min(clipd), max(clipd)))
        ib = c.GetBufferData(m.indexResourceId, m.indexByteOffset, m.numIndices * m.indexByteStride)
        idx = list(struct.unpack_from("%d%s" % (m.numIndices, "H" if m.indexByteStride == 2 else "I"), ib))
        for (px, py) in PIXELS:
            nx = (px + 0.5 - vp.x) / vp.width * 2 - 1; ny = (py + 0.5 - vp.y) / vp.height * 2 - 1
            found = 0
            for t in range(0, len(idx) - 2, 3):
                ids = idx[t:t + 3]
                if max(ids) >= nv: continue
                v = [pos[i] for i in ids]
                b = solve3([[v[0][0], v[1][0], v[2][0]], [v[0][1], v[1][1], v[2][1]], [v[0][3], v[1][3], v[2][3]]], (nx, ny, 1.0))
                if b is None: continue
                if not (all(x >= 0 for x in b) or all(x <= 0 for x in b)): continue
                s = sum(b)
                if s == 0: continue
                bw = sum(b[k] * v[k][3] for k in range(3))
                if bw <= 0: continue  # the solution lies behind the eye: not this pixel
                z = sum(b[k] * v[k][2] for k in range(3)) / bw
                cd = sum(b[k] * clipd[ids[k]] for k in range(3)) / bw if clipd else None
                found += 1
                if found <= 6:
                    say("  pixel", px, py, "tri", t // 3, "ids", ids, "z/w %.6f" % z, "clipdist", cd,
                        ["(%.2f %.2f %.2f %.2f cd %.3f)" % (*v[k], clipd[ids[k]] if clipd else 0) for k in range(3)])
            say("  pixel", px, py, "covering triangles", found)
    say("done")
except Exception:
    say(traceback.format_exc())
import os as _o; _o._exit(0)
