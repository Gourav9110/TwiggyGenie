import json
from pathlib import Path

# Find the data folder
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"


def load_json(filename):
    file_path = DATA_DIR / filename

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


# Load all dataset files
restaurants = load_json("restaurants.json")
dishes = load_json("dishes.json")
intents = load_json("intents.json")


# Display dataset information
print("===== TWIGGY GENIE DATASET =====")
print("Total restaurants:", len(restaurants))
print("Total dishes:", len(dishes))
print("Total intents:", len(intents))

print("\nFirst restaurant:")
print(restaurants[0])

print("\nFirst dish:")
print(dishes[0])