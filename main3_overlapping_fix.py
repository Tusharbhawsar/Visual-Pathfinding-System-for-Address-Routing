#### for freehandline

# import cv2
# import math
# import numpy as np
# import os
# import ctypes
# import heapq

# # ------------- CONFIG -------------
# IMAGE_PATH = r"C:\Users\BTIS\Desktop\image_scaling_map\map.png"
# MASK_FILE = "mask_data.npy"  # optional save
# SNAP_THRESH = 12  # for display snap, but not used in draw
# DRAW_THICKNESS = 3  # line thickness on original

# # ------------- LOAD & PREP -------------
# img = cv2.imread(IMAGE_PATH)
# if img is None:
#     raise Exception("Image not found!")

# orig_h, orig_w = img.shape[:2]

# # --- AUTO SCALE: image fits 90% of screen width/height ---
# try:
#     user32 = ctypes.windll.user32
#     screen_w = user32.GetSystemMetrics(0)
#     screen_h = user32.GetSystemMetrics(1)
# except:
#     screen_w, screen_h = 1920, 1080  # fallback

# max_w = int(screen_w * 0.9)
# max_h = int(screen_h * 0.9)
# scale_factor = min(max_w / orig_w, max_h / orig_h)
# DISPLAY_SCALE = scale_factor  # auto set

# def make_view():
#     return cv2.resize(img, (int(orig_w * DISPLAY_SCALE), int(orig_h * DISPLAY_SCALE)), interpolation=cv2.INTER_AREA)

# canvas = make_view()

# # --- center window ---
# cv2.namedWindow("Routes", cv2.WINDOW_NORMAL)
# window_w, window_h = int(orig_w * DISPLAY_SCALE), int(orig_h * DISPLAY_SCALE)
# cv2.resizeWindow("Routes", window_w, window_h)
# x_offset = (screen_w - window_w) // 2
# y_offset = (screen_h - window_h) // 2
# cv2.moveWindow("Routes", x_offset, y_offset)

# # ------------- STATE -------------
# mask = np.zeros((orig_h, orig_w), dtype=np.uint8)
# mode = "draw_routes"
# drawing = False
# last_pt = None
# start_end_clicks = []

# def to_view(pt):
#     x, y = pt
#     return (int(x * DISPLAY_SCALE), int(y * DISPLAY_SCALE))

# def from_view(x, y):
#     return (int(x / DISPLAY_SCALE), int(y / DISPLAY_SCALE))

# def redraw_canvas():
#     global canvas
#     canvas = make_view()
#     res_mask = cv2.resize(mask, (window_w, window_h), interpolation=cv2.INTER_NEAREST)
#     canvas[res_mask > 0] = (0, 200, 0)
#     cv2.imshow("Routes", canvas)

# def get_points(event, x, y, flags, param):
#     global drawing, last_pt, mode
#     real = from_view(x, y)
#     if mode == "draw_routes":
#         if event == cv2.EVENT_LBUTTONDOWN:
#             drawing = True
#             last_pt = real
#         elif event == cv2.EVENT_MOUSEMOVE:
#             if drawing:
#                 cv2.line(mask, last_pt, real, 255, DRAW_THICKNESS)
#                 last_pt = real
#                 redraw_canvas()
#         elif event == cv2.EVENT_LBUTTONUP:
#             drawing = False
#     elif mode == "start_end":
#         if event == cv2.EVENT_LBUTTONDOWN:
#             start_end_clicks.append(real)
#             cv2.circle(canvas, (x, y), 3, (255, 0, 0), -1)
#             cv2.imshow("Routes", canvas)

# # ------------- STEP 1: DRAW ROUTES -------------
# print(" Step 1: Draw routes by holding left mouse and dragging along roads.")
# print("Keys: 'c' = clear all drawings, 's' = save & continue.")

# cv2.imshow("Routes", canvas)
# cv2.setMouseCallback("Routes", get_points)

# while True:
#     k = cv2.waitKey(1) & 0xFF
#     if k == ord('c'):
#         mask[:] = 0
#         redraw_canvas()
#         print(" Cleared all drawings.")
#     elif k == ord('s') or k == 13 or k == 27:
#         break

# cv2.destroyAllWindows()

# # Optional: save mask
# np.save(MASK_FILE, mask)
# print(f" Saved mask to '{MASK_FILE}'")

# # ------------- REDRAW FOR START/END -------------
# redraw_canvas()

# # ------------- STEP 2: PICK START & END -------------
# print(" Step 2: Click 2 points (Start & End) near route to find shortest path.")
# mode = "start_end"
# start_end_clicks = []

# cv2.namedWindow("Routes", cv2.WINDOW_NORMAL)
# cv2.resizeWindow("Routes", window_w, window_h)
# cv2.moveWindow("Routes", x_offset, y_offset)
# cv2.imshow("Routes", canvas)
# cv2.setMouseCallback("Routes", get_points)
# cv2.waitKey(0)
# cv2.destroyAllWindows()

