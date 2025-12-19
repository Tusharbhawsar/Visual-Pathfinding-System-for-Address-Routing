from fastapi import FastAPI, UploadFile, Form, File
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
import numpy as np
import cv2
import heapq, math, io, random, sqlite3
from PIL import Image
import os
import requests

import uvicorn

app = FastAPI(title="Address Routing API")
app.mount("/static", StaticFiles(directory="static"), name="static")


DB_PATH = "addresses.db"
MASK_PATH = "static/masks/mask_data_pho.npy"
IMAGES_PATH = "static/images"  # folder for images
# ------------------- DB INIT -------------------
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS addresses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            x INTEGER,
            y INTEGER
        )
    """)
    conn.commit()
    conn.close()

init_db()


# ------------------- HELPER FUNCTIONS -------------------
def a_star(mask, start, goal):
    h, w = mask.shape
    def heuristic(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
    dirs = [(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
    costs = [math.sqrt(2),1,math.sqrt(2),1,1,math.sqrt(2),1,math.sqrt(2)]
    frontier = [(0, start)]
    came_from = {start: None}
    g = {start: 0}

    while frontier:
        _, cur = heapq.heappop(frontier)
        if cur == goal:
            break
        for d, cost in zip(dirs, costs):
            nx, ny = cur[0]+d[0], cur[1]+d[1]
            if 0<=nx<w and 0<=ny<h and mask[ny,nx]==255:
                n = (nx,ny)
                ng = g[cur]+cost
                if n not in g or ng<g[n]:
                    g[n]=ng
                    f=ng+heuristic(n,goal)
                    heapq.heappush(frontier,(f,n))
                    came_from[n]=cur
    if goal not in came_from:
        return None
    path=[]
    cur=goal
    while cur!=start:
        path.append(cur)
        cur=came_from[cur]
    path.append(start)
    path.reverse()
    return path


def find_nearest_on_route(mask, pt):
    route_pts = np.argwhere(mask==255)
    if len(route_pts)==0:
        raise Exception("No routes in mask!")
    route_pts = route_pts[:,[1,0]]
    diffs = route_pts - np.array(pt)
    dists = np.hypot(diffs[:,0],diffs[:,1])
    idx = np.argmin(dists)
    return tuple(route_pts[idx])


# -------------------  CREATE 25 RANDOM ADDRESSES -------------------
# @app.post("/generate-addresses")
# async def generate_addresses(mask: UploadFile = File(...)):
#     try:
#         #  Check file type
#         if not mask.filename.endswith(".npy") and not mask.filename.endswith(".npz"):
#             return JSONResponse({"error": "Please upload a valid .npy or .npz file"}, status_code=400)
        
#         #  Load NumPy mask
#         mask_data = np.load(mask.file)
#         if isinstance(mask_data, np.lib.npyio.NpzFile):
#             mask_data = list(mask_data.values())[0]

#         #  Validate route points
#         route_points = np.argwhere(mask_data == 255)
#         if len(route_points) < 25:
#             return JSONResponse({"error": "Not enough route pixels!"}, status_code=400)

#         #  Randomly select 25 points
#         chosen_pts = route_points[np.random.choice(len(route_points), 25, replace=False)]

#         #  Save to SQLite
#         if not os.path.exists(DB_PATH):
#             conn = sqlite3.connect(DB_PATH)
#             conn.execute("CREATE TABLE IF NOT EXISTS addresses (name TEXT PRIMARY KEY, x INTEGER, y INTEGER)")
#             conn.close()

#         conn = sqlite3.connect(DB_PATH)
#         c = conn.cursor()
#         c.execute("DELETE FROM addresses")  # reset old
#         for i, (y, x) in enumerate(chosen_pts):
#             name = f"A{i+1}"
#             c.execute("INSERT OR REPLACE INTO addresses(name, x, y) VALUES (?, ?, ?)", (name, int(x), int(y)))
#         conn.commit()
#         conn.close()

#         return {
#             "message": "25 addresses generated & saved successfully",
#             "addresses": [f"A{i+1}" for i in range(25)]
#         }

#     except Exception as e:
#         return JSONResponse({"error": str(e)}, status_code=500)

# Yeh function generate_addresses() ek FastAPI POST endpoint hai jo uploaded NumPy mask file se 
# addresses generate karta hai aur unhe SQLite database me save karta hai. Basically, 
# yeh function ek map ke route pixels pe max 80 evenly spaced addresses create karta hai.

@app.post("/generate-addresses")
async def generate_addresses(mask: UploadFile = File(...)):
    try:
        import numpy as np
        import os, sqlite3
        from fastapi.responses import JSONResponse

        #  File type check
        if not mask.filename.endswith(".npy") and not mask.filename.endswith(".npz"):
            return JSONResponse({"error": "Please upload a valid .npy or .npz file"}, status_code=400)
        
        #  Load NumPy mask
        mask_data = np.load(mask.file)
        if isinstance(mask_data, np.lib.npyio.NpzFile):
            mask_data = list(mask_data.values())[0]

        #  Extract route pixels (255)
        route_points = np.argwhere(mask_data == 255)
        if len(route_points) < 80:
            return JSONResponse({"error": "Not enough route pixels!"}, status_code=400)

        #  Ensure DB & Table exist
        if not os.path.exists(DB_PATH):
            conn = sqlite3.connect(DB_PATH)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS addresses (
                    name TEXT PRIMARY KEY,
                    x INTEGER,
                    y INTEGER
                )
            """)
            conn.close()

        #  Connect to DB
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()

        #  Check how many points already exist
        c.execute("SELECT COUNT(*) FROM addresses")
        existing_count = c.fetchone()[0]

        if existing_count >= 80:
            conn.close()
            return {"message": "80 addresses already exist. No new points added."}

        #  Calculate how many new points we can add
        remaining = 80 - existing_count

        #  Spread points evenly along the path (instead of random)
        indices = np.linspace(0, len(route_points) - 1, num=remaining, dtype=int)
        spaced_pts = route_points[indices]

        #  Remove points too close to existing ones (distance threshold)
        DIST_THRESHOLD = 10  # min distance between points in pixels
        final_pts = []
        for y, x in spaced_pts:
            too_close = False
            for (py, px) in final_pts:
                if np.sqrt((py - y) ** 2 + (px - x) ** 2) < DIST_THRESHOLD:
                    too_close = True
                    break
            if not too_close:
                final_pts.append((y, x))
            if len(final_pts) >= remaining:
                break

        # Save new points
        for i, (y, x) in enumerate(final_pts, start=existing_count + 1):
            name = f"A{i}"
            c.execute("INSERT OR IGNORE INTO addresses(name, x, y) VALUES (?, ?, ?)", (name, int(x), int(y)))

        conn.commit()
        conn.close()

        return {
            "message": f"{len(final_pts)} new addresses added. Total = {existing_count + len(final_pts)}",
            "addresses": [f"A{i+1}" for i in range(existing_count + len(final_pts))]
        }

    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)



