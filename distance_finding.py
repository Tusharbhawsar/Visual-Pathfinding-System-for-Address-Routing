# import cv2
# import math
# import itertools
# import networkx as nx  # for shortest path calculation

# IMAGE_PATH = r"C:\Users\BTIS\Desktop\image_scaling_map\dd.png"
# DISPLAY_SCALE = 0.25

# # read image
# img = cv2.imread(IMAGE_PATH)
# if img is None:
#     raise Exception("Image not found!")

# orig_h, orig_w = img.shape[:2]
# resized = cv2.resize(img, (int(orig_w*DISPLAY_SCALE), int(orig_h*DISPLAY_SCALE)), interpolation=cv2.INTER_AREA)

# points = []
# labels = []

# # mouse callback
# def get_points(event, x, y, flags, param):
#     if event == cv2.EVENT_LBUTTONDOWN:
#         label = chr(ord('a') + len(points))  # assign labels a, b, c...
#         real_x = int(x / DISPLAY_SCALE)
#         real_y = int(y / DISPLAY_SCALE)
#         print(real_x,real_y)
#         points.append((real_x, real_y))
#         labels.append(label)

#         cv2.circle(resized, (x, y), 5, (0, 0, 255), -1)
#         cv2.putText(resized, label, (x+5, y-5), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)
#         cv2.imshow("Map Points", resized)

# cv2.imshow("Map Points", resized)
# cv2.setMouseCallback("Map Points", get_points)

# print("🖱️ Click points on the map, press any key when done...")
# cv2.waitKey(0)
# cv2.destroyAllWindows()

# # --------- Create weighted graph ----------
# G = nx.Graph()
# for i, label in enumerate(labels):
#     G.add_node(label, pos=points[i])
#     print(label)

# # add edges (all pairs with Euclidean distance)
# for (i, li), (j, lj) in itertools.combinations(enumerate(labels), 2):
#     xi, yi = points[i]
#     xj, yj = points[j]
#     dist = math.dist((xi, yi), (xj, yj))
#     G.add_edge(li, lj, weight=dist)

# # --------- Shortest path example a->e ----------
# start, end = 'g', 'o'
# if start in labels and end in labels:
#     path = nx.dijkstra_path(G, start, end)
#     print("Shortest path:", path)

#     # Draw path on original image
#     img_path = img.copy()
#     for i in range(len(path)-1):
#         pt1 = G.nodes[path[i]]['pos']
#         pt2 = G.nodes[path[i+1]]['pos']
#         cv2.line(img_path, pt1, pt2, (255,0,0), 3)
#     cv2.imshow("Shortest Path", cv2.resize(img_path, (int(orig_w*DISPLAY_SCALE), int(orig_h*DISPLAY_SCALE))))
#     cv2.waitKey(0)
#     cv2.destroyAllWindows()
# else:
#     print("Start or end point not found in labels!")

############________________________
# shortest path but not working on dynamically
# import cv2
# import math
# import itertools
# import networkx as nx  # for shortest path calculation

# IMAGE_PATH = r"C:\Users\BTIS\Desktop\image_scaling_map\dd.png"
# DISPLAY_SCALE = 0.25

# # read image
# img = cv2.imread(IMAGE_PATH)
# if img is None:
#     raise Exception("Image not found!")

# orig_h, orig_w = img.shape[:2]
# resized = cv2.resize(img, (int(orig_w * DISPLAY_SCALE), int(orig_h * DISPLAY_SCALE)), interpolation=cv2.INTER_AREA)

# points = []
# labels = []

# # mouse callback to capture points
# def get_points(event, x, y, flags, param):
#     if event == cv2.EVENT_LBUTTONDOWN:
#         label = chr(ord('a') + len(points))  # assign labels a, b, c...
#         real_x = int(x / DISPLAY_SCALE)
#         real_y = int(y / DISPLAY_SCALE)
#         points.append((real_x, real_y))
#         labels.append(label)

#         cv2.circle(resized, (x, y), 5, (0, 0, 255), -1)
#         cv2.putText(resized, label, (x + 5, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
#         cv2.imshow("Map Points", resized)

# cv2.imshow("Map Points", resized)
# cv2.setMouseCallback("Map Points", get_points)

