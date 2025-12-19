# ##best  one
# import cv2
# import math
# import itertools
# import networkx as nx
# import numpy as np
# import os

# # ------------- CONFIG -------------
# IMAGE_PATH = r"C:\Users\BTIS\Desktop\image_scaling_map\map3.png"
# DISPLAY_SCALE = 0.25           # only for viewing
# POINTS_FILE = "points_data.npz" # save points + edges
# SNAP_THRESH = 12               # in original image pixels; clicks within this snap to existing node

# # ------------- LOAD & PREP -------------
# img = cv2.imread(IMAGE_PATH)
# if img is None:
#     raise Exception("Image not found!")

# orig_h, orig_w = img.shape[:2]
# def make_view():
#     return cv2.resize(img, (int(orig_w * DISPLAY_SCALE), int(orig_h * DISPLAY_SCALE)), interpolation=cv2.INTER_AREA)

# canvas = make_view()

# # ------------- STATE -------------
# points = []          # list[(x,y)] in original image coords
# labels = []          # list[str] labels '(0)','(1)',...
# edges = []           # list[(i,j)] indices into points
# current_segment = [] # list of indices for the active polyline segment
# mode = "draw_routes" # "draw_routes" or "start_end"

# def to_view(pt):
#     x, y = pt
#     return (int(x * DISPLAY_SCALE), int(y * DISPLAY_SCALE))

# def from_view(x, y):
#     return (int(x / DISPLAY_SCALE), int(y / DISPLAY_SCALE))

# def nearest_point_idx(xy, thresh=SNAP_THRESH):
#     if not points:
#         return None
#     x, y = xy
#     dists = [math.hypot(px - x, py - y) for (px, py) in points]
#     j = int(np.argmin(dists))
#     return j if dists[j] <= thresh else None

# def add_point_or_snap(real_xy):
#     # snap to existing node if within threshold else create new
#     j = nearest_point_idx(real_xy, SNAP_THRESH)
#     if j is not None:
#         return j
#     points.append(real_xy)
#     label = f"({len(points) - 1})"
#     labels.append(label)
#     return len(points) - 1

# def draw_point_and_edge(prev_idx, curr_idx):
#     # draw point
#     cx, cy = to_view(points[curr_idx])
#     cv2.circle(canvas, (cx, cy), 4, (0, 255, 0), -1)
#     cv2.putText(canvas, labels[curr_idx], (cx + 5, cy - 5),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
#     # draw edge if there is a previous
#     if prev_idx is not None:
#         p1 = to_view(points[prev_idx])
#         p2 = (cx, cy)
#         cv2.line(canvas, p1, p2, (0, 200, 0), 2)

# def get_points(event, x, y, flags, param):
#     global mode, current_segment
#     if event == cv2.EVENT_LBUTTONDOWN:
#         real = from_view(x, y)
#         if mode == "draw_routes":
#             idx = add_point_or_snap(real)
#             prev_idx = current_segment[-1] if len(current_segment) > 0 else None
#             # create edge with previous only if there is a previous
#             if prev_idx is not None and prev_idx != idx:
#                 edges.append((prev_idx, idx))
#             # push into active segment if it's a new continuation
#             if len(current_segment) == 0 or current_segment[-1] != idx:
#                 current_segment.append(idx)
#             draw_point_and_edge(prev_idx, idx)
#             cv2.imshow("Routes", canvas)

#         elif mode == "start_end":
#             # collect raw clicks for start/end selection
#             start_end_clicks.append(real)
#             # draw blue marker
#             cv2.circle(canvas, (x, y), 6, (255, 0, 0), -1)
#             cv2.imshow("Routes", canvas)

# # ------------- STEP 1: DRAW ROUTES -------------
# print("🖱️ Step 1: Draw routes by clicking along roads.")
# print("Keys: 'n' = new segment/road, 'u' = undo last point, 's' = save & continue.")

# cv2.namedWindow("Routes")
# cv2.imshow("Routes", canvas)
# cv2.setMouseCallback("Routes", get_points)

