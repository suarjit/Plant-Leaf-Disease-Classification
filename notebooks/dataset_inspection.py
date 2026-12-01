
import os

dataset_path = r"data\extracted"

total_images = 0
total_classes = 0

print("IMAGE COUNT BY CLASS")
print("-" * 50)

for class_name in sorted(os.listdir(dataset_path)):
    class_path = os.path.join(dataset_path, class_name)

    if os.path.isdir(class_path):
        total_classes += 1

        images = [
            file for file in os.listdir(class_path)
            if file.lower().endswith((".jpg", ".jpeg", ".png"))
        ]

        count = len(images)
        total_images += count

        print(f"{class_name}: {count}")

print("-" * 50)
print("Total classes:", total_classes)
print("Total images:", total_images)