# print("🖱️ Click points on the map, press any key when done...")
# cv2.waitKey(0)
# cv2.destroyAllWindows()

# # --------- Create weighted graph ----------
# G = nx.Graph()
# for i, label in enumerate(labels):
#     G.add_node(label, pos=points[i])

# # Add edges (all pairs with Euclidean distance)
# for (i, li), (j, lj) in itertools.combinations(enumerate(labels), 2):
#     xi, yi = points[i]
#     xj, yj = points[j]
#     dist = math.dist((xi, yi), (xj, yj))
#     G.add_edge(li, lj, weight=dist)

# # --------- Shortest path from a to k (or any other path through multiple points) ----------
# # Example: Finding shortest path from a to k
# start, end = 'a', 'k'  # Adjust the start and end based on your need
# if start in labels and end in labels:
#     # Create a list of points (labels) to go through, in sequence
#     path_labels = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k']  # Customize this path list
    
#     # Create a path by calculating the shortest path between consecutive points
#     full_path = []
#     img_path = img.copy()

#     for i in range(len(path_labels) - 1):
#         start = path_labels[i]
#         end = path_labels[i + 1]

#         # Calculate the shortest path between consecutive points
#         if start in labels and end in labels:
#             segment_path = nx.dijkstra_path(G, start, end)
#             print(f"Shortest path from {start} to {end}: {segment_path}")

#             # Add the segment path to the full path
#             full_path.extend(segment_path[:-1])  # Avoid duplicate points
#             full_path.append(segment_path[-1])

#             # Draw the segment on the image
#             for j in range(len(segment_path) - 1):
#                 pt1 = G.nodes[segment_path[j]]['pos']
#                 pt2 = G.nodes[segment_path[j + 1]]['pos']
#                 cv2.line(img_path, pt1, pt2, (255, 0, 0), 3)  # Draw line between consecutive points

#     # Draw the full path from start to end
#     cv2.imshow("Shortest Path from a to k", cv2.resize(img_path, (int(orig_w * DISPLAY_SCALE), int(orig_h * DISPLAY_SCALE))))
#     cv2.waitKey(0)
#     cv2.destroyAllWindows()

# else:
#     print("Start or end point not found in labels!")


##print the coordinates values
# import cv2
# import math
# import itertools
# import networkx as nx  # for shortest path calculation

# IMAGE_PATH = r"C:\Users\BTIS\Desktop\image_scaling_map\dd.png"
# DISPLAY_SCALE = 0.25

# # read image
# img = cv2.imread(IMAGE_PATH)
# if img is None:
#     raise Exception("Image not found!")

# orig_h, orig_w = img.shape[:2]
# resized = cv2.resize(img, (int(orig_w*DISPLAY_SCALE), int(orig_h*DISPLAY_SCALE)), interpolation=cv2.INTER_AREA)

# points = []
# labels = []

# # mouse callback
# def get_points(event, x, y, flags, param):
#     if event == cv2.EVENT_LBUTTONDOWN:
#         label = chr(ord('a') + len(points))  # assign labels a, b, c...
#         real_x = int(x / DISPLAY_SCALE)
#         real_y = int(y / DISPLAY_SCALE)
#         points.append((real_x, real_y))
#         labels.append(label)

#         # get pixel BGR values
#         b, g, r = img[real_y, real_x]
#         print(f"Clicked at (x={real_x}, y={real_y}) -> Pixel Value: B={b}, G={g}, R={r}")

#         cv2.circle(resized, (x, y), 5, (0, 0, 255), -1)
#         cv2.putText(resized, label, (x+5, y-5), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)
#         cv2.imshow("Map Points", resized)

# cv2.imshow("Map Points", resized)
# cv2.setMouseCallback("Map Points", get_points)

# print("🖱️ Click points on the map, press any key when done...")
# cv2.waitKey(0)
# cv2.destroyAllWindows()

# # --------- Create weighted graph ----------
# G = nx.Graph()
# for i, label in enumerate(labels):
#     G.add_node(label, pos=points[i])
#     # print(label)