# if len(start_end_clicks) != 2:
#     print(" Please click exactly 2 points!")
#     raise SystemExit()

# # ------------- SNAP TO NEAREST ON ROUTE -------------
# def find_nearest_on_route(pt):
#     route_points = np.argwhere(mask == 255)
#     if len(route_points) == 0:
#         raise Exception("No routes drawn!")
#     route_points = route_points[:, [1, 0]]  # (N,2) as (x,y)
#     diffs = route_points - np.array(pt)
#     dists = np.hypot(diffs[:, 0], diffs[:, 1])
#     idx = np.argmin(dists)
#     return tuple(route_points[idx])

# start_pt = find_nearest_on_route(start_end_clicks[0])
# end_pt = find_nearest_on_route(start_end_clicks[1])
# print(f"Snapped Start: {start_pt}, End: {end_pt}")

# # ------------- A* SHORTEST PATH -------------
# def a_star(start, goal):
#     def heuristic(a, b):
#         return math.hypot(a[0] - b[0], a[1] - b[1])

#     directions = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
#     costs = [math.sqrt(2)] * 3 + [1] + [math.sqrt(2)] * 3 + [1]  # wait, correct: diag sqrt2, straight 1
#     costs = [math.sqrt(2), 1, math.sqrt(2), 1, 1, math.sqrt(2), 1, math.sqrt(2)]

#     frontier = []
#     heapq.heappush(frontier, (0, start))
#     came_from = {start: None}
#     g_score = {start: 0}

#     while frontier:
#         _, current = heapq.heappop(frontier)
#         if current == goal:
#             break
#         for d, cost in zip(directions, costs):
#             nx, ny = current[0] + d[0], current[1] + d[1]
#             if 0 <= nx < orig_w and 0 <= ny < orig_h and mask[ny, nx] == 255:
#                 neighbor = (nx, ny)
#                 tentative_g = g_score[current] + cost
#                 if neighbor not in g_score or tentative_g < g_score[neighbor]:
#                     g_score[neighbor] = tentative_g
#                     f_score = tentative_g + heuristic(neighbor, goal)
#                     heapq.heappush(frontier, (f_score, neighbor))
#                     came_from[neighbor] = current

#     if goal not in came_from:
#         print("No path found!")
#         return None

#     path = []
#     current = goal
#     while current != start:
#         path.append(current)
#         current = came_from[current]
#     path.append(start)
#     path.reverse()
#     return path

# path = a_star(start_pt, end_pt)
# if path:
#     print("Shortest path found (pixel coordinates):", path)

#     img_path = img.copy()
#     pts = np.array(path, dtype=np.int32)
#     cv2.polylines(img_path, [pts], isClosed=False, color=(255, 0, 0), thickness=2)

#     cv2.imshow("Shortest Path", cv2.resize(img_path, (window_w, window_h)))
#     cv2.waitKey(0)
#     cv2.destroyAllWindows()


####for draw straight line
import cv2
import math
import numpy as np
import os
import ctypes
import heapq

# ------------- CONFIG -------------
IMAGE_PATH = r"C:\Users\BTIS\Desktop\image_scaling_map\map.png"
MASK_FILE = "mask_data.npy"  # optional save
SNAP_THRESH = 12  # for display snap, but not used in draw
DRAW_THICKNESS = 8  # line thickness on original

# ------------- LOAD & PREP -------------
img = cv2.imread(IMAGE_PATH)
print(img)
if img is None:
    raise Exception("Image not found!")

orig_h, orig_w = img.shape[:2]

# --- AUTO SCALE: image fits 90% of screen width/height ---
try:
    user32 = ctypes.windll.user32
    screen_w = user32.GetSystemMetrics(0)
    screen_h = user32.GetSystemMetrics(1)
except:
    screen_w, screen_h = 1920, 1080  # fallback

max_w = int(screen_w * 0.9)
max_h = int(screen_h * 0.9)
scale_factor = min(max_w / orig_w, max_h / orig_h)
DISPLAY_SCALE = scale_factor  # auto set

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

# ------------- STATE -------------
mask = np.zeros((orig_h, orig_w), dtype=np.uint8)
mode = "draw_routes"
drawing = False
start_pt = None
start_end_clicks = []

def to_view(pt):
    x, y = pt
    return (int(x * DISPLAY_SCALE), int(y * DISPLAY_SCALE))

def from_view(x, y):
    return (int(x / DISPLAY_SCALE), int(y / DISPLAY_SCALE))

# def redraw_canvas(temp_line=None):
#     global canvas
#     canvas = make_view()
#     res_mask = cv2.resize(mask, (window_w, window_h), interpolation=cv2.INTER_NEAREST)
#     canvas[res_mask > 0] = (0, 200, 0)
#     if temp_line:
#         p1, p2 = temp_line
#         cv2.line(canvas, p1, p2, (0, 200, 0), int(DRAW_THICKNESS * DISPLAY_SCALE))
#     cv2.imshow("Routes", canvas)