# while True:
#     k = cv2.waitKey(1) & 0xFF
#     if k == ord('n'):
#         # finish current segment
#         if current_segment:
#             current_segment = []
#         print("➕ New segment started.")
#     elif k == ord('u'):
#         # undo last point in active segment and its connecting edge
#         if current_segment:
#             last = current_segment.pop()
#             # remove edge to last if any
#             if current_segment:
#                 prev = current_segment[-1]
#                 if edges and edges[-1] == (prev, last):
#                     edges.pop()
#             # re-render canvas from scratch
#             canvas = make_view()
#             for i, (x, y) in enumerate(points):
#                 # draw points for all existing points
#                 rx, ry = to_view((x, y))
#                 cv2.circle(canvas, (rx, ry), 4, (0, 255, 0), -1)
#                 cv2.putText(canvas, labels[i], (rx + 5, ry - 5),
#                             cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
#             for (i, j) in edges:
#                 cv2.line(canvas, to_view(points[i]), to_view(points[j]), (0, 200, 0), 2)
#             cv2.imshow("Routes", canvas)
#             print("↩️ Undo last in current segment.")
#     elif k == ord('s') or k == 13 or k == 27:  # 's' or Enter or Esc
#         # finalize last segment
#         current_segment = []
#         break

# cv2.destroyAllWindows()

# # ------------- SAVE ROUTE DATA -------------
# np.savez(POINTS_FILE, points=np.array(points, dtype=object), edges=np.array(edges, dtype=object))
# print(f"✅ Saved {len(points)} nodes and {len(edges)} edges to '{POINTS_FILE}'")

# # ------------- BUILD GRAPH FROM SEGMENTS -------------
# def build_graph_from_edges(saved_points, saved_edges):
#     G = nx.Graph()
#     labels = [f"({i})" for i in range(len(saved_points))]
#     for i, label in enumerate(labels):
#         G.add_node(label, pos=tuple(map(int, saved_points[i])))
#     # edges only where user drew segments
#     for (i, j) in saved_edges:
#         xi, yi = saved_points[i]
#         xj, yj = saved_points[j]
#         dist = math.dist((xi, yi), (xj, yj))
#         G.add_edge(labels[i], labels[j], weight=dist)
#     return G, labels

# saved_points = points.copy()
# saved_edges = edges.copy()
# G, labels = build_graph_from_edges(saved_points, saved_edges)

# # ------------- REDRAW POINTS FOR START/END -------------
# canvas = make_view()
# for i, (x, y) in enumerate(saved_points):
#     rx, ry = to_view((x, y))
#     cv2.circle(canvas, (rx, ry), 4, (0, 255, 0), -1)
#     cv2.putText(canvas, labels[i], (rx + 5, ry - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
# for (i, j) in saved_edges:
#     cv2.line(canvas, to_view(saved_points[i]), to_view(saved_points[j]), (0, 200, 0), 2)

# # ------------- STEP 2: PICK START & END -------------
# print("🖱️ Step 2: Click 2 points (Start & End) near route to find shortest path.")
# mode = "start_end"
# start_end_clicks = []

# cv2.namedWindow("Routes")
# cv2.imshow("Routes", canvas)
# cv2.setMouseCallback("Routes", get_points)
# cv2.waitKey(0)
# cv2.destroyAllWindows()

# if len(start_end_clicks) != 2:
#     print("⚠️ Please click exactly 2 points!")
#     raise SystemExit()

# def nearest_label(pt):
#     x, y = pt
#     return min(labels, key=lambda l: math.dist((x, y), G.nodes[l]['pos']))

# start_label = nearest_label(start_end_clicks[0])
# end_label = nearest_label(start_end_clicks[1])
# print(f"Start: {start_label}, End: {end_label}")

# # ------------- RUN SHORTEST PATH ON YOUR ROUTE -------------
# path = nx.shortest_path(G, start_label, end_label, weight=None)  # unweighted for fewest edges
# print("Shortest path (fewest edges):", path)

