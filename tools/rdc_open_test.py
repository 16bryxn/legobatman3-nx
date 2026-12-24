import os, renderdoc as rd
log = open(os.path.join(os.environ["RDC_OUT"], "open.txt"), "w")
cap = rd.OpenCaptureFile()
log.write("openfile %s\n" % cap.OpenFile(os.environ["RDC_IN"], "", None))
log.write("local replay support %s\n" % str(cap.LocalReplaySupport()))
r = cap.OpenCapture(rd.ReplayOptions(), None)
log.write("opencapture %s\n" % (str(r),))
log.close()
import qrenderdoc
os._exit(0)