# # add edges (all pairs with Euclidean distance)
# for (i, li), (j, lj) in itertools.combinations(enumerate(labels), 2):
#     xi, yi = points[i]
#     xj, yj = points[j]
#     dist = math.dist((xi, yi), (xj, yj))
#     G.add_edge(li, lj, weight=dist)

# # --------- Shortest path example a->e ----------
# start, end = 'a', 'j'
# if start in labels and end in labels:
#     path = nx.dijkstra_path(G, start, end)
#     print("Shortest path:", path)

#     # Draw path on original image
#     img_path = img.copy()
#     for i in range(len(path)-1):
#         pt1 = G.nodes[path[i]]['pos']
#         pt2 = G.nodes[path[i+1]]['pos']
#         cv2.line(img_path, pt1, pt2, (255,0,0), 3)
#     cv2.imshow("Shortest Path", cv2.resize(img_path, (int(orig_w*DISPLAY_SCALE), int(orig_h*DISPLAY_SCALE))))
#     cv2.waitKey(0)
#     cv2.destroyAllWindows()
# else:
#     print("Start or end point not found in labels!")





# import cv2
# import math
# import itertools
# import networkx as nx
# import numpy as np

# IMAGE_PATH = r"C:\Users\BTIS\Desktop\image_scaling_map\dd.png"
# DISPLAY_SCALE = 0.25

# # read image
# img = cv2.imread(IMAGE_PATH)
# if img is None:
#     raise Exception("Image not found!")

# orig_h, orig_w = img.shape[:2]
# resized = cv2.resize(img, (int(orig_w * DISPLAY_SCALE), int(orig_h * DISPLAY_SCALE)), interpolation=cv2.INTER_AREA)

# points = []
# labels = []

# # mouse callback to collect points
# def get_points(event, x, y, flags, param):
#     if event == cv2.EVENT_LBUTTONDOWN:
#         label = chr(ord('a') + len(points))
#         real_x = int(x / DISPLAY_SCALE)
#         real_y = int(y / DISPLAY_SCALE)
#         points.append((real_x, real_y))
#         labels.append(label)

#         b, g, r = img[real_y, real_x]
#         print(f"Clicked ({label}) at (x={real_x}, y={real_y}) -> B={b}, G={g}, R={r}")

#         # mark on resized preview
#         cv2.circle(resized, (x, y), 5, (0, 0, 255), -1)
#         cv2.putText(resized, label, (x + 5, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
#         cv2.imshow("Map Points", resized)

# cv2.imshow("Map Points", resized)
# cv2.setMouseCallback("Map Points", get_points)

# print("🖱️ Click all nodes (like a,b,c,...,l), then press any key when done...")
# cv2.waitKey(0)
# cv2.destroyAllWindows()

# # -------- Create graph ----------
# G = nx.Graph()
# for i, label in enumerate(labels):
#     G.add_node(label, pos=points[i])

# # connect only NEARBY nodes (not all)
# # this prevents long unrealistic diagonals
# MAX_EDGE_DIST = 300  # tweak this based on map scale

# for (i, li), (j, lj) in itertools.combinations(enumerate(labels), 2):
#     xi, yi = points[i]
#     xj, yj = points[j]
#     dist = math.dist((xi, yi), (xj, yj))
#     if dist < MAX_EDGE_DIST:
#         G.add_edge(li, lj, weight=dist)

# # -------- Shortest path between two labels ----------
# start, end = 'a', 'l'  # customize as needed

# if start in labels and end in labels:
#     path = nx.dijkstra_path(G, start, end)
#     print("Shortest path found:", path)

#     # Draw path on image
#     img_path = img.copy()
#     for i in range(len(path) - 1):
#         pt1 = G.nodes[path[i]]['pos']
#         pt2 = G.nodes[path[i + 1]]['pos']
#         cv2.line(img_path, pt1, pt2, (255, 0, 0), 3)

#     # highlight points
#     for lbl in path:
#         x, y = G.nodes[lbl]['pos']
#         cv2.circle(img_path, (x, y), 8, (0, 0, 255), -1)
#         cv2.putText(img_path, lbl, (x + 10, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

#     display_img = cv2.resize(img_path, (int(orig_w * DISPLAY_SCALE), int(orig_h * DISPLAY_SCALE)))
#     cv2.imshow("Shortest Path", display_img)
#     cv2.waitKey(0)
#     cv2.destroyAllWindows()
# else:
#     print("❌ Start or end label not found!")



