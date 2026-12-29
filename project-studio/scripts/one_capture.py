"""Off-screen image and video capture for `one` scenes (no window pops up).

House style (figstyle.py): pictures are rendered at the exact size of a HALF or
FULL 16:9 slide area; videos default to 1280x720 (720p, 16:9).

Usage from a figure script inside <doc>/scripts/:

    import sys; sys.path.insert(0, r"<path to project-studio>/scripts")
    from one import ovw, ossop
    from one_capture import OffscreenCapture

    base = ovw.World(win_size=(1280, 720), visible=False)
    ossop.frame().attach_to(base.scene)
    cap = OffscreenCapture(base, layout="half")   # "half" | "full" | "cover" | "video"
    cap.frame(robot, view="auto")                 # target fills the picture
    cap.snapshot("../imgs/robot_half.png")

    def step(i):                                  # called before each video frame
        base.camera.orbit(angle_rad=0.02)
    cap.record("../videos/orbit.mp4", n_frames=150, fps=30, step=step)
    # 1280x720 by default (re-framed for 16:9); also writes ../videos/orbit.png

Create the World with ``visible=False``; never call ``base.run()``.

Consistent scale: every frame() of one document shares a scale group (default
"main"), stored in ../imgs/view_scale.json. All pictures of the group show the
same amount of the world per image height, so the same robot / object has the
same size in every figure and on every slide. The group grows to fit the
largest subject (then re-run the earlier figure scripts it names). Close-ups
use ``zoom=2`` / ``3`` / ``4`` of the same group -- say "x2" in the caption.
"""
import os

import numpy as np
import pyglet.gl as gl

import one.viewer.render_target as ovrt

import figstyle as fs