# # ------------- DRAW RESULT -------------
# img_path = img.copy()
# for i in range(len(path) - 1):
#     pt1 = G.nodes[path[i]]['pos']
#     pt2 = G.nodes[path[i + 1]]['pos']
#     cv2.line(img_path, pt1, pt2, (255, 0, 0), 3)

# cv2.imshow("Shortest Path", cv2.resize(img_path, (int(orig_w * DISPLAY_SCALE), int(orig_h * DISPLAY_SCALE))))
# cv2.waitKey(0)
# cv2.destroyAllWindows()


#best version with back button
# import cv2
# import math
# import itertools
# import networkx as nx
# import numpy as np
# import os

# # ------------- CONFIG -------------
# IMAGE_PATH = r"C:\Users\BTIS\Desktop\image_scaling_map\map3.png"
# DISPLAY_SCALE = 0.25
# POINTS_FILE = "points_data.npz"
# SNAP_THRESH = 12

# # ------------- LOAD & PREP -------------
# img = cv2.imread(IMAGE_PATH)
# if img is None:
#     raise Exception("Image not found!")

# orig_h, orig_w = img.shape[:2]
# def make_view():
#     return cv2.resize(img, (int(orig_w * DISPLAY_SCALE), int(orig_h * DISPLAY_SCALE)), interpolation=cv2.INTER_AREA)

# canvas = make_view()

# # ------------- STATE -------------
# points = []
# labels = []
# edges = []
# current_segment = []
# mode = "draw_routes"

# def to_view(pt):
#     x, y = pt
#     return (int(x * DISPLAY_SCALE), int(y * DISPLAY_SCALE))

# def from_view(x, y):
#     return (int(x / DISPLAY_SCALE), int(y / DISPLAY_SCALE))

# def nearest_point_idx(xy, thresh=SNAP_THRESH):
#     if not points:
#         return None
#     x, y = xy
#     dists = [math.hypot(px - x, py - y) for (px, py) in points]
#     j = int(np.argmin(dists))
#     return j if dists[j] <= thresh else None

# def add_point_or_snap(real_xy):
#     j = nearest_point_idx(real_xy, SNAP_THRESH)
#     if j is not None:
#         return j
#     points.append(real_xy)
#     label = f"({len(points) - 1})"
#     labels.append(label)
#     return len(points) - 1

# def draw_point_and_edge(prev_idx, curr_idx):
#     cx, cy = to_view(points[curr_idx])
#     cv2.circle(canvas, (cx, cy), 3, (0, 255, 0), -1)        #add dot point
#     cv2.putText(canvas, labels[curr_idx], (cx + 5, cy - 5),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.2, (0, 255, 0), 1)    #text no
#     if prev_idx is not None:
#         p1 = to_view(points[prev_idx])
#         p2 = (cx, cy)
#         cv2.line(canvas, p1, p2, (0, 200, 0), 1)           #line 

# def redraw_canvas():
#     global canvas
#     canvas = make_view()
#     for i, (x, y) in enumerate(points):
#         rx, ry = to_view((x, y))
#         cv2.circle(canvas, (rx, ry), 3, (0, 255, 0), -1)
#         cv2.putText(canvas, labels[i], (rx + 5, ry - 5),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.2, (0, 255, 0), 1)
#     for (i, j) in edges:
#         cv2.line(canvas, to_view(points[i]), to_view(points[j]), (0, 200, 0), 1)
#     cv2.imshow("Routes", canvas)

# def get_points(event, x, y, flags, param):
#     global mode, current_segment
#     if event == cv2.EVENT_LBUTTONDOWN:
#         real = from_view(x, y)
#         if mode == "draw_routes":
#             idx = add_point_or_snap(real)
#             prev_idx = current_segment[-1] if len(current_segment) > 0 else None
#             if prev_idx is not None and prev_idx != idx:
#                 edges.append((prev_idx, idx))
#             if len(current_segment) == 0 or current_segment[-1] != idx:
#                 current_segment.append(idx)
#             draw_point_and_edge(prev_idx, idx)
#             cv2.imshow("Routes", canvas)

