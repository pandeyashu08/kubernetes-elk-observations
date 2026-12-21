"""Conceptual isometric illustration of the Kubernetes Observability Lab.
Run from the repository root:
  blender -b --python diagrams/overall-architecture/build_scene.py
"""
import bpy
import glob
import math
import os

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------- helpers ----------
def make_material(name, color, rough=0.45, metal=0.1, emission=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emission > 0:
        bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission
    return mat


def add_box(name, size, location, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    obj.data.materials.append(mat)
    return obj


# ---------- palette (linear RGB) ----------
NAVY_BG   = (0.003, 0.008, 0.030)
HOST      = (0.020, 0.035, 0.080)
LIBVIRT   = (0.000, 0.100, 0.170)
NET_CYAN  = (0.000, 0.600, 0.900)
K8S_PLATE = (0.010, 0.060, 0.250)
K8S_VM    = (0.030, 0.200, 0.700)
ELK_PLATE = (0.250, 0.080, 0.005)
ELK_VM    = (0.700, 0.250, 0.020)

TXT_WHITE  = (0.85, 0.92, 1.00)
TXT_MUTED  = (0.35, 0.45, 0.62)
TXT_BLUE   = (0.20, 0.50, 1.00)
TXT_ORANGE = (1.00, 0.45, 0.08)
TXT_CYAN   = (0.00, 0.80, 1.00)

# ---------- world ----------
world = bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (*NAVY_BG, 1.0)
bg.inputs[1].default_value = 1.0

# ---------- scene geometry ----------
m_host   = make_material("Host", HOST, rough=0.5, metal=0.3)
m_virt   = make_material("Libvirt", LIBVIRT, rough=0.3, metal=0.2, emission=0.25)
m_net    = make_material("Network", NET_CYAN, rough=0.2, metal=0.0, emission=2.5)
m_kplate = make_material("K8sPlate", K8S_PLATE, rough=0.4, metal=0.2, emission=0.2)
m_eplate = make_material("ElkPlate", ELK_PLATE, rough=0.4, metal=0.2, emission=0.2)
m_k8s    = make_material("K8sVM", K8S_VM, rough=0.35, metal=0.2, emission=0.3)
m_elk    = make_material("ElkVM", ELK_VM, rough=0.35, metal=0.2, emission=0.3)

add_box("FedoraHost", (15.0, 8.5, 0.6), (0, 0, 0.3), m_host)
add_box("KVM_libvirt", (14.2, 7.7, 0.2), (0, 0, 0.7), m_virt)
add_box("Net_virbr1", (12.4, 0.5, 0.15), (0, -2.6, 0.875), m_net)
add_box("Plate_Kubernetes", (8.2, 4.2, 0.1), (-3.5, 0.5, 0.85), m_kplate)
add_box("Plate_ELK", (3.6, 4.2, 0.1), (4.3, 0.5, 0.85), m_eplate)

VM_X = {"k8s_master": -5.4, "k8s_worker": -1.6, "elk_server": 4.3}
VM_Y = 0.6
add_box("VM_k8s_master", (2.4, 2.4, 1.6), (VM_X["k8s_master"], VM_Y, 1.7), m_k8s)
add_box("VM_k8s_worker", (2.4, 2.4, 1.6), (VM_X["k8s_worker"], VM_Y, 1.7), m_k8s)
add_box("VM_elk_server", (2.4, 2.4, 1.6), (VM_X["elk_server"], VM_Y, 1.7), m_elk)
for vm, x in VM_X.items():
    add_box("Link_" + vm, (0.18, 2.0, 0.12), (x, -1.6, 0.87), m_net)

# ---------- camera (isometric, aimed at a target) ----------
target = bpy.data.objects.new("Target", None)
target.location = (0, 0.3, 2.5)
scene.collection.objects.link(target)

cam_data = bpy.data.cameras.new("Cam")
cam_data.type = 'ORTHO'
cam_data.ortho_scale = 28.0
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
cam.location = (target.location.x + 14, target.location.y - 14, target.location.z + 14)
con = cam.constraints.new('TRACK_TO')
con.target = target
con.track_axis = 'TRACK_NEGATIVE_Z'
con.up_axis = 'UP_Y'
scene.camera = cam

# ---------- text ----------
FONT = None
for pattern in ("/usr/share/fonts/**/Inter*.ttf", "/usr/share/fonts/**/Inter*.otf"):
    hits = sorted([h for h in glob.glob(pattern, recursive=True) if "Italic" not in h],
                  key=lambda h: (0 if "SemiBold" in h else 1 if "Medium" in h else 2 if "Regular" in h else 3, h))
    if hits:
        try:
            FONT = bpy.data.fonts.load(hits[0])
            print("FONT:", hits[0])
            break
        except Exception as exc:
            print("Font load failed:", exc)
if FONT is None:
    print("FONT: using Blender default")

_text_mats = {}


def add_text(name, body, loc, size, color, align='CENTER', parent_to_cam=False):
    if color not in _text_mats:
        _text_mats[color] = make_material("Txt_%d" % len(_text_mats), color,
                                          rough=0.6, metal=0.0, emission=1.4)
    curve = bpy.data.curves.new(name, 'FONT')
    curve.body = body
    curve.size = size
    curve.align_x = align
    curve.align_y = 'CENTER'
    curve.extrude = 0.01
    curve.resolution_u = 8
    if FONT is not None:
        curve.font = FONT
    obj = bpy.data.objects.new(name, curve)
    scene.collection.objects.link(obj)
    obj.data.materials.append(_text_mats[color])
    try:
        obj.visible_shadow = False
    except Exception:
        pass
    if parent_to_cam:
        obj.parent = cam
        obj.location = loc
    else:
        obj.location = loc
        c = obj.constraints.new('COPY_ROTATION')
        c.target = cam
    return obj


def vm_label(key, name, ip, role, role_color):
    x = VM_X[key]
    add_text("L_name_" + key, name, (x, VM_Y, 5.15), 0.50, TXT_WHITE)
    add_text("L_ip_" + key, ip, (x, VM_Y, 4.55), 0.38, TXT_MUTED)
    add_text("L_role_" + key, role, (x, VM_Y, 4.00), 0.34, role_color)


vm_label("k8s_master", "k8s-master", "192.168.100.10", "Control plane", TXT_BLUE)
vm_label("k8s_worker", "k8s-worker", "192.168.100.11", "Worker node", TXT_BLUE)
vm_label("elk_server", "elk-server", "192.168.100.12",
         "Elasticsearch · Logstash · Kibana", TXT_ORANGE)

add_text("H_k8s", "Kubernetes cluster · v1.37.4", (-3.5, VM_Y, 7.6), 0.50, TXT_BLUE)
add_text("H_elk", "Elastic Stack 9.6.0", (4.3, VM_Y, 6.5), 0.50, TXT_ORANGE)

# Screen-space text (parented to the camera): title and legend
add_text("Title", "Kubernetes Observability Lab", (-13.5, 7.1, -10), 0.80,
         TXT_WHITE, align='LEFT', parent_to_cam=True)
add_text("Subtitle",
         "Self-hosted learning lab · Kubernetes and the Elastic Stack on KVM/libvirt",
         (-13.5, 6.2, -10), 0.38, TXT_MUTED, align='LEFT', parent_to_cam=True)
add_text("Legend_net",
         "Internal network: virbr1 · 192.168.100.0/24 · gateway 192.168.100.1",
         (-13.5, -6.2, -10), 0.36, TXT_CYAN, align='LEFT', parent_to_cam=True)
add_text("Legend_host",
         "Host: Fedora Linux · KVM / libvirt · 3 × AlmaLinux 10.3 VMs",
         (-13.5, -6.8, -10), 0.36, TXT_WHITE, align='LEFT', parent_to_cam=True)
add_text("Legend_note",
         "Conceptual illustration: simplified, not to scale",
         (-13.5, -7.4, -10), 0.36, TXT_MUTED, align='LEFT', parent_to_cam=True)

# ---------- light ----------
sun_data = bpy.data.lights.new("Sun", 'SUN')
sun_data.energy = 3.0
sun = bpy.data.objects.new("Sun", sun_data)
sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(25))
scene.collection.objects.link(sun)

# ---------- render (small test size) ----------
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 2560
scene.render.resolution_y = 1440
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'Standard'
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = os.path.join(OUT_DIR, "hero.png")
try:
    scene.eevee.taa_render_samples = 64
except Exception as exc:
    print("Could not set EEVEE samples:", exc)

bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "hero.blend"))
print("DONE: rendered and saved in", OUT_DIR)
