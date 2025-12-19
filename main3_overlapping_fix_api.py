from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import StreamingResponse, JSONResponse
import numpy as np
import cv2
import math
import heapq
import io
from PIL import Image

app = FastAPI(title="Shortest Path API", version="1.0")

# ------------------- A* PATH FIND FUNCTION -------------------
def a_star(mask, start, goal):
    h, w = mask.shape

    def heuristic(a, b):
        return math.hypot(a[0] - b[0], a[1] - b[1])

    directions = [(-1, -1), (-1, 0), (-1, 1),
                  (0, -1), (0, 1),
                  (1, -1), (1, 0), (1, 1)]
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
            if 0 <= nx < w and 0 <= ny < h and mask[ny, nx] == 255:
                neighbor = (nx, ny)
                tentative_g = g_score[current] + cost
                if neighbor not in g_score or tentative_g < g_score[neighbor]:
                    g_score[neighbor] = tentative_g
                    f_score = tentative_g + heuristic(neighbor, goal)
                    heapq.heappush(frontier, (f_score, neighbor))
                    came_from[neighbor] = current

    if goal not in came_from:
        return None

    path = []
    current = goal
    while current != start:
        path.append(current)
        current = came_from[current]
    path.append(start)
    path.reverse()
    return path


# ------------------- SNAP FUNCTION -------------------
def find_nearest_on_route(mask, pt):
    route_points = np.argwhere(mask == 255)
    if len(route_points) == 0:
        raise Exception("No routes drawn in mask!")
    route_points = route_points[:, [1, 0]]
    diffs = route_points - np.array(pt)
    dists = np.hypot(diffs[:, 0], diffs[:, 1])
    idx = np.argmin(dists)
    return tuple(route_points[idx])


# ------------------- API ENDPOINT -------------------
@app.post("/shortest-path")
async def shortest_path(
    image: UploadFile = File(...),
    mask: UploadFile = File(...),
    start_x: int = Form(...),
    start_y: int = Form(...),
    end_x: int = Form(...),
    end_y: int = Form(...)
):
    try:
        # ---------- LOAD IMAGE ----------
        image_bytes = await image.read()
        img = np.array(Image.open(io.BytesIO(image_bytes)).convert("RGB"))

        # ---------- LOAD MASK ----------
        mask_bytes = await mask.read()
        np_buffer = io.BytesIO(mask_bytes)
        loaded = np.load(np_buffer)
        if isinstance(loaded, np.lib.npyio.NpzFile):
            mask_data = list(loaded.values())[0]
        else:
            mask_data = loaded

        # ---------- SNAP POINTS ----------
        start_pt = find_nearest_on_route(mask_data, (start_x, start_y))
        end_pt = find_nearest_on_route(mask_data, (end_x, end_y))

        # ---------- FIND SHORTEST PATH ----------
        path = a_star(mask_data, start_pt, end_pt)
        if not path:
            return JSONResponse({"error": "No path found"}, status_code=400)

        # ---------- DRAW PATH ----------
        path_img = img.copy()
        pts = np.array(path, dtype=np.int32)
        cv2.polylines(path_img, [pts], isClosed=False, color=(0, 0, 255), thickness=7)

        # ---------- RETURN IMAGE ----------
        _, buffer = cv2.imencode(".png", cv2.cvtColor(path_img, cv2.COLOR_RGB2BGR))
        return StreamingResponse(io.BytesIO(buffer.tobytes()), media_type="image/png")

    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)


# ------------------- RUN (DEV MODE) -------------------
# Run using: uvicorn app:app --host 0.0.0.0 --port 8000