#         elif mode == "start_end":
#             start_end_clicks.append(real)
#             cv2.circle(canvas, (x, y), 3, (255, 0, 0), -1)
#             cv2.imshow("Routes", canvas)

# # ------------- STEP 1: DRAW ROUTES -------------
# print("🖱️ Step 1: Draw routes by clicking along roads.")
# print("Keys: 'n' = new segment, 'u' = undo last point, 'r' = remove last point, 's' = save & continue.")

# cv2.namedWindow("Routes")
# cv2.imshow("Routes", canvas)
# cv2.setMouseCallback("Routes", get_points)

# while True:
#     k = cv2.waitKey(1) & 0xFF
#     if k == ord('n'):
#         if current_segment:
#             current_segment = []
#         print("➕ New segment started.")
#     elif k == ord('u'):
#         if current_segment:
#             last = current_segment.pop()
#             if current_segment:
#                 prev = current_segment[-1]
#                 if edges and edges[-1] == (prev, last):
#                     edges.pop()
#             redraw_canvas()
#             print("↩️ Undo last in current segment.")
#     elif k == ord('r'):
#         if points:
#             removed_idx = len(points) - 1
#             points.pop()
#             labels.pop()
#             edges = [(i, j) for (i, j) in edges if i != removed_idx and j != removed_idx]
#             # adjust index references if necessary
#             edges = [(i - (1 if i > removed_idx else 0),
#                       j - (1 if j > removed_idx else 0)) for (i, j) in edges]
#             if current_segment and current_segment[-1] >= len(points):
#                 current_segment.pop()
#             redraw_canvas()
#             print(f"❌ Removed last point ({removed_idx}).")
#         else:
#             print("⚠️ No points to remove.")
#     elif k == ord('s') or k == 13 or k == 27:
#         current_segment = []
#         break

# cv2.destroyAllWindows()

# # ------------- SAVE ROUTE DATA -------------
# np.savez(POINTS_FILE, points=np.array(points, dtype=object), edges=np.array(edges, dtype=object))
# print(f"✅ Saved {len(points)} nodes and {len(edges)} edges to '{POINTS_FILE}'")

# # ------------- BUILD GRAPH FROM SEGMENTS -------------
# def build_graph_from_edges(saved_points, saved_edges):
#     G = nx.Graph()
#     labels = [f"({i})" for i in range(len(saved_points))]
#     for i, label in enumerate(labels):
#         G.add_node(label, pos=tuple(map(int, saved_points[i])))
#     for (i, j) in saved_edges:
#         xi, yi = saved_points[i]
#         xj, yj = saved_points[j]
#         dist = math.dist((xi, yi), (xj, yj))
#         G.add_edge(labels[i], labels[j], weight=dist)
#     return G, labels

# saved_points = points.copy()
# saved_edges = edges.copy()
# G, labels = build_graph_from_edges(saved_points, saved_edges)

# # ------------- REDRAW POINTS FOR START/END -------------
# canvas = make_view()
# for i, (x, y) in enumerate(saved_points):
#     rx, ry = to_view((x, y))
#     cv2.circle(canvas, (rx, ry), 3, (0, 255, 0), -1)
#     cv2.putText(canvas, labels[i], (rx + 5, ry - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.3, (0, 255, 0), 1)
# for (i, j) in saved_edges:
#     cv2.line(canvas, to_view(saved_points[i]), to_view(saved_points[j]), (0, 200, 0), 1)

# # ------------- STEP 2: PICK START & END -------------
# print("🖱️ Step 2: Click 2 points (Start & End) near route to find shortest path.")
# mode = "start_end"
# start_end_clicks = []

# cv2.namedWindow("Routes")
# cv2.imshow("Routes", canvas)
# cv2.setMouseCallback("Routes", get_points)
# cv2.waitKey(0)
# cv2.destroyAllWindows()