class OffscreenCapture:
    def __init__(self, base, layout="half", width=None, height=None, samples=4,
                 scale_file="../imgs/view_scale.json"):
        self.base = base
        # shared scale only inside a document folder (scripts run from <doc>/scripts)
        self.scale_file = (scale_file if scale_file and
                           os.path.isdir(os.path.dirname(os.path.abspath(scale_file))) else None)
        self.layout = layout
        self.samples = samples
        self._last_frame = None
        w, h = (width, height) if width and height else fs.size_px(layout)
        self.resize(w, h)

    def resize(self, width, height):
        """Change the output size; re-applies the last frame() call."""
        self.width, self.height = int(width), int(height)
        self.base.switch_to()
        self.base.camera._rebuild_projmat(self.width, self.height)
        self.rt = ovrt.RenderTarget(self.width, self.height, samples=self.samples)
        if self._last_frame is not None:
            self.frame(*self._last_frame, _refit=False)
        return self

    def grab(self):
        """Render the scene once and return an (H, W, 3) uint8 RGB array."""
        self.base.switch_to()
        self.rt.bind()
        self.base.render.draw(self.base.scene)
        for overlay in getattr(self.base, "overlays", []):
            overlay()
        self.rt.unbind()  # resolves MSAA into rt.fbo
        gl.glBindFramebuffer(gl.GL_READ_FRAMEBUFFER, self.rt.fbo)
        gl.glPixelStorei(gl.GL_PACK_ALIGNMENT, 1)
        buf = (gl.GLubyte * (self.width * self.height * 4))()
        gl.glReadPixels(0, 0, self.width, self.height,
                        gl.GL_RGBA, gl.GL_UNSIGNED_BYTE, buf)
        gl.glBindFramebuffer(gl.GL_READ_FRAMEBUFFER, 0)
        img = np.frombuffer(buf, dtype=np.uint8).reshape(self.height, self.width, 4)
        return np.ascontiguousarray(img[::-1, :, :3])  # GL origin is bottom-left

    # ------------------------------------------------------------------ framing
    def frame(self, targets=None, view="auto", fill=0.92, up=(0, 0, 1),
              group="main", zoom=1, _refit=True):
        """Point the camera at ``targets`` so they fill the image, at the
        document's shared scale.

        targets: SceneObject / robot (MechBase) / list of them; None = whole scene.
        view:    "auto" (pick the iso view that shows the most), "iso", "front",
                 "back", "left", "right", "top", or a 3-vector pointing from the
                 target toward the camera.
        fill:    fraction of the image the targets' extent should occupy (0..1).
        group:   scale group shared by all figures of the document (see module
                 doc); use one group per kind of subject. None = free framing
                 for this picture only (avoid).
        zoom:    close-up of the same group: 2, 3 or 4 times larger. The camera
                 then centers on ``targets`` (the detail) at that magnification.
        """
        self._last_frame = (targets, view, fill, up, group, zoom)
        pts = _world_points(self.base.scene if targets is None else targets)
        if len(pts) == 0:
            raise ValueError("frame(): targets have no visible geometry")
        center = 0.5 * (pts.min(0) + pts.max(0))
        d = _pick_view(pts, view) if isinstance(view, str) else _unit(view)
        cam = self.base.camera
        aspect = self.width / self.height
        t_y = np.tan(np.radians(cam.fov) / 2) * fill
        t_x = t_y * aspect
        fwd = -d
        right = _unit(np.cross(fwd, up if abs(np.dot(_unit(up), fwd)) < .99 else (0, 1, 0)))
        upv = np.cross(right, fwd)
        rel = pts - center
        x, y, z = rel @ right, rel @ upv, rel @ fwd
        dist = np.max(np.maximum(np.abs(x) / t_x, np.abs(y) / t_y) - z)
        dist = max(dist, 1e-3)
        if group is not None and self.scale_file:
            dist = self._shared_dist(group, dist, zoom, update=_refit)
        cam.near = max(dist * 1e-3, 1e-4)
        cam.far = max(dist * 100, 10.0)
        cam.set_to(pos=center + d * dist, look_at=center, up=upv)
        return self

    def _shared_dist(self, group, dist_fit, zoom, update=True):
        """Camera distance at the group's scale. view_h = world height seen
        across the image at the target (same for HALF, FULL and video, which
        all fill the same slide height)."""
        import sys
        tan = np.tan(np.radians(self.base.camera.fov) / 2)
        need = 2 * dist_fit * tan * zoom              # view_h this subject needs
        me = os.path.basename(sys.argv[0]) or "?"
        with _ScaleFile(self.scale_file) as table:    # one figure script at a time
            entry, changed = table.get(group), False
            if update and zoom == 1 and (entry is None or need > entry["view_h"] * 1.001):
                if entry is not None:
                    others = [u for u in entry.get("used_by", []) if u != me]
                    print(f"one_capture: scale group '{group}' grows to fit this subject "
                          f"({entry['view_h']:.3g} -> {need:.3g} m image height). Re-run "
                          f"{', '.join(others) or 'the earlier figure scripts'} so all "
                          f"figures match.")
                entry = {"view_h": need, "used_by": (entry or {}).get("used_by", [])}
                changed = True
            if entry is None:                         # close-up before any overview
                return dist_fit
            if update and me not in entry["used_by"]:
                entry["used_by"].append(me)
                changed = True
            if changed:                               # the file is written only when it changes
                table[group] = entry
                table.save()
        return entry["view_h"] / zoom / (2 * tan)

    def snapshot(self, path, crop=False, pad=0.03):
        """Save a PNG at the layout size (exact HALF / FULL slide shape).
        ``crop=True`` instead trims the empty background border (free aspect)."""
        from PIL import Image
        _mkdir_for(path)
        img = self.grab()
        if crop:
            img = _autocrop(img, pad)
        else:
            problem = fs.fill_problem(img)
            if problem:
                print(f"one_capture: WARNING {os.path.basename(path)}: {problem}. Fill the "
                      f"picture: zoom=2 on the part that matters (say 'x2' in the caption), "
                      f"a view that spreads the subject, HALF instead of FULL, or show two "
                      f"views / a detail side by side. Keep the scale group; do not use "
                      f"group=None to blow one subject up.")
        Image.fromarray(img).save(path)
        return os.path.abspath(path)

    def record(self, path, n_frames, fps=30, step=None, poster="first",
               size=fs.VIDEO_SIZE):
        """Record ``n_frames`` frames to an .mp4, by default 1280x720 (16:9).

        ``step(i)`` is called before frame ``i`` to move robots / camera.
        A poster image (same name, .png) is saved next to the video; slides use
        it as the still shown in the exported PDF. ``poster`` is "first",
        "last", or a frame index. The capture is temporarily resized (and the
        last frame() re-applied for the new aspect), then restored.
        """
        import imageio.v2 as iio
        from PIL import Image
        _mkdir_for(path)
        old = (self.width, self.height)
        w, h = int(size[0]) // 2 * 2, int(size[1]) // 2 * 2   # libx264: even sizes
        if (w, h) != old:
            self.resize(w, h)
        poster_idx = {"first": 0, "last": n_frames - 1}.get(poster, poster)
        poster_path = os.path.splitext(path)[0] + ".png"
        try:
            with iio.get_writer(path, fps=fps, codec="libx264", quality=8,
                                pixelformat="yuv420p", macro_block_size=1) as writer:
                for i in range(n_frames):
                    if step is not None:
                        step(i)
                    frame = self.grab()
                    writer.append_data(frame)
                    if i == poster_idx:
                        Image.fromarray(frame).save(poster_path)
        finally:
            if (w, h) != old:
                self.resize(*old)
        return os.path.abspath(path), os.path.abspath(poster_path)


