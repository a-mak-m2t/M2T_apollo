from ultralytics import YOLO
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
import os

# Create the output directory if it doesn't exist to prevent errors.
# The `exist_ok=True` argument ensures that no error is raised if the directory already exists.
output_dir = "results/output"
os.makedirs(output_dir, exist_ok=True)

# Load a COCO-pretrained YOLOv8n model
model = YOLO("models/yolo12n_traffic.pt")

# Run inference with the YOLOv8n model on the 'bus.jpg' image
results = model(
    source="images/",
    save=True,
    save_txt=True,
    project="results",
    name="predictions",
    classes=[0, 1, 2],
)

results_dir = "results/predictions"
image_files = [
    f for f in os.listdir(results_dir) if f.endswith((".jpg", ".jpeg", ".png"))
]

# Define a mapping from class ID to desired label
class_labels = {0: "go straight or go left", 1: "stop"}

for image_file in image_files:
    image_path = os.path.join(results_dir, image_file)
    img = mpimg.imread(image_path)
    plt.figure(figsize=(10, 10))
    plt.imshow(img)

    # Get the corresponding label file
    label_file = os.path.splitext(image_file)[0] + ".txt"
    label_path = os.path.join(results_dir, "labels", label_file)

    title_label = "No detections"  # Default title if no detections
    if os.path.exists(label_path):
        with open(label_path, "r") as f:
            lines = f.readlines()
            if lines:
                # Assuming one detection per image for simplicity in title
                # If multiple detections, this will just show the first one's label
                class_id = int(lines[0].split()[0])
                title_label = class_labels.get(
                    class_id, f"Unknown class ID: {class_id}"
                )

    plt.title(title_label)
    plt.axis("off")

    # Define the full path for the output file
    output_path = os.path.join(output_dir, image_file)

    # Save the figure to the specified file path.
    # This replaces the plt.show() command.
    plt.savefig(output_path, bbox_inches="tight", pad_inches=0)

    # Close the plot to free up memory, which is good practice in a loop.
    plt.close()

print(f"Processed images have been saved to the '{output_dir}' directory.")