# if len(start_end_clicks) != 2:
#     print("⚠️ Please click exactly 2 points!")
#     raise SystemExit()

# def nearest_label(pt):
#     x, y = pt
#     return min(labels, key=lambda l: math.dist((x, y), G.nodes[l]['pos']))

# start_label = nearest_label(start_end_clicks[0])
# end_label = nearest_label(start_end_clicks[1])
# print(f"Start: {start_label}, End: {end_label}")

# path = nx.shortest_path(G, start_label, end_label, weight=None)
# print("Shortest path (fewest edges):", path)

# img_path = img.copy()
# for i in range(len(path) - 1):
#     pt1 = G.nodes[path[i]]['pos']
#     pt2 = G.nodes[path[i + 1]]['pos']
#     cv2.line(img_path, pt1, pt2, (255, 0, 0), 3)

# cv2.imshow("Shortest Path", cv2.resize(img_path, (int(orig_w * DISPLAY_SCALE), int(orig_h * DISPLAY_SCALE))))
# cv2.waitKey(0)
# cv2.destroyAllWindows()

# image scaling__________________________________________________________
# import cv2
# import math
# import networkx as nx
# import numpy as np
# import os
# import ctypes

# # ------------- CONFIG -------------
# IMAGE_PATH = r"C:\Users\BTIS\Desktop\image_scaling_map\mapk.png"
# DISPLAY_SCALE = 0.25
# POINTS_FILE = "points_data.npz"
# SNAP_THRESH = 12

# # ------------- LOAD & PREP -------------
# img = cv2.imread(IMAGE_PATH)
# if img is None:
#     raise Exception("Image not found!")

# orig_h, orig_w = img.shape[:2]

# def make_view():
#     return cv2.resize(img, (int(orig_w * DISPLAY_SCALE), int(orig_h * DISPLAY_SCALE)), interpolation=cv2.INTER_AREA)

# canvas = make_view()

# # ------------- STATE -------------
# points = []
# labels = []
# edges = []
# current_segment = []
# mode = "draw_routes"

# def to_view(pt):
#     x, y = pt
#     return (int(x * DISPLAY_SCALE), int(y * DISPLAY_SCALE))

# def from_view(x, y):
#     return (int(x / DISPLAY_SCALE), int(y / DISPLAY_SCALE))

# def nearest_point_idx(xy, thresh=SNAP_THRESH):
#     if not points:
#         return None
#     x, y = xy
#     dists = [math.hypot(px - x, py - y) for (px, py) in points]
#     j = int(np.argmin(dists))
#     return j if dists[j] <= thresh else None

# def add_point_or_snap(real_xy):
#     j = nearest_point_idx(real_xy, SNAP_THRESH)
#     if j is not None:
#         return j
#     points.append(real_xy)
#     label = f"({len(points) - 1})"
#     labels.append(label)
#     return len(points) - 1

# def draw_point_and_edge(prev_idx, curr_idx):
#     cx, cy = to_view(points[curr_idx])
#     cv2.circle(canvas, (cx, cy), 3, (0, 255, 0), -1)
#     cv2.putText(canvas, labels[curr_idx], (cx + 5, cy - 5),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.2, (0, 255, 0), 1)
#     if prev_idx is not None:
#         p1 = to_view(points[prev_idx])
#         p2 = (cx, cy)
#         cv2.line(canvas, p1, p2, (0, 200, 0), 1)

# def redraw_canvas():
#     global canvas
#     canvas = make_view()
#     for i, (x, y) in enumerate(points):
#         rx, ry = to_view((x, y))
#         cv2.circle(canvas, (rx, ry), 3, (0, 255, 0), -1)
#         cv2.putText(canvas, labels[i], (rx + 5, ry - 5),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.2, (0, 255, 0), 1)
#     for (i, j) in edges:
#         cv2.line(canvas, to_view(points[i]), to_view(points[j]), (0, 200, 0), 1)
#     cv2.imshow("Routes", canvas)