#####point draw double image
# import cv2
# import math
# import itertools
# import networkx as nx
# import numpy as np
# import os

# IMAGE_PATH = r"C:\Users\BTIS\Desktop\image_scaling_map\dd.png"
# DISPLAY_SCALE = 0.25
# POINTS_FILE = "points_data.npy"

# img = cv2.imread(IMAGE_PATH)
# if img is None:
#     raise Exception("Image not found!")

# orig_h, orig_w = img.shape[:2]
# resized = cv2.resize(img, (int(orig_w * DISPLAY_SCALE), int(orig_h * DISPLAY_SCALE)), interpolation=cv2.INTER_AREA)

# points = []
# labels = []

# # ---------- Function to Select Points ----------
# def get_points(event, x, y, flags, param):
#     if event == cv2.EVENT_LBUTTONDOWN:
#         real_x = int(x / DISPLAY_SCALE)
#         real_y = int(y / DISPLAY_SCALE)
#         points.append((real_x, real_y))
#         label = chr(ord('a') + len(points) - 1)
#         labels.append(label)

#         cv2.circle(resized, (x, y), 5, (0, 0, 255), -1)
#         cv2.putText(resized, label, (x + 5, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
#         cv2.imshow("Map Points", resized)


# # ---------- Mode Selection ----------
# if not os.path.exists(POINTS_FILE):
#     print("🖱️ First run: Click all map points (a, b, c...) then press any key.")
#     cv2.imshow("Map Points", resized)
#     cv2.setMouseCallback("Map Points", get_points)
#     cv2.waitKey(0)
#     cv2.destroyAllWindows()

#     np.save(POINTS_FILE, np.array(points, dtype=object))
#     print(f"✅ Saved {len(points)} points in '{POINTS_FILE}'")

# else:
#     # Load previous points
#     saved_points = np.load(POINTS_FILE, allow_pickle=True).tolist()
#     print(f"📂 Loaded {len(saved_points)} points from '{POINTS_FILE}'")

#     # Build graph
#     G = nx.Graph()
#     labels = [chr(ord('a') + i) for i in range(len(saved_points))]
#     for i, label in enumerate(labels):
#         G.add_node(label, pos=saved_points[i])

#     for (i, li), (j, lj) in itertools.combinations(enumerate(labels), 2):
#         xi, yi = saved_points[i]
#         xj, yj = saved_points[j]
#         dist = math.dist((xi, yi), (xj, yj))
#         G.add_edge(li, lj, weight=dist)

#     # Draw existing points
#     for i, (x, y) in enumerate(saved_points):
#         rx, ry = int(x * DISPLAY_SCALE), int(y * DISPLAY_SCALE)
#         cv2.circle(resized, (rx, ry), 4, (0, 255, 0), -1)
#         cv2.putText(resized, labels[i], (rx + 5, ry - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

#     # Second run: Select only start and end points
#     print("🖱️ Now click 2 points (Start & End) to find shortest path.")
#     cv2.imshow("Map Points", resized)
#     cv2.setMouseCallback("Map Points", get_points)
#     cv2.waitKey(0)
#     cv2.destroyAllWindows()

#     if len(points) != 2:
#         print("⚠️ Please click exactly 2 points!")
#     else:
#         # Find nearest nodes in saved graph
#         def nearest_label(pt):
#             x, y = pt
#             return min(labels, key=lambda l: math.dist((x, y), G.nodes[l]['pos']))

#         start_label = nearest_label(points[0])
#         end_label = nearest_label(points[1])
#         print(f"Start: {start_label}, End: {end_label}")

#         path = nx.dijkstra_path(G, start_label, end_label)
#         print("📍 Shortest path:", path)

#         img_path = img.copy()
#         for i in range(len(path) - 1):
#             pt1 = G.nodes[path[i]]['pos']
#             pt2 = G.nodes[path[i + 1]]['pos']
#             cv2.line(img_path, pt1, pt2, (255, 0, 0), 3)

