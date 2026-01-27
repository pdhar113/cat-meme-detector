import cv2
import mediapipe as mp


class FaceDetector:
    def __init__(self, history_size: int = 5):
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )

        self.mouth_open_history = []
        self.tongue_out_history = []
        self.history_size = history_size

    def _calculate_mouth_openness(self, landmarks: list) -> float:
        # Upper and lower lip centers
        upper_lip = landmarks[13]
        lower_lip = landmarks[18]

        distance = abs(upper_lip[1] - lower_lip[1])
        return distance

    def _detect_tongue_out(self, landmarks: list) -> bool:
        tongue_tip = landmarks[14]
        lower_lip = landmarks[18]

        tongue_below_lip = tongue_tip[1] > lower_lip[1]
        tongue_distance = abs(tongue_tip[1] - lower_lip[1])
        tongue_distance_significant = tongue_distance > 5  # at least 5px below

        return tongue_below_lip and tongue_distance_significant

    def detect_mouth_state(self, frame) -> tuple[bool, bool]:
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)

        tongue_out = False
        tongue_out_confirmed = False

        if results.multi_face_landmarks:
            for face_landmarks in results.multi_face_landmarks:
                h, w, _ = frame.shape
                landmarks = []
                for landmark in face_landmarks.landmark:
                    x = int(landmark.x * w)
                    y = int(landmark.y * h)
                    landmarks.append([x, y])

                mouth_opening = self._calculate_mouth_openness(landmarks)
                tongue_out_confirmed = self._detect_tongue_out(landmarks)

                # threshold for mouth open
                mouth_open_threshold = 30.0
                tongue_out = mouth_opening > mouth_open_threshold

                self.mouth_open_history.append(tongue_out)
                self.tongue_out_history.append(tongue_out_confirmed)

                if len(self.mouth_open_history) > self.history_size:
                    self.mouth_open_history.pop(0)
                if len(self.tongue_out_history) > self.history_size:
                    self.tongue_out_history.pop(0)

                # majority vote for stability
                tongue_out = (
                    sum(self.mouth_open_history) > len(self.mouth_open_history) / 2
                )
                tongue_out_confirmed = (
                    sum(self.tongue_out_history) > len(self.tongue_out_history) / 2
                )

                break

        return tongue_out, tongue_out_confirmed