def redraw_canvas(temp_line=None):
    global canvas
    canvas = make_view()
    res_mask = cv2.resize(mask, (window_w, window_h), interpolation=cv2.INTER_NEAREST)
    canvas[res_mask > 0] = (0, 200, 0)
    if temp_line:
        p1, p2 = temp_line
        # ---- FIX: ensure thickness >= 1 ----
        thickness = max(1, int(DRAW_THICKNESS * DISPLAY_SCALE))
        cv2.line(canvas, p1, p2, (0, 200, 0), thickness)
    cv2.imshow("Routes", canvas)


def get_points(event, x, y, flags, param):
    global drawing, start_pt, mode
    real = from_view(x, y)
    if mode == "draw_routes":
        if event == cv2.EVENT_LBUTTONDOWN:
            drawing = True
            start_pt = real
            redraw_canvas()  # reset any temp
        elif event == cv2.EVENT_MOUSEMOVE:
            if drawing:
                p1 = to_view(start_pt)
                p2 = (x, y)  # view coords
                redraw_canvas(temp_line=(p1, p2))
        elif event == cv2.EVENT_LBUTTONUP:
            drawing = False
            end_pt = real
            cv2.line(mask, start_pt, end_pt, 255, DRAW_THICKNESS)
            redraw_canvas()  # final without temp
    elif mode == "start_end":
        if event == cv2.EVENT_LBUTTONDOWN:
            start_end_clicks.append(real)
            cv2.circle(canvas, (x, y), 3, (255, 0, 0), -1)
            cv2.imshow("Routes", canvas)

# ------------- STEP 1: DRAW ROUTES -------------
print(" Step 1: Draw straight routes by clicking left (start), dragging to position (preview), release (draw straight line).")
print("Keys: 'c' = clear all drawings, 's' = save & continue.")

cv2.imshow("Routes", canvas)
cv2.setMouseCallback("Routes", get_points)

while True:
    k = cv2.waitKey(1) & 0xFF
    if k == ord('c'):
        mask[:] = 0
        redraw_canvas()
        print(" Cleared all drawings.")
    elif k == ord('s') or k == 13 or k == 27:
        break

cv2.destroyAllWindows()

# Optional: save mask
np.save(MASK_FILE, mask)
print(f" Saved mask to '{MASK_FILE}'")

# --------- for SHOW BINARY MASK IMAGE ----------
print("Displaying binary mask (white = routes)...")
mask_preview = cv2.resize(mask, (window_w, window_h), interpolation=cv2.INTER_NEAREST)
cv2.imshow("Binary Mask", mask_preview)
cv2.waitKey(0)
cv2.destroyWindow("Binary Mask")
# ________________________________________________________________________

# ------------- REDRAW FOR START/END -------------
redraw_canvas()

# ------------- STEP 2: PICK START & END -------------
print(" Step 2: Click 2 points (Start & End) near route to find shortest path.")
mode = "start_end"
start_end_clicks = []

cv2.namedWindow("Routes", cv2.WINDOW_NORMAL)
cv2.resizeWindow("Routes", window_w, window_h)
cv2.moveWindow("Routes", x_offset, y_offset)
cv2.imshow("Routes", canvas)
cv2.setMouseCallback("Routes", get_points)
cv2.waitKey(0)
cv2.destroyAllWindows()

if len(start_end_clicks) != 2:
    print(" Please click exactly 2 points!")
    raise SystemExit()

# ------------- SNAP TO NEAREST ON ROUTE -------------
def find_nearest_on_route(pt):
    route_points = np.argwhere(mask == 255)
    if len(route_points) == 0:
        raise Exception("No routes drawn!")
    route_points = route_points[:, [1, 0]]  # (N,2) as (x,y)
    diffs = route_points - np.array(pt)
    dists = np.hypot(diffs[:, 0], diffs[:, 1])
    idx = np.argmin(dists)
    return tuple(route_points[idx])

start_pt = find_nearest_on_route(start_end_clicks[0])
end_pt = find_nearest_on_route(start_end_clicks[1])
print(f"Snapped Start: {start_pt}, End: {end_pt}")

# ------------- A* SHORTEST PATH -------------
def a_star(start, goal):
    def heuristic(a, b):
        return math.hypot(a[0] - b[0], a[1] - b[1])

    directions = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
    costs = [math.sqrt(2), 1, math.sqrt(2), 1, 1, math.sqrt(2), 1, math.sqrt(2)]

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

path = a_star(start_pt, end_pt)
if path:
    print("Shortest path found (pixel coordinates):", path)

    img_path = img.copy()
    pts = np.array(path, dtype=np.int32)
    cv2.polylines(img_path, [pts], isClosed=False, color=(255, 0, 0), thickness=2)

    cv2.imshow("Shortest Path", cv2.resize(img_path, (window_w, window_h)))
    cv2.waitKey(0)
    cv2.destroyAllWindows()