# def get_points(event, x, y, flags, param):
#     global mode, current_segment
#     if event == cv2.EVENT_LBUTTONDOWN:
#         real = from_view(x, y)
#         if mode == "draw_routes":
#             idx = add_point_or_snap(real)
#             prev_idx = current_segment[-1] if len(current_segment) > 0 else None
#             if prev_idx is not None and prev_idx != idx:
#                 edges.append((prev_idx, idx))
#             if len(current_segment) == 0 or current_segment[-1] != idx:
#                 current_segment.append(idx)
#             draw_point_and_edge(prev_idx, idx)
#             cv2.imshow("Routes", canvas)

#         elif mode == "start_end":
#             start_end_clicks.append(real)
#             cv2.circle(canvas, (x, y), 3, (255, 0, 0), -1)
#             cv2.imshow("Routes", canvas)

# # ------------- STEP 1: DRAW ROUTES -------------
# print("🖱️ Step 1: Draw routes by clicking along roads.")
# print("Keys: 'n' = new segment, 'u' = undo last point, 'r' = remove last point, 's' = save & continue.")

# # Dynamic screen handling and centering
# cv2.namedWindow("Routes", cv2.WINDOW_NORMAL)
# screen_res = (1920, 1080)
# try:
#     user32 = ctypes.windll.user32
#     screen_res = user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)
# except:
#     pass

# screen_w, screen_h = screen_res
# scaled_w, scaled_h = int(orig_w * DISPLAY_SCALE), int(orig_h * DISPLAY_SCALE)
# scale_factor = min(screen_w / scaled_w, screen_h / scaled_h)

# window_w, window_h = int(scaled_w * scale_factor), int(scaled_h * scale_factor)
# cv2.resizeWindow("Routes", window_w, window_h)
# x_offset = (screen_w - window_w) // 2
# y_offset = (screen_h - window_h) // 2
# cv2.moveWindow("Routes", x_offset, y_offset)

# cv2.imshow("Routes", canvas)
# cv2.setMouseCallback("Routes", get_points)

# while True:
#     k = cv2.waitKey(1) & 0xFF
#     if k == ord('n'):
#         if current_segment:
#             current_segment = []
#         print("➕ New segment started.")
#     elif k == ord('u'):
#         if current_segment:
#             last = current_segment.pop()
#             if current_segment:
#                 prev = current_segment[-1]
#                 if edges and edges[-1] == (prev, last):
#                     edges.pop()
#             redraw_canvas()
#             print("↩️ Undo last in current segment.")
#     elif k == ord('r'):
#         if points:
#             removed_idx = len(points) - 1
#             points.pop()
#             labels.pop()
#             edges = [(i, j) for (i, j) in edges if i != removed_idx and j != removed_idx]
#             edges = [(i - (1 if i > removed_idx else 0),
#                       j - (1 if j > removed_idx else 0)) for (i, j) in edges]
#             if current_segment and current_segment[-1] >= len(points):
#                 current_segment.pop()
#             redraw_canvas()
#             print(f"❌ Removed last point ({removed_idx}).")
#         else:
#             print("⚠️ No points to remove.")
#     elif k == ord('s') or k == 13 or k == 27:
#         current_segment = []
#         break

# cv2.destroyAllWindows()

# # ------------- SAVE ROUTE DATA -------------
# np.savez(POINTS_FILE, points=np.array(points, dtype=object), edges=np.array(edges, dtype=object))
# print(f"✅ Saved {len(points)} nodes and {len(edges)} edges to '{POINTS_FILE}'")

# # ------------- BUILD GRAPH FROM SEGMENTS -------------
# def build_graph_from_edges(saved_points, saved_edges):
#     G = nx.Graph()
#     labels = [f"({i})" for i in range(len(saved_points))]
#     for i, label in enumerate(labels):
#         G.add_node(label, pos=tuple(map(int, saved_points[i])))
#     for (i, j) in saved_edges:
#         xi, yi = saved_points[i]
#         xj, yj = saved_points[j]
#         dist = math.dist((xi, yi), (xj, yj))
#         G.add_edge(labels[i], labels[j], weight=dist)
#     return G, labels

