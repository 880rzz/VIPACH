# VIPACH heritage mini-profiles: images

The gallery contains photographs of a profiled person (portraits) and photographs made by the person (works). The caption labels the difference, includes the creator/collection credit, and links the exact Commons file and applicable licence. Some Commons inputs were already cropped by their source; the VIPACH derivative does not crop. The files are normalised for orientation, reduced to web dimensions where needed, and converted to WebP.

Only the per-file records in `data/heritage-images.json` are used, after a source/author/licence review and verification of the exact Commons original. Release copies are in the existing positive rights register and the Pages builder verifies their individual digest. The rights and download checks are additive; this does not unlock any image from VIPACH exhibitions or legacy Wix archives. No image is hotlinked and no third party receives a request merely because a viewer loads the gallery.

Exclude non-free Wikipedia files, fair-use and United-States-only notices, unclear attribution or sign-off, and unneeded images of identifiable children in sensitive contexts. No image implies participation in or endorsement of VIPACH. Keep text and institutional sources where there is no suitable image; never substitute an unlabeled stock, AI or placeholder portrait.

Tests: `python3 tools/check_heritage_images.py`; existing rights, artifact, and regional parity checks must also pass. Repository staging only; no Wix or domain switch.
