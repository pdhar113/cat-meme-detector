import os
import cv2
import numpy as np


class MemeManager:
    def __init__(self, images_dir: str = None):
        if images_dir is None:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            images_dir = os.path.join(script_dir, "images")

        self.images_dir = images_dir
        self.images = {}

        self._load_images()

    def _load_images(self):
        image_files = {
            "blank": "blank.jpg",
            "mouth": "mouth.jpg",
            "pointing": "actually-cat.jpg",
            "happy": "happy-cat.jpg",
        }

        for name, filename in image_files.items():
            filepath = os.path.join(self.images_dir, filename)
            img = cv2.imread(filepath)

            if img is None:
                print(f"Warning: {filename} not found or couldn't be loaded")
            else:
                self.images[name] = img

    def get_meme_image(
        self,
        tongue_out: bool,
        tongue_out_confirmed: bool = False,
        pointing_up: bool = False,
        hands_up: bool = False,
    ) -> np.ndarray:
        # priority: hands_up > pointing > tongue > mouth > blank
        if hands_up:
            return self.images.get("happy")
        elif pointing_up:
            return self.images.get("pointing")
        elif tongue_out_confirmed and tongue_out:
            return self.images.get("mouth")
        elif tongue_out:
            return self.images.get("mouth")
        else:
            return self.images.get("blank")

    def get_status_info(
        self,
        tongue_out: bool,
        tongue_out_confirmed: bool = False,
        pointing_up: bool = False,
        hands_up: bool = False,
    ) -> tuple[str, str, tuple]:
        if hands_up:
            return (
                "Gesture: BOTH HANDS UP",
                "Showing: HAPPY CAT meme",
                (255, 192, 203),  # Light pink
            )
        elif pointing_up:
            return (
                "Gesture: POINTING UP",
                "Showing: CAT meme",
                (0, 165, 255),  # Orange
            )
        elif tongue_out_confirmed and tongue_out:
            return (
                "Mouth: OPEN + TONGUE OUT",
                "Showing: MOUTH meme (Tongue detected!)",
                (255, 0, 255),  # Magenta
            )
        elif tongue_out:
            return (
                "Mouth: OPEN",
                "Showing: MOUTH meme",
                (0, 255, 0),  # Green
            )
        else:
            return (
                "Mouth: CLOSED",
                "Showing: BLANK meme",
                (0, 0, 255),  # Red
            )