# saved_points = points.copy()
# saved_edges = edges.copy()
# G, labels = build_graph_from_edges(saved_points, saved_edges)

# # ------------- REDRAW POINTS FOR START/END -------------
# canvas = make_view()
# for i, (x, y) in enumerate(saved_points):
#     rx, ry = to_view((x, y))
#     cv2.circle(canvas, (rx, ry), 3, (0, 255, 0), -1)
#     cv2.putText(canvas, labels[i], (rx + 5, ry - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.2, (0, 255, 0), 1)
# for (i, j) in saved_edges:
#     cv2.line(canvas, to_view(saved_points[i]), to_view(saved_points[j]), (0, 200, 0), 1)

# # ------------- STEP 2: PICK START & END -------------
# print("🖱️ Step 2: Click 2 points (Start & End) near route to find shortest path.")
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
#     print("⚠️ Please click exactly 2 points!")
#     raise SystemExit()

# def nearest_label(pt):
#     x, y = pt
#     return min(labels, key=lambda l: math.dist((x, y), G.nodes[l]['pos']))

# start_label = nearest_label(start_end_clicks[0])
# end_label = nearest_label(start_end_clicks[1])
# print(f"Start: {start_label}, End: {end_label}")

# path = nx.shortest_path(G, start_label, end_label, weight=None)
# print("Shortest path (fewest edges):", path)

# img_path = img.copy()
# for i in range(len(path) - 1):
#     pt1 = G.nodes[path[i]]['pos']
#     pt2 = G.nodes[path[i + 1]]['pos']
#     cv2.line(img_path, pt1, pt2, (255, 0, 0), 1)

# cv2.namedWindow("Shortest Path", cv2.WINDOW_NORMAL)
# cv2.resizeWindow("Shortest Path", window_w, window_h)
# cv2.moveWindow("Shortest Path", x_offset, y_offset)
# cv2.imshow("Shortest Path", cv2.resize(img_path, (window_w, window_h)))
# cv2.waitKey(0)
# cv2.destroyAllWindows()



# auto image scaling2 ______________________________________________

import cv2
import math
import itertools
import networkx as nx
import numpy as np
import os
import ctypes

# ------------- CONFIG -------------
IMAGE_PATH = r"C:\Users\BTIS\Desktop\image_scaling_map\map3.png"
POINTS_FILE = "points_data.npz"
SNAP_THRESH = 12

# ------------- LOAD & PREP -------------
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
points = []
labels = []
edges = []
current_segment = []
mode = "draw_routes"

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
    j = nearest_point_idx(real_xy, SNAP_THRESH)
    if j is not None:
        return j
    points.append(real_xy)
    label = f"({len(points) - 1})"
    labels.append(label)
    return len(points) - 1

def draw_point_and_edge(prev_idx, curr_idx):
    cx, cy = to_view(points[curr_idx])
    cv2.circle(canvas, (cx, cy), 3, (0, 255, 0), -1)
    cv2.putText(canvas, labels[curr_idx], (cx + 5, cy - 5),
                cv2.FONT_HERSHEY_SIMPLEX, 0.2, (0, 255, 0), 1)
    if prev_idx is not None:
        p1 = to_view(points[prev_idx])
        p2 = (cx, cy)
        cv2.line(canvas, p1, p2, (0, 200, 0), 2)

