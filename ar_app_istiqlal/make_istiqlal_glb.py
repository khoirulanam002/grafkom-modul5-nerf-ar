"""make_istiqlal_glb.py
---------------------------------------------------------------
Ubah model Masjid Istiqlal dari Modul 3/4 (OBJ + tekstur PNG)
menjadi satu file .glb yang siap dipakai di <model-viewer> AR.

Dihasilkan dari:
  assets/istiqlal.obj      -> geometri (Modul 3 generate_istiqlal.py)
  assets/istiqlal_texture.png -> atlas tekstur 768x256 (Modul 4)

Cara pakai (jalankan di dalam folder ini):
    python make_istiqlal_glb.py

Keluaran:
  assets/istiqlal.glb      -> model tunggal, skala baku 1 meter
                              (terbesar sumbu = 1 m, cocok AR di meja)

Catatan teknis:
- OBJ asli pakai satuan "dunia bebas" (badar utama lebar 6, tinggi 8).
  Skala dikubah otomatis sehingga sumbu terpanjang = 1,0 meter, dengan
  dasar masjid di y = 0. Cocok untuk ar-scale="fixed" di Modul 5.
- Normal dihitung ulang (flat shading per segitiga) karena OBJ asli
  tidak menyimpan normal.
- Koordinat tekstur V dibalik (OBJ V=0 di bawah -> glTF V=0 di atas)
  agar tekstur tidak terbalik.
---------------------------------------------------------------
"""
from __future__ import annotations

import os
import numpy as np
import pygltflib as gltf
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
OBJ_PATH = os.path.join(ASSETS, "istiqlal.obj")
TEX_PATH = os.path.join(ASSETS, "istiqlal_texture.png")
GLB_PATH = os.path.join(ASSETS, "istiqlal.glb")


def load_obj(path):
    """Baca OBJ sederhana: v, vt, f (format v/vt, tanpa vn)."""
    positions = []
    uvs = []
    faces = []  # setiap item: daftar (pos_idx, uv_idx) per titik segitiga

    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("v "):
                _, x, y, z = line.split()
                positions.append((float(x), float(y), float(z)))
            elif line.startswith("vt "):
                parts = line.split()
                u = float(parts[1])
                v = float(parts[2])
                # glTF: V=0 di atas. OBJ asli: V=0 di bawah -> dibalik.
                uvs.append((u, 1.0 - v))
            elif line.startswith("f "):
                parts = line.split()[1:]
                tri = []
                for p in parts:
                    vi, vti = p.split("/")
                    tri.append((int(vi) - 1, int(vti) - 1))
                if len(tri) == 3:
                    faces.append(tri)
                elif len(tri) > 3:
                    # triangulasi fan jika ada poligon > 3 titik
                    for i in range(1, len(tri) - 1):
                        faces.append([tri[0], tri[i], tri[i + 1]])
    return positions, uvs, faces


def compute_face_normals(positions, faces):
    """Normal datar (flat) per segitiga, diturunkan dari silang tepi."""
    normals = [(0.0, 0.0, 0.0) for _ in positions]
    for tri in faces:
        p0 = np.array(positions[tri[0][0]], dtype=np.float64)
        p1 = np.array(positions[tri[1][0]], dtype=np.float64)
        p2 = np.array(positions[tri[2][0]], dtype=np.float64)
        n = np.cross(p1 - p0, p2 - p0)
        ln = np.linalg.norm(n)
        n = (n / ln) if ln > 0 else np.array([0.0, 1.0, 0.0])
        for idx in tri:
            vi = idx[0]
            cx, cy, cz = normals[vi]
            normals[vi] = (cx + n[0], cy + n[1], cz + n[2])
    out = []
    for n in normals:
        v = np.array(n, dtype=np.float64)
        ln = np.linalg.norm(v)
        v = (v / ln) if ln > 0 else np.array([0.0, 1.0, 0.0])
        out.append(tuple(float(c) for c in v))
    return out


