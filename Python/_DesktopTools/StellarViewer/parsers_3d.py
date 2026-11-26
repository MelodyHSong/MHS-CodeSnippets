# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆
# ☆ Author: ☆ MelodyHSong ☆
# ☆ Language: Python
# ☆ File Name: parsers_3d.py
# ☆ Description: Pure-Python 3D model parsers (.fbx Binary/ASCII, .obj, .stl, .gltf/.glb, .ply)
# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆

import os
import re
import math
import json
import zlib
import struct
import base64


class MeshData:
    """Unified 3D scene and geometry container for StellarViewer."""
    def __init__(self, file_path=""):
        self.file_path = file_path
        self.format_name = "Unknown 3D Format"
        self.vertices = []          # List of (x, y, z) floats
        self.faces = []             # List of (i0, i1, i2, ...) vertex indices (polygons)
        self.triangles = []         # List of (i0, i1, i2) triangulated indices
        self.submeshes = []         # List of dicts: {"name", "vertex_count", "face_count"}
        self.materials = []         # List of dicts: {"name", "type", "properties"}
        self.textures = []          # List of dicts: {"name", "filename", "exists"}
        self.bones = []             # List of bone / limb names
        self.animations = []        # List of animation stack / clip names
        self.hierarchy = []         # List of dicts: {"id", "name", "type", "parent_id", "children", "info"}
        self.metadata = {}          # Format version, creator, up_axis, units, etc.
        self.uv_count = 0
        self.normal_count = 0

        # Computed bounding box & metrics
        self.bbox_min = (0.0, 0.0, 0.0)
        self.bbox_max = (0.0, 0.0, 0.0)
        self.dimensions = (0.0, 0.0, 0.0)
        self.center = (0.0, 0.0, 0.0)
        self.radius = 1.0
        self.normalized_vertices = []
        self.edge_count = 0

        # Pre-baked High-Performance LOD Tiers for Large Poly Counts
        # Each tier dict has: {"verts": [(x,y,z), ...], "tris": [(i0, i1, i2, nx, ny, nz), ...], "source_tris": int}
        self.lod_tiers = {}
        self.point_cloud_lod = []

    def _build_compact_lod(self, max_tris):
        """
        Builds a compact vertex buffer and pre-computes unit object-space face normals
        for up to `max_tris` triangles. Eliminates unused vertices and per-frame sqrt/cross-products.
        """
        total_tris = len(self.triangles)
        if total_tris == 0 or not self.normalized_vertices:
            return {"verts": [], "tris": [], "source_tris": 0}

        norm_verts = self.normalized_vertices
        n_verts = len(norm_verts)

        if total_tris <= max_tris:
            sampled_tris = self.triangles
        else:
            # Uniform deterministic stride across all submeshes to preserve full silhouette
            stride = total_tris / float(max_tris)
            sampled_tris = [self.triangles[int(i * stride)] for i in range(max_tris)]

        compact_verts = []
        vert_remap = {}
        compact_tris = []
        sqrt = math.sqrt

        for i0, i1, i2 in sampled_tris:
            if i0 >= n_verts or i1 >= n_verts or i2 >= n_verts:
                continue
            v0 = norm_verts[i0]
            v1 = norm_verts[i1]
            v2 = norm_verts[i2]

            # Precompute object-space unit face normal (v1 - v0) x (v2 - v0)
            ux, uy, uz = v1[0] - v0[0], v1[1] - v0[1], v1[2] - v0[2]
            vx, vy, vz = v2[0] - v0[0], v2[1] - v0[1], v2[2] - v0[2]
            nx = uy * vz - uz * vy
            ny = uz * vx - ux * vz
            nz = ux * vy - uy * vx
            nlen = sqrt(nx * nx + ny * ny + nz * nz)
            if nlen < 1e-9:
                continue  # Skip degenerate zero-area triangles
            inv_len = 1.0 / nlen
            nx, ny, nz = nx * inv_len, ny * inv_len, nz * inv_len

            c0 = vert_remap.get(i0)
            if c0 is None:
                c0 = len(compact_verts)
                vert_remap[i0] = c0
                compact_verts.append(v0)

            c1 = vert_remap.get(i1)
            if c1 is None:
                c1 = len(compact_verts)
                vert_remap[i1] = c1
                compact_verts.append(v1)

            c2 = vert_remap.get(i2)
            if c2 is None:
                c2 = len(compact_verts)
                vert_remap[i2] = c2
                compact_verts.append(v2)

            compact_tris.append((c0, c1, c2, nx, ny, nz))

        return {
            "verts": compact_verts,
            "tris": compact_tris,
            "source_tris": len(compact_tris),
        }

    def finalize(self):
        """Computes triangles, bounding boxes, normalized coordinates, and multi-resolution LOD buffers."""
        if not self.triangles and self.faces:
            tris = []
            for face in self.faces:
                n = len(face)
                if n == 3:
                    tris.append((face[0], face[1], face[2]))
                elif n == 4:
                    tris.append((face[0], face[1], face[2]))
                    tris.append((face[0], face[2], face[3]))
                elif n > 4:
                    v0 = face[0]
                    for i in range(1, n - 1):
                        tris.append((v0, face[i], face[i + 1]))
            self.triangles = tris

        # Fast edge count calculation (exact for small meshes, O(1) manifold estimate for large meshes)
        if len(self.faces) <= 12000:
            edges = set()
            for face in self.faces:
                n = len(face)
                for i in range(n):
                    a, b = face[i], face[(i + 1) % n]
                    edges.add((a, b) if a < b else (b, a))
            self.edge_count = len(edges)
        else:
            self.edge_count = int(len(self.triangles) * 1.5)

        if self.vertices:
            xs = [v[0] for v in self.vertices]
            ys = [v[1] for v in self.vertices]
            zs = [v[2] for v in self.vertices]
            min_x, max_x = min(xs), max(xs)
            min_y, max_y = min(ys), max(ys)
            min_z, max_z = min(zs), max(zs)

            self.bbox_min = (min_x, min_y, min_z)
            self.bbox_max = (max_x, max_y, max_z)
            dx = max_x - min_x
            dy = max_y - min_y
            dz = max_z - min_z
            self.dimensions = (dx, dy, dz)

            cx = (min_x + max_x) * 0.5
            cy = (min_y + max_y) * 0.5
            cz = (min_z + max_z) * 0.5
            self.center = (cx, cy, cz)

            max_span = max(dx, dy, dz)
            self.radius = max_span * 0.5 if max_span > 1e-6 else 1.0
            scale = 1.0 / self.radius

            self.normalized_vertices = [
                ((v[0] - cx) * scale, (v[1] - cy) * scale, (v[2] - cz) * scale)
                for v in self.vertices
            ]

            # Build multi-resolution LOD tiers for instant 60 FPS interaction on high-poly models
            total_t = len(self.triangles)
            self.lod_tiers["fast"] = self._build_compact_lod(4000)
            if total_t <= 4000:
                self.lod_tiers["balanced"] = self.lod_tiers["fast"]
                self.lod_tiers["ultra"] = self.lod_tiers["fast"]
            elif total_t <= 16000:
                self.lod_tiers["balanced"] = self._build_compact_lod(16000)
                self.lod_tiers["ultra"] = self.lod_tiers["balanced"]
            else:
                self.lod_tiers["balanced"] = self._build_compact_lod(16000)
                self.lod_tiers["ultra"] = self._build_compact_lod(36000)

            # Pre-sample point cloud LOD (up to 10,000 points)
            nv = self.normalized_vertices
            pt_step = max(1, len(nv) // 10000)
            self.point_cloud_lod = nv[::pt_step]
        else:
            self.normalized_vertices = []
            self.lod_tiers = {
                "fast": {"verts": [], "tris": [], "source_tris": 0},
                "balanced": {"verts": [], "tris": [], "source_tris": 0},
                "ultra": {"verts": [], "tris": [], "source_tris": 0},
            }
            self.point_cloud_lod = []


# ==============================================================================
# ☆ DISPATCH ENTRY POINT
# ==============================================================================
def load_3d_file(file_path):
    """Detects 3D file extension and parses geometry + scene metadata."""
    ext = os.path.splitext(file_path)[1].lower()
    if ext == ".fbx":
        return parse_fbx(file_path)
    elif ext == ".obj":
        return parse_obj(file_path)
    elif ext == ".stl":
        return parse_stl(file_path)
    elif ext in (".gltf", ".glb"):
        return parse_gltf(file_path)
    elif ext == ".ply":
        return parse_ply(file_path)
    else:
        raise ValueError(f"Unsupported 3D model extension: {ext}")


# ==============================================================================
# ☆ 1. KAYDARA FBX PARSER (BINARY & ASCII)
# ==============================================================================
FBX_BINARY_MAGIC = b"Kaydara FBX Binary  \x00\x1a\x00"


def parse_fbx(file_path):
    with open(file_path, "rb") as f:
        header = f.read(64)

    if header.startswith(b"Kaydara FBX Binary"):
        return _parse_fbx_binary(file_path)
    else:
        return _parse_fbx_ascii(file_path)


def _read_fbx_property(data, pos):
    """Reads a single FBX binary property at `pos` and returns (value, new_pos)."""
    prop_type = chr(data[pos])
    pos += 1

    if prop_type == "Y":  # 2-byte signed int
        return struct.unpack_from("<h", data, pos)[0], pos + 2
    elif prop_type == "C":  # 1-byte bool/char
        return bool(data[pos]), pos + 1
    elif prop_type == "I":  # 4-byte signed int
        return struct.unpack_from("<i", data, pos)[0], pos + 4
    elif prop_type == "F":  # 4-byte float
        return struct.unpack_from("<f", data, pos)[0], pos + 4
    elif prop_type == "D":  # 8-byte double
        return struct.unpack_from("<d", data, pos)[0], pos + 8
    elif prop_type == "L":  # 8-byte signed int64
        return struct.unpack_from("<q", data, pos)[0], pos + 8
    elif prop_type in ("S", "R"):  # String or Raw bytes
        length = struct.unpack_from("<I", data, pos)[0]
        pos += 4
        raw = data[pos:pos + length]
        pos += length
        if prop_type == "S":
            # FBX strings often contain \x00\x01 separators (Name\x00\x01Class)
            parts = raw.split(b"\x00\x01")
            text = parts[0].decode("utf-8", errors="replace").strip("\x00")
            return text, pos
        return raw, pos
    elif prop_type in ("f", "d", "l", "i", "b"):  # Array types
        arr_len, encoding, comp_len = struct.unpack_from("<III", data, pos)
        pos += 12
        raw_buf = data[pos:pos + comp_len]
        pos += comp_len

        if encoding == 1:
            try:
                raw_buf = zlib.decompress(raw_buf)
            except Exception:
                return [], pos

        fmt_map = {"f": "f", "d": "d", "l": "q", "i": "i", "b": "B"}
        fmt_char = fmt_map[prop_type]
        elem_size = struct.calcsize("<" + fmt_char)
        actual_count = min(arr_len, len(raw_buf) // elem_size)
        if actual_count <= 0:
            return [], pos
        values = struct.unpack_from(f"<{actual_count}{fmt_char}", raw_buf, 0)
        return values, pos
    else:
        raise ValueError(f"Unknown FBX property type '{prop_type}' at offset {pos - 1}")


def _read_fbx_node(data, pos, is_64bit):
    """Reads a single FBX binary node record and its children recursively."""
    if is_64bit:
        if pos + 25 > len(data):
            return None, len(data)
        end_offset, num_props, prop_list_len, name_len = struct.unpack_from("<QQQB", data, pos)
        pos += 25
    else:
        if pos + 13 > len(data):
            return None, len(data)
        end_offset, num_props, prop_list_len, name_len = struct.unpack_from("<IIIB", data, pos)
        pos += 13

    if end_offset == 0 and num_props == 0 and prop_list_len == 0 and name_len == 0:
        return None, pos

    name = data[pos:pos + name_len].decode("utf-8", errors="replace")
    pos += name_len

    props_end = pos + prop_list_len
    props = []
    # Only unpack large geometry arrays if needed, which _read_fbx_property handles cleanly
    try:
        for _ in range(num_props):
            if pos >= props_end:
                break
            val, pos = _read_fbx_property(data, pos)
            props.append(val)
    except Exception:
        pass

    pos = props_end
    children = []
    null_record_size = 25 if is_64bit else 13

    while pos + null_record_size <= end_offset and end_offset <= len(data):
        child, pos = _read_fbx_node(data, pos, is_64bit)
        if child is None:
            break
        children.append(child)

    return {"name": name, "props": props, "children": children}, end_offset


def _transform_point(pt, translation, rotation_deg, scaling):
    """Applies TRS (Scaling -> Euler XYZ Rotation -> Translation) to a 3D vertex."""
    x = pt[0] * scaling[0]
    y = pt[1] * scaling[1]
    z = pt[2] * scaling[2]

    rx = math.radians(rotation_deg[0])
    ry = math.radians(rotation_deg[1])
    rz = math.radians(rotation_deg[2])

    if abs(rx) > 1e-6:
        cy, sy = math.cos(rx), math.sin(rx)
        y, z = y * cy - z * sy, y * sy + z * cy
    if abs(ry) > 1e-6:
        cx, sx = math.cos(ry), math.sin(ry)
        x, z = x * cx + z * sx, -x * sx + z * cx
    if abs(rz) > 1e-6:
        cz, sz = math.cos(rz), math.sin(rz)
        x, y = x * cz - y * sz, x * sz + y * cz

    return (x + translation[0], y + translation[1], z + translation[2])


def _extract_fbx_scene_from_nodes(root_nodes, mesh, file_path):
    """Walks parsed FBX nodes (binary or ASCII) and populates MeshData."""
    geometries = {}   # id -> {"name", "verts", "faces", "uvs", "normals"}
    models = {}       # id -> {"name", "type", "translation", "rotation", "scaling"}
    connections = []  # (child_id, parent_id)
    base_dir = os.path.dirname(os.path.abspath(file_path))

    for node in root_nodes:
        nname = node["name"]

        if nname == "FBXHeaderExtension":
            for ch in node["children"]:
                if ch["name"] == "Creator" and ch["props"]:
                    mesh.metadata["Creator"] = str(ch["props"][0])
                elif ch["name"] == "CreationTimeStamp":
                    ts = {}
                    for t in ch["children"]:
                        if t["props"]:
                            ts[t["name"]] = t["props"][0]
                    if "Year" in ts:
                        mesh.metadata["Created"] = f"{ts.get('Year')}-{ts.get('Month', 1):02d}-{ts.get('Day', 1):02d}"

        elif nname == "GlobalSettings":
            for ch in node["children"]:
                if ch["name"] in ("Properties70", "Properties60"):
                    for p in ch["children"]:
                        if p["props"] and len(p["props"]) >= 5:
                            pname = str(p["props"][0])
                            pval = p["props"][4]
                            if pname == "UpAxis":
                                axis_map = {0: "X-Up", 1: "Y-Up", 2: "Z-Up"}
                                mesh.metadata["Up Axis"] = axis_map.get(pval, str(pval))
                            elif pname == "UnitScaleFactor":
                                mesh.metadata["Unit Scale"] = f"{pval} cm"
                            elif pname == "OriginalUpAxis":
                                mesh.metadata["Original Up Axis"] = str(pval)

        elif nname == "Objects":
            for obj in node["children"]:
                otype = obj["name"]
                props = obj["props"]

                # Determine object ID, Name, Subtype across FBX 6.x and 7.x
                if len(props) >= 3 and isinstance(props[0], int):
                    obj_id = props[0]
                    obj_name = str(props[1]) or f"{otype}_{obj_id}"
                    obj_sub = str(props[2])
                elif len(props) >= 2 and isinstance(props[0], int):
                    obj_id = props[0]
                    obj_name = str(props[1]) or f"{otype}_{obj_id}"
                    obj_sub = otype
                elif len(props) >= 1:
                    obj_id = id(obj)
                    obj_name = str(props[0])
                    obj_sub = str(props[1]) if len(props) > 1 else otype
                else:
                    obj_id = id(obj)
                    obj_name = otype
                    obj_sub = otype

                # Clean "Model::" prefix if from ASCII
                if "::" in obj_name:
                    obj_name = obj_name.split("::", 1)[1]

                if otype == "Geometry":
                    raw_verts = []
                    raw_indices = []
                    for ch in obj["children"]:
                        cname = ch["name"]
                        if cname == "Vertices":
                            if ch["props"] and isinstance(ch["props"][0], (list, tuple)):
                                raw_verts = ch["props"][0]
                            elif ch["children"] and ch["children"][0]["name"] == "a":
                                raw_verts = ch["children"][0]["props"]
                        elif cname == "PolygonVertexIndex":
                            if ch["props"] and isinstance(ch["props"][0], (list, tuple)):
                                raw_indices = ch["props"][0]
                            elif ch["children"] and ch["children"][0]["name"] == "a":
                                raw_indices = ch["children"][0]["props"]
                        elif cname == "LayerElementNormal":
                            for nch in ch["children"]:
                                if nch["name"] == "Normals":
                                    arr = nch["props"][0] if (nch["props"] and isinstance(nch["props"][0], (list, tuple))) else []
                                    mesh.normal_count += len(arr) // 3
                        elif cname == "LayerElementUV":
                            for uch in ch["children"]:
                                if uch["name"] == "UV":
                                    arr = uch["props"][0] if (uch["props"] and isinstance(uch["props"][0], (list, tuple))) else []
                                    mesh.uv_count += len(arr) // 2

                    verts = []
                    for i in range(0, len(raw_verts) - 2, 3):
                        verts.append((float(raw_verts[i]), float(raw_verts[i + 1]), float(raw_verts[i + 2])))

                    faces = []
                    curr_face = []
                    for idx in raw_indices:
                        idx = int(idx)
                        if idx < 0:
                            real_idx = (-idx) - 1
                            curr_face.append(real_idx)
                            if len(curr_face) >= 3:
                                faces.append(tuple(curr_face))
                            curr_face = []
                        else:
                            curr_face.append(idx)

                    geometries[obj_id] = {
                        "name": obj_name,
                        "verts": verts,
                        "faces": faces,
                    }

                elif otype == "Model":
                    trans = [0.0, 0.0, 0.0]
                    rot = [0.0, 0.0, 0.0]
                    scale = [1.0, 1.0, 1.0]
                    for ch in obj["children"]:
                        if ch["name"] in ("Properties70", "Properties60"):
                            for p in ch["children"]:
                                pprops = p["props"]
                                if len(pprops) >= 7:
                                    pname = str(pprops[0])
                                    try:
                                        vec = [float(pprops[-3]), float(pprops[-2]), float(pprops[-1])]
                                        if pname == "Lcl Translation":
                                            trans = vec
                                        elif pname == "Lcl Rotation":
                                            rot = vec
                                        elif pname == "Lcl Scaling":
                                            scale = vec
                                    except Exception:
                                        pass
                    models[obj_id] = {
                        "id": obj_id,
                        "name": obj_name,
                        "type": obj_sub or "Mesh",
                        "translation": trans,
                        "rotation": rot,
                        "scaling": scale,
                    }
                    if obj_sub in ("LimbNode", "Limb", "Root"):
                        mesh.bones.append(obj_name)

                elif otype == "Material":
                    mat_props = {}
                    for ch in obj["children"]:
                        if ch["name"] == "ShadingModel" and ch["props"]:
                            mat_props["Shading"] = str(ch["props"][0])
                    mesh.materials.append({
                        "name": obj_name,
                        "type": obj_sub or "Surface",
                        "properties": mat_props,
                    })

                elif otype == "Texture":
                    tex_file = ""
                    for ch in obj["children"]:
                        if ch["name"] in ("RelativeFilename", "FileName") and ch["props"]:
                            tex_file = str(ch["props"][0])
                    exists = False
                    if tex_file:
                        cand = os.path.join(base_dir, os.path.basename(tex_file.replace("\\", "/")))
                        exists = os.path.exists(tex_file) or os.path.exists(cand)
                    mesh.textures.append({
                        "name": obj_name,
                        "filename": tex_file,
                        "exists": exists,
                    })

                elif otype == "Deformer":
                    if obj_sub in ("Cluster", "Skin") and obj_name and obj_name not in mesh.bones:
                        if obj_sub == "Cluster":
                            mesh.bones.append(obj_name)

                elif otype in ("AnimationStack", "Take"):
                    if obj_name:
                        mesh.animations.append(obj_name)

        elif nname == "Connections":
            for ch in node["children"]:
                if ch["name"] in ("C", "Connect") and len(ch["props"]) >= 3:
                    child_id = ch["props"][1]
                    parent_id = ch["props"][2]
                    connections.append((child_id, parent_id))

    # Map geometries to models via connections
    geom_to_model = {}
    parent_map = {}
    for child_id, parent_id in connections:
        if child_id in geometries and parent_id in models:
            geom_to_model[child_id] = parent_id
        if child_id in models and parent_id in models:
            parent_map[child_id] = parent_id

    # Build hierarchy list for UI Treeview
    for mid, mdata in models.items():
        mesh.hierarchy.append({
            "id": str(mid),
            "name": mdata["name"],
            "type": f"Model ({mdata['type']})",
            "parent_id": str(parent_map.get(mid, "0")),
            "info": f"Pos: ({mdata['translation'][0]:.1f}, {mdata['translation'][1]:.1f}, {mdata['translation'][2]:.1f})"
        })

    # Combine all geometries into unified vertex/face buffers
    for gid, gdata in geometries.items():
        verts = gdata["verts"]
        faces = gdata["faces"]
        if not verts:
            continue

        mid = geom_to_model.get(gid)
        mname = gdata["name"]
        if mid and mid in models:
            mdata = models[mid]
            mname = mdata["name"] or mname
            t, r, s = mdata["translation"], mdata["rotation"], mdata["scaling"]
            # Apply local model transform if non-identity
            if t != [0.0, 0.0, 0.0] or r != [0.0, 0.0, 0.0] or s != [1.0, 1.0, 1.0]:
                verts = [_transform_point(v, t, r, s) for v in verts]

        v_offset = len(mesh.vertices)
        mesh.vertices.extend(verts)
        for f in faces:
            shifted = tuple(idx + v_offset for idx in f if 0 <= idx < len(verts))
            if len(shifted) >= 3:
                mesh.faces.append(shifted)

        mesh.submeshes.append({
            "name": mname,
            "vertex_count": len(verts),
            "face_count": len(faces),
        })


def _parse_fbx_binary(file_path):
    mesh = MeshData(file_path)
    with open(file_path, "rb") as f:
        data = f.read()

    if len(data) < 27:
        raise ValueError("Invalid or truncated binary FBX file.")

    version = struct.unpack_from("<I", data, 23)[0]
    is_64bit = version >= 7500
    mesh.format_name = f"Kaydara FBX Binary (v{version})"
    mesh.metadata["Format"] = f"Binary FBX v{version // 1000}.{(version % 1000) // 100}"
    mesh.metadata["Architecture"] = "64-bit Node Offsets" if is_64bit else "32-bit Node Offsets"

    pos = 27
    root_nodes = []
    null_size = 25 if is_64bit else 13

    while pos + null_size <= len(data):
        try:
            node, pos = _read_fbx_node(data, pos, is_64bit)
            if node is None:
                break
            root_nodes.append(node)
        except Exception:
            break

    _extract_fbx_scene_from_nodes(root_nodes, mesh, file_path)
    mesh.finalize()
    return mesh


def _parse_fbx_ascii(file_path):
    """Lightweight tokenizer/parser for ASCII FBX files."""
    mesh = MeshData(file_path)
    mesh.format_name = "Kaydara FBX ASCII"
    mesh.metadata["Format"] = "ASCII FBX"

    with open(file_path, "r", encoding="utf-8", errors="replace") as f:
        text = f.read()

    # Extract FBXVersion if present
    m_ver = re.search(r"FBXVersion:\s*(\d+)", text)
    if m_ver:
        ver = int(m_ver.group(1))
        mesh.format_name = f"Kaydara FBX ASCII (v{ver})"
        mesh.metadata["Format"] = f"ASCII FBX v{ver // 1000}.{(ver % 1000) // 100}"

    m_creator = re.search(r'Creator:\s*"([^"]+)"', text)
    if m_creator:
        mesh.metadata["Creator"] = m_creator.group(1)

    # Extract Geometry blocks or direct Vertices / PolygonVertexIndex blocks
    vert_blocks = list(re.finditer(r"Vertices:\s*(?:\*\d+\s*\{\s*a:\s*)?([-\d.,\s+eE]+)", text))
    poly_blocks = list(re.finditer(r"PolygonVertexIndex:\s*(?:\*\d+\s*\{\s*a:\s*)?([-\d,\s]+)", text))

    # Extract Model names
    for m_mod in re.finditer(r'Model:\s*(?:(\d+)\s*,\s*)?"(?:Model::)?([^"]+)"\s*,\s*"([^"]+)"', text):
        mid = m_mod.group(1) or m_mod.group(2)
        mname = m_mod.group(2)
        mtype = m_mod.group(3)
        mesh.hierarchy.append({
            "id": str(mid),
            "name": mname,
            "type": f"Model ({mtype})",
            "parent_id": "0",
            "info": mtype,
        })
        if mtype in ("LimbNode", "Limb", "Root"):
            mesh.bones.append(mname)

    # Extract Materials
    for m_mat in re.finditer(r'Material:\s*(?:\d+\s*,\s*)?"(?:Material::)?([^"]+)"', text):
        mesh.materials.append({"name": m_mat.group(1), "type": "Surface", "properties": {}})

    # Extract Textures
    base_dir = os.path.dirname(os.path.abspath(file_path))
    for m_tex in re.finditer(r'(?:RelativeFilename|FileName):\s*"([^"]+)"', text):
        tfile = m_tex.group(1)
        exists = os.path.exists(tfile) or os.path.exists(os.path.join(base_dir, os.path.basename(tfile.replace("\\", "/"))))
        mesh.textures.append({"name": os.path.basename(tfile), "filename": tfile, "exists": exists})

    # Extract AnimationStacks
    for m_anim in re.finditer(r'AnimationStack:\s*(?:\d+\s*,\s*)?"(?:AnimStack::)?([^"]+)"', text):
        mesh.animations.append(m_anim.group(1))

    # Pair Vertices and PolygonVertexIndex blocks
    count = min(len(vert_blocks), len(poly_blocks))
    for idx_b in range(count):
        v_str = vert_blocks[idx_b].group(1)
        p_str = poly_blocks[idx_b].group(1)

        raw_floats = [float(x) for x in re.findall(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", v_str)]
        raw_ints = [int(x) for x in re.findall(r"[-+]?\d+", p_str)]

        verts = []
        for i in range(0, len(raw_floats) - 2, 3):
            verts.append((raw_floats[i], raw_floats[i + 1], raw_floats[i + 2]))

        v_offset = len(mesh.vertices)
        mesh.vertices.extend(verts)

        faces_added = 0
        curr_face = []
        for pidx in raw_ints:
            if pidx < 0:
                real_idx = (-pidx) - 1
                curr_face.append(real_idx + v_offset)
                if len(curr_face) >= 3:
                    mesh.faces.append(tuple(curr_face))
                    faces_added += 1
                curr_face = []
            else:
                curr_face.append(pidx + v_offset)

        mesh.submeshes.append({
            "name": f"Mesh_{idx_b + 1}",
            "vertex_count": len(verts),
            "face_count": faces_added,
        })

    mesh.finalize()
    return mesh


# ==============================================================================
# ☆ 2. WAVEFRONT OBJ PARSER (.obj)
# ==============================================================================
def parse_obj(file_path):
    mesh = MeshData(file_path)
    mesh.format_name = "Wavefront OBJ"
    mesh.metadata["Format"] = "Wavefront OBJ (.obj)"

    current_group = "Default_Mesh"
    group_verts = 0
    group_faces = 0
    materials_seen = set()

    with open(file_path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            prefix = parts[0]

            if prefix == "v" and len(parts) >= 4:
                mesh.vertices.append((float(parts[1]), float(parts[2]), float(parts[3])))
                group_verts += 1
            elif prefix == "vt":
                mesh.uv_count += 1
            elif prefix == "vn":
                mesh.normal_count += 1
            elif prefix == "f" and len(parts) >= 4:
                face = []
                v_len = len(mesh.vertices)
                for token in parts[1:]:
                    v_idx_str = token.split("/")[0]
                    if not v_idx_str:
                        continue
                    v_idx = int(v_idx_str)
                    if v_idx < 0:
                        v_idx = v_len + v_idx
                    else:
                        v_idx -= 1
                    if 0 <= v_idx < v_len:
                        face.append(v_idx)
                if len(face) >= 3:
                    mesh.faces.append(tuple(face))
                    group_faces += 1
            elif prefix in ("o", "g") and len(parts) >= 2:
                if group_faces > 0:
                    mesh.submeshes.append({
                        "name": current_group,
                        "vertex_count": group_verts,
                        "face_count": group_faces,
                    })
                    group_verts = 0
                    group_faces = 0
                current_group = " ".join(parts[1:])
                mesh.hierarchy.append({
                    "id": current_group,
                    "name": current_group,
                    "type": "Object" if prefix == "o" else "Group",
                    "parent_id": "0",
                    "info": "OBJ Submesh",
                })
            elif prefix == "usemtl" and len(parts) >= 2:
                mat_name = " ".join(parts[1:])
                if mat_name not in materials_seen:
                    materials_seen.add(mat_name)
                    mesh.materials.append({"name": mat_name, "type": "MTL Material", "properties": {}})
            elif prefix == "mtllib" and len(parts) >= 2:
                mesh.metadata["Material Library"] = " ".join(parts[1:])

    if group_faces > 0 or not mesh.submeshes:
        mesh.submeshes.append({
            "name": current_group,
            "vertex_count": len(mesh.vertices) if not mesh.submeshes else group_verts,
            "face_count": group_faces,
        })

    mesh.finalize()
    return mesh


# ==============================================================================
# ☆ 3. STEREOLITHOGRAPHY STL PARSER (.stl - ASCII & BINARY)
# ==============================================================================
def parse_stl(file_path):
    mesh = MeshData(file_path)
    with open(file_path, "rb") as f:
        data = f.read()

    if len(data) < 84:
        return _parse_stl_ascii(data.decode("utf-8", errors="replace"), mesh)

    # Check if binary STL matches expected size: 80 header + 4 count + count * 50
    tri_count = struct.unpack_from("<I", data, 80)[0]
    expected_size = 84 + tri_count * 50
    if expected_size == len(data) or ( not data[:6].lower().startswith(b"solid ") ):
        return _parse_stl_binary(data, mesh, tri_count)
    else:
        return _parse_stl_ascii(data.decode("utf-8", errors="replace"), mesh)


def _parse_stl_binary(data, mesh, tri_count):
    mesh.format_name = "Binary STL"
    header_txt = data[:80].decode("ascii", errors="replace").strip("\x00 ").strip()
    mesh.metadata["Format"] = "Binary STL"
    if header_txt:
        mesh.metadata["Header"] = header_txt[:60]

    vert_map = {}
    pos = 84
    max_tris = min(tri_count, (len(data) - 84) // 50)

    for _ in range(max_tris):
        vals = struct.unpack_from("<12fH", data, pos)
        pos += 50
        v1 = (round(vals[3], 5), round(vals[4], 5), round(vals[5], 5))
        v2 = (round(vals[6], 5), round(vals[7], 5), round(vals[8], 5))
        v3 = (round(vals[9], 5), round(vals[10], 5), round(vals[11], 5))

        tri_indices = []
        for v in (v1, v2, v3):
            idx = vert_map.get(v)
            if idx is None:
                idx = len(mesh.vertices)
                vert_map[v] = idx
                mesh.vertices.append(v)
            tri_indices.append(idx)
        mesh.faces.append(tuple(tri_indices))
        mesh.normal_count += 1

    mesh.submeshes.append({
        "name": os.path.basename(mesh.file_path),
        "vertex_count": len(mesh.vertices),
        "face_count": len(mesh.faces),
    })
    mesh.finalize()
    return mesh


def _parse_stl_ascii(text, mesh):
    mesh.format_name = "ASCII STL"
    mesh.metadata["Format"] = "ASCII STL"
    vert_map = {}
    curr_tri = []

    for line in text.splitlines():
        line = line.strip()
        if line.startswith("vertex"):
            parts = line.split()
            if len(parts) >= 4:
                v = (round(float(parts[1]), 5), round(float(parts[2]), 5), round(float(parts[3]), 5))
                idx = vert_map.get(v)
                if idx is None:
                    idx = len(mesh.vertices)
                    vert_map[v] = idx
                    mesh.vertices.append(v)
                curr_tri.append(idx)
                if len(curr_tri) == 3:
                    mesh.faces.append(tuple(curr_tri))
                    curr_tri = []

    mesh.submeshes.append({
        "name": os.path.basename(mesh.file_path),
        "vertex_count": len(mesh.vertices),
        "face_count": len(mesh.faces),
    })
    mesh.finalize()
    return mesh


# ==============================================================================
# ☆ 4. GLTF 2.0 & GLB PARSER (.gltf / .glb)
# ==============================================================================
def parse_gltf(file_path):
    mesh = MeshData(file_path)
    ext = os.path.splitext(file_path)[1].lower()
    base_dir = os.path.dirname(os.path.abspath(file_path))

    gltf_json = {}
    buffers = []

    if ext == ".glb":
        mesh.format_name = "glTF 2.0 Binary (.glb)"
        with open(file_path, "rb") as f:
            data = f.read()
        if len(data) < 12 or data[:4] != b"glTF":
            raise ValueError("Invalid GLB header.")
        version, total_len = struct.unpack_from("<II", data, 4)
        mesh.metadata["Format"] = f"GLB Binary v{version}"

        pos = 12
        while pos + 8 <= len(data):
            chunk_len, chunk_type = struct.unpack_from("<II", data, pos)
            pos += 8
            chunk_data = data[pos:pos + chunk_len]
            pos += chunk_len
            if chunk_type == 0x4E4F534A:  # JSON
                gltf_json = json.loads(chunk_data.decode("utf-8", errors="replace"))
            elif chunk_type == 0x004E4942:  # BIN
                buffers.append(chunk_data)
    else:
        mesh.format_name = "glTF 2.0 JSON (.gltf)"
        mesh.metadata["Format"] = "glTF 2.0 JSON"
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            gltf_json = json.load(f)

        for buf_info in gltf_json.get("buffers", []):
            uri = buf_info.get("uri", "")
            if uri.startswith("data:"):
                b64_part = uri.split(",", 1)[1]
                buffers.append(base64.b64decode(b64_part))
            elif uri:
                bin_path = os.path.join(base_dir, uri)
                if os.path.exists(bin_path):
                    with open(bin_path, "rb") as bf:
                        buffers.append(bf.read())
                else:
                    buffers.append(b"")

    asset = gltf_json.get("asset", {})
    if "generator" in asset:
        mesh.metadata["Creator"] = asset["generator"]
    if "version" in asset:
        mesh.metadata["glTF Version"] = asset["version"]

    for mat in gltf_json.get("materials", []):
        mesh.materials.append({"name": mat.get("name", "Material"), "type": "PBR Metallic-Roughness", "properties": {}})

    for img in gltf_json.get("images", []):
        uri = img.get("uri", img.get("name", "Embedded Texture"))
        exists = os.path.exists(os.path.join(base_dir, uri)) if uri and not uri.startswith("data:") else True
        mesh.textures.append({"name": img.get("name", os.path.basename(uri)), "filename": uri, "exists": exists})

    for anim in gltf_json.get("animations", []):
        mesh.animations.append(anim.get("name", "AnimationClip"))

    for node in gltf_json.get("nodes", []):
        mesh.hierarchy.append({
            "id": str(len(mesh.hierarchy)),
            "name": node.get("name", f"Node_{len(mesh.hierarchy)}"),
            "type": "glTF Node",
            "parent_id": "0",
            "info": "Mesh" if "mesh" in node else "Transform",
        })

    accessors = gltf_json.get("accessors", [])
    buffer_views = gltf_json.get("bufferViews", [])

    def read_accessor(acc_idx):
        if acc_idx is None or acc_idx >= len(accessors):
            return []
        acc = accessors[acc_idx]
        bv_idx = acc.get("bufferView")
        if bv_idx is None or bv_idx >= len(buffer_views):
            return []
        bv = buffer_views[bv_idx]
        buf_idx = bv.get("buffer", 0)
        if buf_idx >= len(buffers):
            return []
        buf = buffers[buf_idx]

        offset = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
        count = acc.get("count", 0)
        comp_type = acc.get("componentType", 5126)
        acc_type = acc.get("type", "SCALAR")

        num_comp = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}.get(acc_type, 1)
        fmt_char = {5120: "b", 5121: "B", 5122: "h", 5123: "H", 5125: "I", 5126: "f"}.get(comp_type, "f")
        elem_size = struct.calcsize("<" + fmt_char * num_comp)
        stride = bv.get("byteStride", elem_size)

        results = []
        for i in range(count):
            pos = offset + i * stride
            if pos + elem_size <= len(buf):
                val = struct.unpack_from("<" + fmt_char * num_comp, buf, pos)
                results.append(val[0] if num_comp == 1 else val)
        return results

    for gmesh in gltf_json.get("meshes", []):
        mname = gmesh.get("name", "glTF_Mesh")
        for prim in gmesh.get("primitives", []):
            attrs = prim.get("attributes", {})
            pos_acc = attrs.get("POSITION")
            verts = read_accessor(pos_acc)
            if not verts:
                continue

            v_offset = len(mesh.vertices)
            mesh.vertices.extend([(float(v[0]), float(v[1]), float(v[2])) for v in verts])

            idx_acc = prim.get("indices")
            indices = read_accessor(idx_acc)
            faces_added = 0
            if indices:
                for i in range(0, len(indices) - 2, 3):
                    mesh.faces.append((int(indices[i]) + v_offset, int(indices[i + 1]) + v_offset, int(indices[i + 2]) + v_offset))
                    faces_added += 1
            else:
                for i in range(0, len(verts) - 2, 3):
                    mesh.faces.append((v_offset + i, v_offset + i + 1, v_offset + i + 2))
                    faces_added += 1

            mesh.submeshes.append({"name": mname, "vertex_count": len(verts), "face_count": faces_added})

    mesh.finalize()
    return mesh


# ==============================================================================
# ☆ 5. STANFORD PLY PARSER (.ply)
# ==============================================================================
def parse_ply(file_path):
    mesh = MeshData(file_path)
    mesh.format_name = "Stanford PLY"
    mesh.metadata["Format"] = "Polygon File Format (.ply)"

    with open(file_path, "rb") as f:
        raw = f.read()

    header_end = raw.find(b"end_header\n")
    if header_end == -1:
        header_end = raw.find(b"end_header\r\n")
        body_start = header_end + 12
    else:
        body_start = header_end + 11

    if header_end == -1:
        raise ValueError("Invalid PLY header.")

    header_text = raw[:header_end].decode("ascii", errors="replace")
    fmt = "ascii"
    v_count = 0
    f_count = 0

    for line in header_text.splitlines():
        parts = line.strip().split()
        if not parts:
            continue
        if parts[0] == "format" and len(parts) >= 2:
            fmt = parts[1]
            mesh.metadata["Encoding"] = fmt
        elif parts[0] == "element" and len(parts) >= 3:
            if parts[1] == "vertex":
                v_count = int(parts[2])
            elif parts[1] == "face":
                f_count = int(parts[2])

    if fmt == "ascii":
        body_lines = raw[body_start:].decode("ascii", errors="replace").splitlines()
        idx = 0
        for _ in range(v_count):
            if idx >= len(body_lines):
                break
            vals = body_lines[idx].split()
            idx += 1
            if len(vals) >= 3:
                mesh.vertices.append((float(vals[0]), float(vals[1]), float(vals[2])))

        for _ in range(f_count):
            if idx >= len(body_lines):
                break
            vals = [int(x) for x in body_lines[idx].split()]
            idx += 1
            if vals and len(vals) >= vals[0] + 1:
                n = vals[0]
                mesh.faces.append(tuple(vals[1:1 + n]))

    mesh.submeshes.append({
        "name": os.path.basename(file_path),
        "vertex_count": len(mesh.vertices),
        "face_count": len(mesh.faces),
    })
    mesh.finalize()
    return mesh


# ==============================================================================
# ☆ SAMPLE 3D ASSET GENERATOR (FOR INSTANT WORKFLOW DEMO)
# ==============================================================================
def create_sample_fbx(output_path):
    """Creates a rich sample Kaydara ASCII FBX model (Starlight Octahedron Crystal + Orbit Ring + Rigging/Materials)."""
    # Build vertices & faces for a Celestial Crystal + Orbital Ring
    verts = [
        # Central crystal octahedron (indices 0..5)
        (0.0, 2.2, 0.0),    # 0 Top apex
        (1.0, 0.0, 1.0),    # 1 Front-Right
        (-1.0, 0.0, 1.0),   # 2 Front-Left
        (-1.0, 0.0, -1.0),  # 3 Back-Left
        (1.0, 0.0, -1.0),   # 4 Back-Right
        (0.0, -2.2, 0.0),   # 5 Bottom apex
    ]
    faces = [
        (0, 2, 1), (0, 1, 4), (0, 4, 3), (0, 3, 2),
        (5, 1, 2), (5, 4, 1), (5, 3, 4), (5, 2, 3),
    ]

    # Add an outer celestial ring of 12 segments
    ring_seg = 12
    r_in = 1.9
    r_out = 2.4
    base_idx = len(verts)
    for i in range(ring_seg):
        ang = (2.0 * math.pi * i) / ring_seg
        c, s = math.cos(ang), math.sin(ang)
        verts.append((r_in * c, 0.25 * s, r_in * s))
        verts.append((r_out * c, 0.25 * s, r_out * s))
        verts.append((r_out * c, -0.25 * s, r_out * s))
        verts.append((r_in * c, -0.25 * s, r_in * s))

    for i in range(ring_seg):
        i0 = base_idx + i * 4
        i1 = base_idx + ((i + 1) % ring_seg) * 4
        # Top, outer, bottom, inner quads of ring segment
        faces.append((i0, i0 + 1, i1 + 1, i1))
        faces.append((i0 + 1, i0 + 2, i1 + 2, i1 + 1))
        faces.append((i0 + 2, i0 + 3, i1 + 3, i1 + 2))
        faces.append((i0 + 3, i0, i1, i1 + 3))

    flat_verts = []
    for x, y, z in verts:
        flat_verts.extend([f"{x:.4f}", f"{y:.4f}", f"{z:.4f}"])

    flat_indices = []
    for f in faces:
        for idx in f[:-1]:
            flat_indices.append(str(idx))
        flat_indices.append(str(-(f[-1] + 1)))

    fbx_content = f"""; FBX 7.4.0 project file
; Created by Cassiopeia Studios - StellarViewer Sample Generator
FBXHeaderExtension:  {{
    FBXHeaderVersion: 1003
    FBXVersion: 7400
    Creator: "StellarViewer Procedural Asset Synthesizer v1.0"
}}
GlobalSettings:  {{
    Version: 1000
    Properties70:  {{
        P: "UpAxis", "int", "Integer", "",1
        P: "UnitScaleFactor", "double", "Number", "",1.0
    }}
}}
Objects:  {{
    Geometry: 100001, "Geometry::CelestialCrystal", "Mesh" {{
        Vertices: *{len(flat_verts)} {{
            a: {",".join(flat_verts)}
        }}
        PolygonVertexIndex: *{len(flat_indices)} {{
            a: {",".join(flat_indices)}
        }}
    }}
    Model: 200001, "Model::CelestialCore_Mesh", "Mesh" {{
        Version: 232
        Properties70:  {{
            P: "Lcl Translation", "Lcl Translation", "", "A",0,0,0
            P: "Lcl Rotation", "Lcl Rotation", "", "A",0,0,0
            P: "Lcl Scaling", "Lcl Scaling", "", "A",1,1,1
        }}
    }}
    Model: 200002, "Model::Root_Bone", "LimbNode" {{
        Version: 232
    }}
    Model: 200003, "Model::OrbitRing_Bone", "LimbNode" {{
        Version: 232
    }}
    Material: 300001, "Material::StarlightCrystal_Mtl", "" {{
        Version: 102
        ShadingModel: "phong"
    }}
    Material: 300002, "Material::GoldTrim_Mtl", "" {{
        Version: 102
        ShadingModel: "phong"
    }}
    Texture: 400001, "Texture::CrystalAlbedo", "" {{
        RelativeFilename: "crystal_albedo.png"
    }}
    AnimationStack: 500001, "AnimStack::Idle_Hover_Loop", "" {{
    }}
    AnimationStack: 500002, "AnimStack::Warp_Pulse", "" {{
    }}
}}
Connections:  {{
    C: "OO",100001,200001
    C: "OO",300001,200001
    C: "OO",200003,200002
}}
"""
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(fbx_content)
    return output_path


def _pack_fbx_node_32(name, props_bytes_list, children_bytes=b""):
    """Packs a 32-bit Kaydara FBX Binary node record (v7400)."""
    name_b = name.encode("utf-8")
    props_blob = b"".join(props_bytes_list)
    # Note: end_offset is patched relative to file stream; here we return a builder tuple
    return (name_b, len(props_bytes_list), props_blob, children_bytes)


def create_sample_binary_fbx(output_path):
    """Creates a genuine Kaydara FBX Binary v7400 file with zlib-compressed double/int32 geometry arrays."""
    # Geodesic-style icosahedron / star core
    t = (1.0 + math.sqrt(5.0)) / 2.0
    verts = [
        (-1,  t,  0), ( 1,  t,  0), (-1, -t,  0), ( 1, -t,  0),
        ( 0, -1,  t), ( 0,  1,  t), ( 0, -1, -t), ( 0,  1, -t),
        ( t,  0, -1), ( t,  0,  1), (-t,  0, -1), (-t,  0,  1),
    ]
    tris = [
        (0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11),
        (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
        (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9),
        (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1),
    ]

    flat_d = []
    for vx, vy, vz in verts:
        flat_d.extend([float(vx), float(vy), float(vz)])
    raw_v_bytes = struct.pack(f"<{len(flat_d)}d", *flat_d)
    comp_v_bytes = zlib.compress(raw_v_bytes)
    prop_verts = b"d" + struct.pack("<III", len(flat_d), 1, len(comp_v_bytes)) + comp_v_bytes

    flat_i = []
    for i0, i1, i2 in tris:
        flat_i.extend([i0, i1, -(i2 + 1)])
    raw_i_bytes = struct.pack(f"<{len(flat_i)}i", *flat_i)
    comp_i_bytes = zlib.compress(raw_i_bytes)
    prop_indices = b"i" + struct.pack("<III", len(flat_i), 1, len(comp_i_bytes)) + comp_i_bytes

    def prop_str(s):
        b = s.encode("utf-8")
        return b"S" + struct.pack("<I", len(b)) + b

    def prop_i64(val):
        return b"L" + struct.pack("<q", val)

    def write_node(buf, name, props_list, children_fn=None):
        start_pos = len(buf)
        name_b = name.encode("utf-8")
        props_blob = b"".join(props_list)
        buf.extend(struct.pack("<IIIB", 0, len(props_list), len(props_blob), len(name_b)))
        buf.extend(name_b)
        buf.extend(props_blob)
        if children_fn:
            children_fn(buf)
            buf.extend(b"\x00" * 13)  # 32-bit null terminator record
        end_pos = len(buf)
        struct.pack_into("<I", buf, start_pos, end_pos)

    buf = bytearray(FBX_BINARY_MAGIC)
    buf.extend(struct.pack("<I", 7400))

    # 1. FBXHeaderExtension
    def build_hdr(b):
        write_node(b, "Creator", [prop_str("StellarViewer Binary FBX Synthesizer v1.0")])
    write_node(buf, "FBXHeaderExtension", [], build_hdr)

    # 2. Objects
    def build_objects(b):
        def build_geom(gb):
            write_node(gb, "Vertices", [prop_verts])
            write_node(gb, "PolygonVertexIndex", [prop_indices])
        write_node(b, "Geometry", [prop_i64(9001), prop_str("OrbitalBeacon_Geo\x00\x01Geometry"), prop_str("Mesh")], build_geom)
        write_node(b, "Model", [prop_i64(9002), prop_str("OrbitalBeacon_Core\x00\x01Model"), prop_str("Mesh")])
        write_node(b, "Material", [prop_i64(9003), prop_str("PlasmaHull_Shader\x00\x01Material"), prop_str("")])
    write_node(buf, "Objects", [], build_objects)

    # 3. Connections
    def build_conns(b):
        write_node(b, "C", [prop_str("OO"), prop_i64(9001), prop_i64(9002)])
        write_node(b, "C", [prop_str("OO"), prop_i64(9003), prop_i64(9002)])
    write_node(buf, "Connections", [], build_conns)

    buf.extend(b"\x00" * 13)
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "wb") as f:
        f.write(bytes(buf))
    return output_path

