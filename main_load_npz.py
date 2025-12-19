import cv2
import numpy as np
import networkx as nx
import math
import ctypes

# -------- CONFIG --------
IMAGE_PATH = r"C:\Users\BTIS\Desktop\image_scaling_map\map3.png"
POINTS_FILE = "points_data.npz"

# -------- LOAD IMAGE --------
img = cv2.imread(IMAGE_PATH)
if img is None:
    raise Exception("Image not found!")

orig_h, orig_w = img.shape[:2]

# --- AUTO SCALE: image fits 90% of screen width/height ---
try:
    user32 = ctypes.windll.user32
    screen_w = user32.GetSystemMetrics(0)
    screen_h = user32.GetSystemMetrics(1)
except:
    screen_w, screen_h = 1920, 1080

max_w = int(screen_w * 0.9)
max_h = int(screen_h * 0.9)
scale_factor = min(max_w / orig_w, max_h / orig_h)
DISPLAY_SCALE = scale_factor

def make_view():
    return cv2.resize(img, (int(orig_w * DISPLAY_SCALE), int(orig_h * DISPLAY_SCALE)), interpolation=cv2.INTER_AREA)

canvas = make_view()

# --- window center ---
cv2.namedWindow("Routes", cv2.WINDOW_NORMAL)
window_w, window_h = int(orig_w * DISPLAY_SCALE), int(orig_h * DISPLAY_SCALE)
cv2.resizeWindow("Routes", window_w, window_h)
x_offset = (screen_w - window_w) // 2
y_offset = (screen_h - window_h) // 2
cv2.moveWindow("Routes", x_offset, y_offset)

# -------- LOAD SAVED POINTS & EDGES --------
data = np.load(POINTS_FILE, allow_pickle=True)
points = data["points"].tolist()
edges = data["edges"].tolist()
labels = [f"({i})" for i in range(len(points))]

def to_view(pt):
    x, y = pt
    return (int(x * DISPLAY_SCALE), int(y * DISPLAY_SCALE))

# -------- BUILD GRAPH --------
G = nx.Graph()
for i, label in enumerate(labels):
    G.add_node(label, pos=tuple(map(int, points[i])))
for (i, j) in edges:
    xi, yi = points[i]
    xj, yj = points[j]
    dist = math.dist((xi, yi), (xj, yj))
    G.add_edge(labels[i], labels[j], weight=dist)

# -------- DRAW ALL ROUTES --------
for i, (x, y) in enumerate(points):
    rx, ry = to_view((x, y))
    cv2.circle(canvas, (rx, ry), 3, (0, 255, 0), -1)
    cv2.putText(canvas, labels[i], (rx + 5, ry - 5),
                cv2.FONT_HERSHEY_SIMPLEX, 0.3, (0, 255, 0), 1)
for (i, j) in edges:
    cv2.line(canvas, to_view(points[i]), to_view(points[j]), (0, 200, 0), 2)

# -------- START/END POINTS --------
print(" Step: Click 2 points (Start & End) near route to find shortest path.")
start_end_clicks = []

def from_view(x, y):
    return (int(x / DISPLAY_SCALE), int(y / DISPLAY_SCALE))

def get_points(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN:
        real = from_view(x, y)
        start_end_clicks.append(real)
        cv2.circle(canvas, (x, y), 5, (255, 0, 0), -1)
        cv2.imshow("Routes", canvas)

cv2.imshow("Routes", canvas)
cv2.setMouseCallback("Routes", get_points)
cv2.waitKey(0)
cv2.destroyAllWindows()

if len(start_end_clicks) != 2:
    print(" Please click exactly 2 points!")
    raise SystemExit()

# -------- FIND NEAREST NODES --------
def nearest_label(pt):
    x, y = pt
    return min(labels, key=lambda l: math.dist((x, y), G.nodes[l]['pos'])) #euclidean distance

start_label = nearest_label(start_end_clicks[0])
end_label = nearest_label(start_end_clicks[1])

print(f"Start: {start_label}, End: {end_label}")

# -------- FIND SHORTEST PATH --------
path = nx.shortest_path(G, start_label, end_label, weight='weight')
print("Shortest Path:", path)

# -------- DRAW PATH --------
img_path = img.copy()
for i in range(len(path) - 1):
    pt1 = G.nodes[path[i]]['pos']
    pt2 = G.nodes[path[i + 1]]['pos']
    cv2.line(img_path, pt1, pt2, (255, 0, 0), 3)

# resize & show
cv2.namedWindow("Shortest Path", cv2.WINDOW_NORMAL)
cv2.resizeWindow("Shortest Path", window_w, window_h)
cv2.moveWindow("Shortest Path", x_offset, y_offset)
cv2.imshow("Shortest Path", cv2.resize(img_path, (window_w, window_h)))
cv2.waitKey(0)
cv2.destroyAllWindows()