def main():
    positions, uvs, faces = load_obj(OBJ_PATH)
    print("vertex   :", len(positions))
    print("uv       :", len(uvs))
    print("segitiga :", len(faces))

    pos_arr = np.array(positions, dtype=np.float32)

    # ---- skala agar sumbu terpanjang = 1,0 meter (AR nyaman di meja) ----
    mins = pos_arr.min(axis=0)
    maxs = pos_arr.max(axis=0)
    extents = maxs - mins
    max_extent = float(extents.max())
    scale = 1.0 / max_extent
    print("ekstens asli :", extents, "| skala :", scale)
    pos_arr = pos_arr * scale

    # taruhkan dasar masjid di y = 0
    pos_arr[:, 1] -= pos_arr[:, 1].min()

    normals = compute_face_normals(positions, faces)
    norm_arr = np.array(normals, dtype=np.float32)
    uv_arr = np.array(uvs, dtype=np.float32)

    # buffer indeks (setiap vertex unik karena OBJ asli tidak bersharing)
    index_list = []
    for tri in faces:
        for vi, _ in tri:
            index_list.append(vi)
    index_arr = np.array(index_list, dtype=np.uint32)

    # ---- siapkan tekstur ----
    im = Image.open(TEX_PATH).convert("RGB")
    tex_w, tex_h = im.size
    # Simpan sebagai PNG bytes (glTF image harus PNG/JPEG, bukan raw RGB)
    import io
    png_buf = io.BytesIO()
    im.save(png_buf, format="PNG")
    tex_bytes = png_buf.getvalue()
    print("tekstur    :", tex_w, "x", tex_h, "| png bytes:", len(tex_bytes))

    # ---- bangun satu buffer biner besar ----
    def b(arr):
        return np.ascontiguousarray(arr, dtype=np.float32).tobytes() if arr.dtype == np.float32 else arr.tobytes()

    buffer = bytearray()

    def add_section(data):
        offset = len(buffer)
        buffer.extend(data)
        pad = (-len(buffer)) % 4
        buffer.extend(b"\x00" * pad)
        return offset, len(data)

    pos_bytes = b(pos_arr)
    norm_bytes = b(norm_arr)
    uv_bytes = b(uv_arr)
    idx_bytes = index_arr.tobytes()

    off_pos, len_pos = add_section(pos_bytes)
    off_norm, len_norm = add_section(norm_bytes)
    off_uv, len_uv = add_section(uv_bytes)
    off_idx, len_idx = add_section(idx_bytes)
    off_tex, len_tex = add_section(tex_bytes)

    # ---- struktur glTF ----
    g = gltf.GLTF2()
    g.scene = 0
    g.scenes = [gltf.Scene(nodes=[0])]
    g.nodes = [gltf.Node(mesh=0)]
    g.meshes = [gltf.Mesh(primitives=[gltf.Primitive()])]
    prim = g.meshes[0].primitives[0]
    prim.mode = gltf.TRIANGLES

    g.buffers = [gltf.Buffer(byteLength=len(buffer))]
    g.bufferViews = []
    g.accessors = []

    def add_bv(data_len, offset, target=None):
        bv = gltf.BufferView(buffer=0, byteOffset=offset, byteLength=data_len, target=target)
        g.bufferViews.append(bv)
        return len(g.bufferViews) - 1

    bv_pos = add_bv(len_pos, off_pos)
    bv_norm = add_bv(len_norm, off_norm)
    bv_uv = add_bv(len_uv, off_uv)
    bv_idx = add_bv(len_idx, off_idx, target=gltf.ELEMENT_ARRAY_BUFFER)
    bv_tex = add_bv(len_tex, off_tex)

    def add_acc(bv, comp_type, count, type_str, minv=None, maxv=None):
        acc = gltf.Accessor(
            bufferView=bv,
            componentType=comp_type,
            count=count,
            type=type_str,
            min=minv,
            max=maxv,
        )
        g.accessors.append(acc)
        return len(g.accessors) - 1

    acc_pos = add_acc(
        bv_pos, gltf.FLOAT, len(pos_arr), gltf.VEC3,
        pos_arr.min(axis=0).tolist(), pos_arr.max(axis=0).tolist(),
    )
    acc_norm = add_acc(bv_norm, gltf.FLOAT, len(norm_arr), gltf.VEC3)
    acc_uv = add_acc(bv_uv, gltf.FLOAT, len(uv_arr), gltf.VEC2)
    acc_idx = add_acc(
        bv_idx, gltf.UNSIGNED_INT, len(index_arr), gltf.SCALAR,
        [int(index_arr.min())], [int(index_arr.max())],
    )

    prim.attributes = gltf.Attributes(
        POSITION=acc_pos, NORMAL=acc_norm, TEXCOORD_0=acc_uv
    )
    prim.indices = acc_idx
    prim.material = 0

    # materi: tekstur sebagai warna dasar, double sided agar tidak terbalik dalam
    g.materials = [
        gltf.Material(
            pbrMetallicRoughness=gltf.PbrMetallicRoughness(
                baseColorTexture=gltf.TextureInfo(index=0),
                baseColorFactor=[1.0, 1.0, 1.0, 1.0],
                metallicFactor=0.0,
                roughnessFactor=1.0,
            ),
            doubleSided=True,
        )
    ]
    g.textures = [gltf.Texture(source=0, sampler=0)]
    g.samplers = [
        gltf.Sampler(
            magFilter=gltf.LINEAR,
            minFilter=gltf.LINEAR_MIPMAP_LINEAR,
            wrapS=gltf.REPEAT,
            wrapT=gltf.REPEAT,
        )
    ]
    g.images = [
        gltf.Image(bufferView=bv_tex, mimeType="image/png")
    ]

    g.set_binary_blob(bytes(buffer))
    g.save(GLB_PATH)
    print("tersimpan  :", GLB_PATH)
    print("ukuran     :", os.path.getsize(GLB_PATH), "byte")


if __name__ == "__main__":
    main()
