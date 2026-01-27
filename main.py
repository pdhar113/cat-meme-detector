import argparse
import cv2

from face_detector import FaceDetector
from hand_detector import HandDetector
from meme_manager import MemeManager


class MemeDetectorApp:
    def __init__(self, camera_id: int = 0):
        self.camera_id = camera_id
        self.face_detector = FaceDetector()
        self.hand_detector = HandDetector()
        self.meme_manager = MemeManager()

    def _setup_windows(self):
        cv2.namedWindow("Meme Display", cv2.WINDOW_NORMAL | cv2.WINDOW_KEEPRATIO)
        cv2.resizeWindow("Meme Display", 400, 400)
        cv2.moveWindow("Meme Display", 500, 100)

        cv2.namedWindow("Camera Feed", cv2.WINDOW_NORMAL | cv2.WINDOW_KEEPRATIO)
        cv2.moveWindow("Camera Feed", 50, 100)

    def _draw_status(self, frame, status_text: str, meme_text: str, color: tuple):
        cv2.putText(frame, status_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
        cv2.putText(
            frame,
            meme_text,
            (10, 70),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2,
        )

    def run(self):
        cap = cv2.VideoCapture(self.camera_id)

        if not cap.isOpened():
            print(f"ERROR: Could not open camera with ID {self.camera_id}")
            print("Make sure your camera is connected and use the correct camera ID")
            return

        self._setup_windows()

        print(f"Starting meme detector with camera ID {self.camera_id}...")
        print("Press 'q' to quit")

        frame_count = 0

        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    print("ERROR: Failed to read from camera. Is it still connected?")
                    break

                frame_count += 1
                frame = cv2.flip(frame, 1)  # mirror effect

                # detect gestures
                tongue_out, tongue_out_confirmed = (
                    self.face_detector.detect_mouth_state(frame)
                )
                pointing_up = self.hand_detector.detect_pointing_gesture(frame)
                hands_up = self.hand_detector.detect_both_hands_up(frame)

                meme_img = self.meme_manager.get_meme_image(
                    tongue_out, tongue_out_confirmed, pointing_up, hands_up
                )

                status_text, meme_text, color = self.meme_manager.get_status_info(
                    tongue_out, tongue_out_confirmed, pointing_up, hands_up
                )

                self._draw_status(frame, status_text, meme_text, color)
                cv2.imshow("Camera Feed", frame)

                if meme_img is not None:
                    meme_resized = cv2.resize(meme_img, (400, 400))
                    cv2.imshow("Meme Display", meme_resized)

                key = cv2.waitKey(1) & 0xFF
                if key == ord("q"):
                    print("Quitting...")
                    break

                # log status every 30 frames
                if frame_count % 30 == 0:
                    print(
                        f"Frame {frame_count}: Pointing={pointing_up}, "
                        f"Hands_up={hands_up}, Tongue_out={tongue_out}"
                    )

        finally:
            cap.release()
            cv2.destroyAllWindows()  # cleanup


def parse_args():
    parser = argparse.ArgumentParser(description="Meme detector")
    parser.add_argument(
        "--camera-id",
        type=int,
        default=1,
        help="Camera ID (0=built-in, 1=USB)",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    app = MemeDetectorApp(camera_id=args.camera_id)
    app.run()


if __name__ == "__main__":
    main()