# -------------------  GET/Fetch ADDRESS from db  -------------------
@app.get("/addresses")
async def get_addresses():
    # Connect to DB:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    # Fetch all addresses:
    c.execute("SELECT name, x, y FROM addresses")
    rows = c.fetchall()  
    # Close DB connection:
    conn.close()
    return {"addresses": [{"name":r[0], "x":r[1], "y":r[2]} for r in rows]}


# ------------------- 3 CREATE PATH BETWEEN ADDRESSES -------------------
@app.post("/path-between-addresses")
async def path_between_addresses(
    image_url: str = Form(...),
    start_address: str = Form(...),
    end_address: str = Form(...)
):
    try:
        #  Step 1: Load image (directly from file if static)
        if image_url.startswith("http://127.0.0.1:8000/static/images/"):
            file_name = image_url.split("/static/images/")[-1]
            local_path = os.path.join(IMAGES_PATH, file_name)

            if not os.path.exists(local_path):
                return JSONResponse({"error": "Image not found in static/images"}, status_code=404)

            img = np.array(Image.open(local_path).convert("RGB"))
        else:
            # Remote URL (fallback)
            response = requests.get(image_url, timeout=5)
            if response.status_code != 200:
                return JSONResponse({"error": "Unable to fetch image from URL"}, status_code=400)
            img = np.array(Image.open(io.BytesIO(response.content)).convert("RGB"))

        #  Step 2: Load mask .npy
        if not os.path.exists(MASK_PATH):
            return JSONResponse({"error": "Mask file not found"}, status_code=404)

        mask_data = np.load(MASK_PATH)
        if isinstance(mask_data, np.lib.npyio.NpzFile):
            mask_data = list(mask_data.values())[0]

        #  Step 3: Get coordinates of Start and End from DB:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT x, y FROM addresses WHERE name=?", (start_address,))
        start_row = c.fetchone()
        c.execute("SELECT x, y FROM addresses WHERE name=?", (end_address,))
        end_row = c.fetchone()
        conn.close()

        if not start_row or not end_row:
            return JSONResponse({"error": "Invalid start or end address"}, status_code=400)

        start_pt = (start_row[0], start_row[1])
        end_pt = (end_row[0], end_row[1])

        #  Snap Points to Mask & Find Path:
        start_pt = find_nearest_on_route(mask_data, start_pt)
        end_pt = find_nearest_on_route(mask_data, end_pt)
        path = a_star(mask_data, start_pt, end_pt)
        if not path:
            return JSONResponse({"error": "No path found"}, status_code=400)

        #  Step 5: Draw path
        path_img = img.copy()
        pts = np.array(path, dtype=np.int32)
        cv2.polylines(path_img, [pts], False, (0, 255, 0), 2)

        #  Step 6: Return image
        _, buffer = cv2.imencode(".png", cv2.cvtColor(path_img, cv2.COLOR_RGB2BGR))
        return StreamingResponse(io.BytesIO(buffer.tobytes()), media_type="image/png")

    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)


