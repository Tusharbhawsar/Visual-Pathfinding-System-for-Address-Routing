# import cv2
# import math

# # read image
# img = cv2.imread(r'c:\Users\BTIS\Desktop\image_scaling_map\dd.png')
# points = []

# # mouse callback function
# def get_points(event, x, y, flags, param):
#     if event == cv2.EVENT_LBUTTONDOWN:
#         points.append((x, y))
#         cv2.circle(img, (x, y), 5, (0, 0, 255), -1)
#         cv2.imshow('Map', img)

# cv2.imshow('Map', img)
# cv2.setMouseCallback('Map', get_points)

# print("Click two points on the image...")
# cv2.waitKey(0)
# cv2.destroyAllWindows()

# # check if 2 points are selected
# if len(points) == 2:
#     (x1, y1), (x2, y2) = points
#     pixel_distance = math.dist((x1, y1), (x2, y2))
    
#     # Example: 1 pixel = 0.5 km (based on map scale)
#     scale = 0.5  
#     real_distance = pixel_distance * scale

#     print(f"Pixel distance: {pixel_distance:.2f}")
#     print(f"Real distance: {real_distance:.2f} km")

# import cv2

# img = cv2.imread(r'c:\Users\BTIS\Desktop\image_scaling_map\dd.png')

# # check if image loaded
# if img is None:
#     print("Error: image not found or path incorrect.")
# else:
#     # resize only for display (not for measurement)
#     scale_percent = 25  # show 25% size
#     width = int(img.shape[1] * scale_percent / 100)
#     height = int(img.shape[0] * scale_percent / 100)
#     dim = (width, height)

#     resized = cv2.resize(img, dim, interpolation=cv2.INTER_AREA)
#     cv2.imshow("Map (Resized)", resized)
#     cv2.waitKey(0)
#     cv2.destroyAllWindows()


import cv2
import math

# ---------- CONFIG ----------
IMAGE_PATH = r"C:\Users\BTIS\Desktop\image_scaling_map\dd.png"
DISPLAY_SCALE = 0.25     # show only 25% size for big image
PIXEL_TO_KM = 0.5        # example: 1 pixel = 0.5 km (adjust this based on map scale)
# ----------------------------

# read image
img = cv2.imread(IMAGE_PATH)

if img is None:
    raise Exception("Image not found. Check file path!")

# original size
orig_h, orig_w = img.shape[:2]

# resize image for display
resized = cv2.resize(img, (int(orig_w * DISPLAY_SCALE), int(orig_h * DISPLAY_SCALE)), interpolation=cv2.INTER_AREA)

points = []

# mouse callback function
def get_points(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN:
        # save scaled-back coordinates
        real_x = int(x / DISPLAY_SCALE)
        real_y = int(y / DISPLAY_SCALE)
        points.append((real_x, real_y))

        # show red dot where clicked
        cv2.circle(resized, (x, y), 5, (0, 0, 255), -1)
        cv2.imshow("Map (Click 2 Points)", resized)

cv2.imshow("Map (Click 2 Points)", resized)
cv2.setMouseCallback("Map (Click 2 Points)", get_points)

print("🖱️ Click two points on the image (then press any key to continue)...")
cv2.waitKey(0)
cv2.destroyAllWindows()

if len(points) == 2:
    (x1, y1), (x2, y2) = points
    pixel_distance = math.dist((x1, y1), (x2, y2))
    real_distance = pixel_distance * PIXEL_TO_KM

    print(f"✅ Pixel distance: {pixel_distance:.2f}")
    print(f"🌍 Real-world distance: {real_distance:.2f} km (using {PIXEL_TO_KM} km/pixel)")
else:
    print("❌ You need to click exactly two points.")
