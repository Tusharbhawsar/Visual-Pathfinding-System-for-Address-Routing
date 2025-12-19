import cv2
import math
import numpy as np
import os
import ctypes
import heapq
import json

# ------------- CONFIG -------------
IMAGE_PATH = r"C:\Users\BTIS\Desktop\image_scaling_map\kumb.png"
# MASK_FILE = "mask_data_pho.npy"  # pre-saved mask
MASK_FILE = "mask_data_k.npy"  # pre-saved mask

DRAW_THICKNESS = 8  # for visualization

# ------------- LOAD IMAGE -------------
img = cv2.imread(IMAGE_PATH)
if img is None:
    raise Exception("Image not found!")

orig_h, orig_w = img.shape[:2]

# --- AUTO SCALE ---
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

# --- center window ---
cv2.namedWindow("Routes", cv2.WINDOW_NORMAL)
window_w, window_h = int(orig_w * DISPLAY_SCALE), int(orig_h * DISPLAY_SCALE)
cv2.resizeWindow("Routes", window_w, window_h)
x_offset = (screen_w - window_w) // 2
y_offset = (screen_h - window_h) // 2
cv2.moveWindow("Routes", x_offset, y_offset)

# ------------- LOAD MASK -------------
if not os.path.exists(MASK_FILE):
    raise Exception(f"Mask file '{MASK_FILE}' not found! Draw it first using original script.")

mask = np.load(MASK_FILE)
# data = mask.tolist()

print(mask , "--------")

print(f"Loaded mask from '{MASK_FILE}'")

# ----------- SHOW BINARY MASK -----------
# print("Displaying binary mask (white = routes)...")
# mask_preview = cv2.resize(mask, (window_w, window_h), interpolation=cv2.INTER_NEAREST)
# cv2.imshow("Binary Mask", mask_preview)
# cv2.waitKey(0)
# cv2.destroyWindow("Binary Mask")
# ---------------------------------------


# --- visualize mask overlay ---
def redraw_canvas():
    global canvas
    canvas = make_view()
    res_mask = cv2.resize(mask, (window_w, window_h), interpolation=cv2.INTER_NEAREST)
    canvas[res_mask > 0] = (0, 200, 0)
    cv2.imshow("Routes", canvas)

def to_view(pt):
    x, y = pt
    return (int(x * DISPLAY_SCALE), int(y * DISPLAY_SCALE))

def from_view(x, y):
    return (int(x / DISPLAY_SCALE), int(y / DISPLAY_SCALE))

# ------------- STEP: PICK START/END -------------
print(" Step: Click 2 points (Start & End) near route to find shortest path.")
start_end_clicks = []

def get_points(event, x, y, flags, param):
    global start_end_clicks
    if event == cv2.EVENT_LBUTTONDOWN:
        real = from_view(x, y)
        start_end_clicks.append(real)
        cv2.circle(canvas, (x, y), 3, (255, 0, 0), -1)
        cv2.imshow("Routes", canvas)

redraw_canvas()
cv2.setMouseCallback("Routes", get_points)
cv2.waitKey(0)
cv2.destroyAllWindows()

if len(start_end_clicks) != 2:
    print(" Please click exactly 2 points!")
    raise SystemExit()

# ------------- SNAP TO NEAREST ROUTE POINT -------------
def find_nearest_on_route(pt):
    route_points = np.argwhere(mask == 255)
    if len(route_points) == 0:
        raise Exception("No routes drawn in mask!")
    route_points = route_points[:, [1, 0]]  # convert to (x, y)
    diffs = route_points - np.array(pt)
    dists = np.hypot(diffs[:, 0], diffs[:, 1])
    idx = np.argmin(dists)
    return tuple(route_points[idx])

start_pt = find_nearest_on_route(start_end_clicks[0])
end_pt = find_nearest_on_route(start_end_clicks[1])
print(f"Snapped Start: {start_pt}, End: {end_pt}")

# ------------- A* PATHFINDING -------------
def a_star(start, goal):
    def heuristic(a, b):
        return math.hypot(a[0] - b[0], a[1] - b[1])

    directions = [(-1, -1), (-1, 0), (-1, 1),
                  (0, -1), (0, 1),
                  (1, -1), (1, 0), (1, 1)]
    costs = [math.sqrt(2), 1, math.sqrt(2),
             1, 1,
             math.sqrt(2), 1, math.sqrt(2)]

    frontier = []
    heapq.heappush(frontier, (0, start))
    came_from = {start: None} 
    g_score = {start: 0}

    while frontier:
        _, current = heapq.heappop(frontier)
        if current == goal:
            break
        for d, cost in zip(directions, costs):
            nx, ny = current[0] + d[0], current[1] + d[1]
            if 0 <= nx < orig_w and 0 <= ny < orig_h and mask[ny, nx] == 255:
                neighbor = (nx, ny)
                tentative_g = g_score[current] + cost
                if neighbor not in g_score or tentative_g < g_score[neighbor]:
                    g_score[neighbor] = tentative_g
                    f_score = tentative_g + heuristic(neighbor, goal)
                    heapq.heappush(frontier, (f_score, neighbor))
                    came_from[neighbor] = current

    if goal not in came_from:
        print("No path found!")
        return None

    path = []
    current = goal
    while current != start:
        path.append(current)
        current = came_from[current]
    path.append(start)
    path.reverse()
    return path

# ------------- RUN PATHFINDING -------------
path = a_star(start_pt, end_pt)
if path:
    # print(f"Shortest path found: {len(path)} points\n")

    #  Ye line exact np.int64 format me print karegi
    formatted = ", ".join([f"(np.int64({p[0]}), np.int64({p[1]}))" for p in path])
    # print(formatted)

    # visualize path
    img_path = img.copy()
    pts = np.array(path, dtype=np.int32)
    cv2.polylines(img_path, [pts], isClosed=False, color=(255, 0, 0), thickness=5)

    cv2.imshow("Shortest Path", cv2.resize(img_path, (window_w, window_h)))
    cv2.waitKey(0)
    cv2.destroyAllWindows()
else:
    print("No valid path found between points!")


# llp