#function take the image & coord. from the db and return the updated draw point image
@app.post("/draw-addresses")
async def draw_addresses(image: UploadFile = File(...)):
    """
    Fetch all saved address coordinates from DB
    Draw them on the uploaded map image
    Return generated PNG image
    """
    try:
        # ---------- LOAD IMAGE ----------
        img_bytes = await image.read()
        img = np.array(Image.open(io.BytesIO(img_bytes)).convert("RGB"))

        # ---------- FETCH ADDRESSES from db----------
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT name, x, y FROM addresses")
        rows = c.fetchall()
        conn.close()

        if not rows:
            return JSONResponse({"error": "No addresses found in database"}, status_code=404)

        # ---------- DRAW POINTS ON Image----------
        for (name, x, y) in rows:
            cv2.circle(img, (x, y), 6, (0, 0, 255), -1)  # red dot
            cv2.putText(img, name, (x + 10, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 
                        0.8, (255, 255, 255), 2, cv2.LINE_AA)

        # ---------- RETURN IMAGE ----------
        _, buffer = cv2.imencode('.png', cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
        return StreamingResponse(io.BytesIO(buffer.tobytes()), media_type="image/png")

    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)
    

#  New API — Get all image URLs
@app.get("/get-images")
async def get_images():
    try:
        if not os.path.exists(IMAGES_PATH):
            return JSONResponse({"error": "Image directory not found"}, status_code=404)

        #  Get list of image files
        image_files = [
            f for f in os.listdir(IMAGES_PATH)
            if f.lower().endswith((".png", ".jpg", ".jpeg"))
        ]

        #  Build full URLs (assuming local server)
        base_url = "http://127.0.0.1:8000/static/images/"
        image_urls = [base_url + f for f in image_files]

        return {"count": len(image_urls), "images": image_urls}

    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)