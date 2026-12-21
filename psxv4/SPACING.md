# Raster-only extension to round 3

The original contrast retry reduced edit distance but did not improve exact
normalized transcription. Some recognized lines lost interword spaces. Test
a second recognition pass on the same empty-scan retry path, with extra
white pixels in detected wide gaps. Allow a whitespace-only correction if
the recognizer recovers exactly the same sequence of non-space characters.
Keep the first line polygon and the lower of the two confidences. Reject
out-of-bounds, blank and structurally uncertain inputs under the existing
policy. Never provide ground truth, a dictionary or detector feedback to OCR.

Before any new scoring, audit the added projections with psxv4.coverage and
compare all readers on the common admitted subset. Keep only a reader
that improves both exact recovered scans and edit distance against the
unmodified path without losing a previously exact scan or adding an empty
read. Retain every failed retry in the denominator. The scans represent a
single synthetic typography family. Never infer field performance from them.