class _ScaleFile(dict):
    """The scale table of a document (view_scale.json), held by one figure
    script at a time: ``with _ScaleFile(path) as table: ...; table.save()``.

    The figure scripts of a document often run in parallel, and each one reads
    and changes this file. Without the lock, one script reads the file while
    another is half way through writing it, takes it for empty, and the shared
    scale of its group starts again from nothing: the same tool then has two
    sizes in two figures."""

    def __init__(self, path):
        super().__init__()
        self.path, self.lock, self.locked = path, path + ".lock", False

    def __enter__(self):
        import json
        import time
        for _ in range(2000):                                 # up to 10 s
            try:
                os.close(os.open(self.lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
                self.locked = True
                break
            except (FileExistsError, PermissionError):        # another script holds it
                try:                                          # ... or was killed holding it
                    if time.time() - os.path.getmtime(self.lock) > 5:
                        os.remove(self.lock)
                except OSError:
                    pass
                time.sleep(0.005)
            except OSError:
                break                                         # no lock can be made here: go on without
        for _ in range(40):
            try:
                with open(self.path, encoding="utf-8") as f:
                    self.update(json.load(f))
                break
            except FileNotFoundError:
                break
            except (OSError, ValueError):                     # half written: read it again
                time.sleep(0.05)
        else:
            print(f"one_capture: WARNING {self.path} cannot be read, so a new scale table is "
                  f"started. Re-run all figure scripts so that the figures match.")
        return self

    def save(self):
        """Write the table in one step, so that no reader sees half a file."""
        import json
        import time
        tmp = f"{self.path}.{os.getpid()}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self, f, indent=2)
        for _ in range(40):
            try:
                os.replace(tmp, self.path)
                return
            except OSError:                                   # Windows: open in another program
                time.sleep(0.05)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self, f, indent=2)
        os.remove(tmp)

    def __exit__(self, *exc):
        if self.locked:
            try:
                os.remove(self.lock)
            except OSError:
                pass
        return False


_NAMED_VIEWS = {
    "iso": (1, -1, 0.8), "front": (1, 0, 0.25), "back": (-1, 0, 0.25),
    "left": (0, 1, 0.25), "right": (0, -1, 0.25), "top": (0, 0, 1),
}


def _unit(v):
    v = np.asarray(v, dtype=float)
    return v / np.linalg.norm(v)


def _pick_view(pts, view):
    if view != "auto":
        return _unit(_NAMED_VIEWS[view])
    # elevated diagonal views; pick the one with the largest projected
    # silhouette (2-D bounding-box area), i.e. the most informative view
    best, best_area = None, -1.0
    for az in np.radians(np.arange(0, 360, 45) + 22.5):
        d = _unit((np.cos(az), np.sin(az), 0.7))
        right = _unit(np.cross(-d, (0, 0, 1)))
        upv = np.cross(right, -d)
        rel = pts - pts.mean(0)
        area = np.ptp(rel @ right) * np.ptp(rel @ upv)
        if area > best_area + 1e-9:
            best, best_area = d, area
    return best


def _iter_nodes(targets):
    import one.scene.scene as osc
    if isinstance(targets, osc.Scene):
        yield from targets
        return
    if not isinstance(targets, (list, tuple, set)):
        targets = [targets]
    for t in targets:
        roots = getattr(t, "runtime_lnks", None) or [t]
        for r in roots:
            yield from osc._walk_subtree(r)


def _world_points(targets, max_pts=40000):
    chunks = []
    for node in _iter_nodes(targets):
        for model in getattr(node, "visuals", []):
            vs = np.asarray(model.geom.vs, dtype=float)
            if len(vs) == 0:
                continue
            tf = np.asarray(node.wd_tf @ model.tf, dtype=float)
            chunks.append(vs @ tf[:3, :3].T + tf[:3, 3])
    if not chunks:
        return np.zeros((0, 3))
    pts = np.concatenate(chunks)
    if len(pts) > max_pts:
        pts = pts[:: len(pts) // max_pts + 1]
    return pts


def _autocrop(img, pad=0.03, tol=8):
    bg = img[0, 0].astype(int)
    mask = np.any(np.abs(img.astype(int) - bg) > tol, axis=2)
    if not mask.any():
        return img
    rows, cols = np.where(mask.any(1))[0], np.where(mask.any(0))[0]
    h, w = img.shape[:2]
    p = int(pad * max(rows[-1] - rows[0], cols[-1] - cols[0]))
    r0, r1 = max(rows[0] - p, 0), min(rows[-1] + p + 1, h)
    c0, c1 = max(cols[0] - p, 0), min(cols[-1] + p + 1, w)
    return img[r0:r1, c0:c1]


def _mkdir_for(path):
    d = os.path.dirname(os.path.abspath(path))
    os.makedirs(d, exist_ok=True)
