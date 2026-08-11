import re

import cv2
import numpy as np
import tensorflow as tf

IMG_SIZE = 128
KNOWN_DENOMINATIONS = ["5", "10", "20", "50", "100", "200", "500", "2000"]
CIRCULATION_BY_DENOMINATION = {
    "5": "In Circulation",
    "10": "In Circulation",
    "20": "In Circulation",
    "50": "In Circulation",
    "100": "In Circulation",
    "200": "In Circulation",
    "500": "In Circulation",
    "2000": "Not In Circulation",
}


def multi_scale_edges_tf(image):
    gray = tf.image.rgb_to_grayscale(image)
    gray = tf.expand_dims(gray, axis=0)
    sobel = tf.image.sobel_edges(gray)
    sobel = tf.reduce_sum(tf.abs(sobel), axis=-1)
    sobel = tf.squeeze(sobel, axis=0)
    sobel = tf.image.resize(sobel, (IMG_SIZE, IMG_SIZE))
    return sobel


def prepare_image(image_path):
    image = cv2.imread(image_path)
    if image is None:
        raise ValueError("Unable to read the uploaded image. Please use a valid PNG or JPG file.")

    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    image_resized = cv2.resize(image_rgb, (IMG_SIZE, IMG_SIZE))
    image_resized = image_resized.astype("float32") / 255.0

    edge = multi_scale_edges_tf(tf.convert_to_tensor(image_resized, dtype=tf.float32))
    edge = edge.numpy()

    rgb_input = np.expand_dims(image_resized, axis=0)
    edge_input = np.expand_dims(edge, axis=0)
    return rgb_input, edge_input


def guess_denomination_from_filename(filename):
    cleaned = filename.replace("_", " ").replace("-", " ")
    candidates = re.findall(r"\d{1,4}", cleaned)
    for candidate in candidates:
        if candidate in KNOWN_DENOMINATIONS:
            return candidate
    return None


def get_circulation_status(denomination):
    if denomination is None:
        return "Unknown"
    return CIRCULATION_BY_DENOMINATION.get(denomination, "Unknown")