#         cv2.imshow("Shortest Path", cv2.resize(img_path, (int(orig_w * DISPLAY_SCALE), int(orig_h * DISPLAY_SCALE))))
#         cv2.waitKey(0)
#         cv2.destroyAllWindows()









# import cv2
# import math
# import itertools
# import networkx as nx
# import numpy as np
# import os

# IMAGE_PATH = r"C:\Users\BTIS\Desktop\image_scaling_map\dd.png"
# DISPLAY_SCALE = 0.25
# POINTS_FILE = "points_data.npy"

# img = cv2.imread(IMAGE_PATH)
# if img is None:
#     raise Exception("Image not found!")

# orig_h, orig_w = img.shape[:2]
# resized = cv2.resize(img, (int(orig_w * DISPLAY_SCALE), int(orig_h * DISPLAY_SCALE)), interpolation=cv2.INTER_AREA)

# points = []
# labels = []
# mode = "map_points"  # two modes: "map_points" and "start_end"


# def get_points(event, x, y, flags, param):
#     global mode
#     if event == cv2.EVENT_LBUTTONDOWN:
#         real_x = int(x / DISPLAY_SCALE)
#         real_y = int(y / DISPLAY_SCALE)

#         if mode == "map_points":
#             points.append((real_x, real_y))
#             label = chr(ord('a') + len(points) - 1)
#             labels.append(label)
#             cv2.circle(resized, (x, y), 5, (0, 0, 255), -1)
#             cv2.putText(resized, label, (x + 5, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
#             cv2.imshow("Map Points", resized)

#         elif mode == "start_end":
#             points.append((real_x, real_y))
#             cv2.circle(resized, (x, y), 6, (255, 0, 0), -1)
#             cv2.imshow("Map Points", resized)


# def build_graph(saved_points):
#     G = nx.Graph()
#     labels = [chr(ord('a') + i) for i in range(len(saved_points))]
#     for i, label in enumerate(labels):
#         G.add_node(label, pos=saved_points[i])
#     for (i, li), (j, lj) in itertools.combinations(enumerate(labels), 2):
#         xi, yi = saved_points[i]
#         xj, yj = saved_points[j]
#         dist = math.dist((xi, yi), (xj, yj))
#         G.add_edge(li, lj, weight=dist)
#     return G, labels


# # ---------- MAIN FLOW ----------
# print("🖱️ Step 1: Click map points (a, b, c...) then press any key when done.")
# cv2.imshow("Map Points", resized)
# cv2.setMouseCallback("Map Points", get_points)
# cv2.waitKey(0)
# cv2.destroyAllWindows()

# np.save(POINTS_FILE, np.array(points, dtype=object))
# print(f"✅ Saved {len(points)} points in '{POINTS_FILE}'")

# saved_points = points.copy()
# G, labels = build_graph(saved_points)

# # Draw all saved points again for next step
# resized = cv2.resize(img, (int(orig_w * DISPLAY_SCALE), int(orig_h * DISPLAY_SCALE)), interpolation=cv2.INTER_AREA)
# for i, (x, y) in enumerate(saved_points):
#     rx, ry = int(x * DISPLAY_SCALE), int(y * DISPLAY_SCALE)
#     cv2.circle(resized, (rx, ry), 4, (0, 255, 0), -1)
#     cv2.putText(resized, labels[i], (rx + 5, ry - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

# # Step 2: Start & End points
# print("🖱️ Step 2: Now click 2 points (Start & End) to find shortest path.")
# points = []  # reset
# mode = "start_end"
# cv2.imshow("Map Points", resized)
# cv2.setMouseCallback("Map Points", get_points)
# cv2.waitKey(0)
# cv2.destroyAllWindows()

# if len(points) != 2:
#     print("⚠️ Please click exactly 2 points!")
# else:
#     def nearest_label(pt):
#         x, y = pt
#         return min(labels, key=lambda l: math.dist((x, y), G.nodes[l]['pos']))

#     start_label = nearest_label(points[0])
#     end_label = nearest_label(points[1])
#     print(f"Start: {start_label}, End: {end_label}")

#     path = nx.dijkstra_path(G, start_label, end_label)
#     print("📍 Shortest path:", path)