def redraw_canvas():
    global canvas
    canvas = make_view()
    for i, (x, y) in enumerate(points):
        rx, ry = to_view((x, y))
        cv2.circle(canvas, (rx, ry), 3, (0, 255, 0), -1)
        cv2.putText(canvas, labels[i], (rx + 5, ry - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.2, (0, 255, 0), 1)
    for (i, j) in edges:
        cv2.line(canvas, to_view(points[i]), to_view(points[j]), (0, 200, 0), 2)
    cv2.imshow("Routes", canvas)

def get_points(event, x, y, flags, param):
    global mode, current_segment
    if event == cv2.EVENT_LBUTTONDOWN:
        real = from_view(x, y)
        if mode == "draw_routes":
            idx = add_point_or_snap(real)
            prev_idx = current_segment[-1] if len(current_segment) > 0 else None
            if prev_idx is not None and prev_idx != idx:
                edges.append((prev_idx, idx))
            if len(current_segment) == 0 or current_segment[-1] != idx:
                current_segment.append(idx)
            draw_point_and_edge(prev_idx, idx)
            cv2.imshow("Routes", canvas)
        elif mode == "start_end":
            start_end_clicks.append(real)
            cv2.circle(canvas, (x, y), 3, (255, 0, 0), -1)
            cv2.imshow("Routes", canvas)

# ------------- STEP 1: DRAW ROUTES -------------
print(" Step 1: Draw routes by clicking along roads.")
print("Keys: 'n' = new segment, 'u' = undo last point, 'r' = remove last point, 's' = save & continue.")

cv2.imshow("Routes", canvas)
cv2.setMouseCallback("Routes", get_points)

while True:
    k = cv2.waitKey(1) & 0xFF
    if k == ord('n'):
        if current_segment:
            current_segment = []
        print(" New segment started.")
    elif k == ord('u'):
        if current_segment:
            last = current_segment.pop()
            if current_segment:
                prev = current_segment[-1]
                if edges and edges[-1] == (prev, last):
                    edges.pop()
            redraw_canvas()
            print("↩ Undo last in current segment.")
    elif k == ord('r'):
        if points:
            removed_idx = len(points) - 1
            points.pop()
            labels.pop()
            edges = [(i, j) for (i, j) in edges if i != removed_idx and j != removed_idx]
            edges = [(i - (1 if i > removed_idx else 0),
                      j - (1 if j > removed_idx else 0)) for (i, j) in edges]
            if current_segment and current_segment[-1] >= len(points):
                current_segment.pop()
            redraw_canvas()
            print(f" Removed last point ({removed_idx}).")
        else:
            print(" No points to remove.")
    elif k == ord('s') or k == 13 or k == 27:
        current_segment = []
        break

cv2.destroyAllWindows()

# ------------- SAVE ROUTE DATA -------------
np.savez(POINTS_FILE, points=np.array(points, dtype=object), edges=np.array(edges, dtype=object))
print(f" Saved {len(points)} nodes and {len(edges)} edges to '{POINTS_FILE}'")

# ------------- BUILD GRAPH FROM SEGMENTS -------------
def build_graph_from_edges(saved_points, saved_edges):
    G = nx.Graph()
    labels = [f"({i})" for i in range(len(saved_points))]
    for i, label in enumerate(labels):
        G.add_node(label, pos=tuple(map(int, saved_points[i])))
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
    cv2.circle(canvas, (rx, ry), 3, (0, 255, 0), -1)
    cv2.putText(canvas, labels[i], (rx + 5, ry - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.3, (0, 255, 0), 1)
for (i, j) in saved_edges:
    cv2.line(canvas, to_view(saved_points[i]), to_view(saved_points[j]), (0, 200, 0), 2)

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

def nearest_label(pt):
    x, y = pt
    return min(labels, key=lambda l: math.dist((x, y), G.nodes[l]['pos']))

start_label = nearest_label(start_end_clicks[0])
end_label = nearest_label(start_end_clicks[1])
print(f"Start: {start_label}, End: {end_label}")

path = nx.shortest_path(G, start_label, end_label, weight=None)
print("Shortest path (fewest edges):", path)

img_path = img.copy()
for i in range(len(path) - 1):
    pt1 = G.nodes[path[i]]['pos']
    pt2 = G.nodes[path[i + 1]]['pos']
    cv2.line(img_path, pt1, pt2, (255, 0, 0), 2)

cv2.imshow("Shortest Path", cv2.resize(img_path, (window_w, window_h)))
cv2.waitKey(0)
cv2.destroyAllWindows()