#     img_path = img.copy()
#     for i in range(len(path) - 1):
#         pt1 = G.nodes[path[i]]['pos']
#         pt2 = G.nodes[path[i + 1]]['pos']
#         cv2.line(img_path, pt1, pt2, (255, 0, 0), 3)

#     cv2.imshow("Shortest Path", cv2.resize(img_path, (int(orig_w * DISPLAY_SCALE), int(orig_h * DISPLAY_SCALE))))
#     cv2.waitKey(0)
#     cv2.destroyAllWindows()


##working
import cv2
import math
import itertools
import networkx as nx
import numpy as np
import os

# ------------- CONFIG -------------
IMAGE_PATH = r"C:\Users\BTIS\Desktop\image_scaling_map\dd.png"
DISPLAY_SCALE = 0.25           # only for viewing
POINTS_FILE = "points_data.npz" # save points + edges
SNAP_THRESH = 12               # in original image pixels; clicks within this snap to existing node

# ------------- LOAD & PREP -------------
img = cv2.imread(IMAGE_PATH)
if img is None:
    raise Exception("Image not found!")

orig_h, orig_w = img.shape[:2]
def make_view():
    return cv2.resize(img, (int(orig_w * DISPLAY_SCALE), int(orig_h * DISPLAY_SCALE)), interpolation=cv2.INTER_AREA)

canvas = make_view()

# ------------- STATE -------------
points = []          # list[(x,y)] in original image coords
labels = []          # list[str] labels 'a','b',...
edges = []           # list[(i,j)] indices into points
current_segment = [] # list of indices for the active polyline segment
mode = "draw_routes" # "draw_routes" or "start_end"

def to_view(pt):
    x, y = pt
    return (int(x * DISPLAY_SCALE), int(y * DISPLAY_SCALE))

def from_view(x, y):
    return (int(x / DISPLAY_SCALE), int(y / DISPLAY_SCALE))

def nearest_point_idx(xy, thresh=SNAP_THRESH):
    if not points:
        return None
    x, y = xy
    dists = [math.hypot(px - x, py - y) for (px, py) in points]
    j = int(np.argmin(dists))
    return j if dists[j] <= thresh else None

def add_point_or_snap(real_xy):
    # snap to existing node if within threshold else create new
    j = nearest_point_idx(real_xy, SNAP_THRESH)
    if j is not None:
        return j
    points.append(real_xy)
    label = chr(ord('a') + len(points) - 1)
    labels.append(label)
    return len(points) - 1

def draw_point_and_edge(prev_idx, curr_idx):
    # draw point
    cx, cy = to_view(points[curr_idx])
    cv2.circle(canvas, (cx, cy), 4, (0, 255, 0), -1)
    cv2.putText(canvas, labels[curr_idx], (cx + 5, cy - 5),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    # draw edge if there is a previous
    if prev_idx is not None:
        p1 = to_view(points[prev_idx])
        p2 = (cx, cy)
        cv2.line(canvas, p1, p2, (0, 200, 0), 2)

def get_points(event, x, y, flags, param):
    global mode, current_segment
    if event == cv2.EVENT_LBUTTONDOWN:
        real = from_view(x, y)
        if mode == "draw_routes":
            idx = add_point_or_snap(real)
            prev_idx = current_segment[-1] if len(current_segment) > 0 else None
            # create edge with previous only if there is a previous
            if prev_idx is not None and prev_idx != idx:
                edges.append((prev_idx, idx))
            # push into active segment if it's a new continuation
            if len(current_segment) == 0 or current_segment[-1] != idx:
                current_segment.append(idx)
            draw_point_and_edge(prev_idx, idx)
            cv2.imshow("Routes", canvas)

        elif mode == "start_end":
            # collect raw clicks for start/end selection
            start_end_clicks.append(real)
            # draw blue marker
            cv2.circle(canvas, (x, y), 6, (255, 0, 0), -1)
            cv2.imshow("Routes", canvas)

# ------------- STEP 1: DRAW ROUTES -------------
print(" Step 1: Draw routes by clicking along roads.")
print("Keys: 'n' = new segment/road, 'u' = undo last point, 's' = save & continue.")

cv2.namedWindow("Routes")
cv2.imshow("Routes", canvas)
cv2.setMouseCallback("Routes", get_points)

while True:
    k = cv2.waitKey(1) & 0xFF
    if k == ord('n'):
        # finish current segment
        if current_segment:
            current_segment = []
        print(" New segment started.")
    elif k == ord('u'):
        # undo last point in active segment and its connecting edge
        if current_segment:
            last = current_segment.pop()
            # remove edge to last if any
            if current_segment:
                prev = current_segment[-1]
                if edges and edges[-1] == (prev, last):
                    edges.pop()
            # re-render canvas from scratch
            canvas = make_view()
            for i, (x, y) in enumerate(points):
                # draw points for all existing points
                rx, ry = to_view((x, y))
                cv2.circle(canvas, (rx, ry), 4, (0, 255, 0), -1)
                cv2.putText(canvas, labels[i], (rx + 5, ry - 5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            for (i, j) in edges:
                cv2.line(canvas, to_view(points[i]), to_view(points[j]), (0, 200, 0), 2)
            cv2.imshow("Routes", canvas)
            print("↩ Undo last in current segment.")
    elif k == ord('s') or k == 13 or k == 27:  # 's' or Enter or Esc
        # finalize last segment
        current_segment = []
        break

cv2.destroyAllWindows()

# ------------- SAVE ROUTE DATA -------------
np.savez(POINTS_FILE, points=np.array(points, dtype=object), edges=np.array(edges, dtype=object))
print(f" Saved {len(points)} nodes and {len(edges)} edges to '{POINTS_FILE}'")

# ------------- BUILD GRAPH FROM SEGMENTS -------------
def build_graph_from_edges(saved_points, saved_edges):
    G = nx.Graph()
    labels = [chr(ord('a') + i) for i in range(len(saved_points))]
    for i, label in enumerate(labels):
        G.add_node(label, pos=tuple(map(int, saved_points[i])))
    # edges only where user drew segments
    for (i, j) in saved_edges:
        xi, yi = saved_points[i]
        xj, yj = saved_points[j]
        dist = math.dist((xi, yi), (xj, yj))
        G.add_edge(labels[i], labels[j], weight=dist)
    return G, labels

saved_points = points.copy()
saved_edges = edges.copy()
G, labels = build_graph_from_edges(saved_points, saved_edges)

# ------------- REDRAW POINTS FOR START/END -------------
canvas = make_view()
for i, (x, y) in enumerate(saved_points):
    rx, ry = to_view((x, y))
    cv2.circle(canvas, (rx, ry), 4, (0, 255, 0), -1)
    cv2.putText(canvas, labels[i], (rx + 5, ry - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
for (i, j) in saved_edges:
    cv2.line(canvas, to_view(saved_points[i]), to_view(saved_points[j]), (0, 200, 0), 2)

# ------------- STEP 2: PICK START & END -------------
print(" Step 2: Click 2 points (Start & End) near route to find shortest path.")
mode = "start_end"
start_end_clicks = []

cv2.namedWindow("Routes")
cv2.imshow("Routes", canvas)
cv2.setMouseCallback("Routes", get_points)
cv2.waitKey(0)
cv2.destroyAllWindows()

if len(start_end_clicks) != 2:
    print(" Please click exactly 2 points!")
    raise SystemExit()

def nearest_label(pt):
    x, y = pt
    return min(labels, key=lambda l: math.dist((x, y), G.nodes[l]['pos']))

start_label = nearest_label(start_end_clicks[0])
end_label = nearest_label(start_end_clicks[1])
print(f"Start: {start_label}, End: {end_label}")

# ------------- RUN SHORTEST PATH ON YOUR ROUTE -------------
path = nx.dijkstra_path(G, start_label, end_label, weight='weight')
print(" Shortest path:", path)

# ------------- DRAW RESULT -------------
img_path = img.copy()
for i in range(len(path) - 1):
    pt1 = G.nodes[path[i]]['pos']
    pt2 = G.nodes[path[i + 1]]['pos']
    cv2.line(img_path, pt1, pt2, (255, 0, 0), 3)

cv2.imshow("Shortest Path", cv2.resize(img_path, (int(orig_w * DISPLAY_SCALE), int(orig_h * DISPLAY_SCALE))))
cv2.waitKey(0)
cv2.destroyAllWindows()
